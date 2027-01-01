"""Offline rollback rehearsal. Only temporary synthetic data enters these checks."""
from contextlib import closing
from hashlib import sha256
import os
from pathlib import Path
import sys
import tempfile

TESTS = Path(__file__).resolve().parent


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def exercise(st, ops, folder):
    assert st.DATA == folder / "live" and ops.COPIES == st.DATA / "backups"
    st.initialize()
    ops.started()
    ready = st.DATA / "rollback-ready" / "atlas.sqlite3"

    def call(op, actor="owner", **values):
        return ops.handle(None, actor, dict(op=op, **values), False)

    def denied(op, **values):
        try:
            result = call(op, **values)
        except st.Problem as exc:
            if values.get("actor") == "reader":
                assert exc.status == 403
            return
        assert result["ok"] is False and result["reason"], op

    card = dict(p="P-STUDIO", t="T-101", run=1)
    with st.transaction(True) as db:
        st.api(db, "owner", dict(card, op="attach", rev=1, name="route.txt", content="Ymx1ZQ=="))
        fid = st.files(db, card["p"], card["t"])[0]["id"]
        st.api(db, "owner", dict(card, op="decision", rev=2, text="Blue route", evidence=fid))
        events = db.execute("SELECT count(*) FROM events").fetchone()[0]

    saved = ops.backup(dict(confirmed=True, requestId="a"*32))
    name = saved["name"]
    original = digest(st.DB)
    denied("recoveryList", actor="reader")
    denied("testRestore", actor="reader", name=name)
    denied("testRestore", name="../atlas.sqlite3")
    entries = call("recoveryList")
    entry, = entries["copies"]
    assert entries["ready"] is None and entry["name"] == name
    assert entry["sha256"] == saved["sha256"] == digest(ops.COPIES / name)
    assert str(folder) not in repr(entries)
    trial = call("testRestore", name=name)
    assert trial["ok"] and trial["sha256"] == saved["sha256"]
    for key, count in dict(projects=2, tasks=4, events=events, decisions=1, files=1).items():
        assert trial["counts"][key] == count, key
    submit = dict(name=name, seal=trial["seal"], confirmed=True)
    denied("prepareRollback", actor="reader", **submit)
    denied("prepareRollback", **dict(submit, confirmed=False))
    assert digest(st.DB) == original and not ready.exists()

    # A new owner edit invalidates the previous review even for the same backup.
    with st.transaction(True) as db:
        st.api(db, "owner", dict(card, op="note", rev=3, text="After the backup"))
    edited = digest(st.DB)
    assert edited != original
    denied("prepareRollback", **submit)
    assert not ready.exists() and digest(st.DB) == edited

    # Alter only a separate disposable copy, preserving its size and SQLite validity.
    other = ops.backup(dict(confirmed=True, requestId="b"*32))
    bad = ops.COPIES / other["name"]
    with closing(st.connect(bad)) as db:
        db.execute("PRAGMA application_id=17")
    assert bad.stat().st_size == other["size"] and digest(bad) != other["sha256"]
    denied("testRestore", name=bad.name)
    assert not ready.exists()

    submit["seal"] = call("testRestore", name=name)["seal"]
    prepared = call("prepareRollback", **submit)
    assert prepared["ok"] and ready.is_file() and not ready.samefile(st.DB)
    checksum = digest(ready)
    assert prepared["ready"]["sha256"] == call("recoveryList")["ready"]["sha256"] == checksum
    with closing(st.connect(ready)) as db:
        st.validate(db)
        assert db.execute("SELECT paused FROM controls").fetchone()[0] == 1
        assert st.get_task(db, "P-STUDIO", "T-102")["deps"] == ["T-101"]
        assert st.get_task(db, "P-FIELD", "T-201")["profile"] == "Gemini"
        detail = st.api(db, "owner", dict(card, op="task"))
        assert detail["task"]["decision"] == "Blue route" and detail["decisions"][0]["evidence"] == fid
        assert st.api(db, "owner", dict(card, op="download", id=fid))["content"] == "Ymx1ZQ=="
        assert all(e["body"] != "After the backup" for e in detail["events"])
    modified = ready.stat().st_mtime_ns
    try:
        call("prepareRollback", **submit)
    except st.Problem:
        pass
    assert ready.stat().st_mtime_ns == modified and digest(ready) == checksum
    assert digest(st.DB) == edited and digest(ops.COPIES / name) == saved["sha256"]
    print("Scoped recovery, stale and damaged copies, paused rollback and untouched live DB OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=TESTS, prefix="qa-check-recovery-") as tmp:
        work = Path(tmp).resolve()
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                del os.environ[key]
        os.environ.update(ATLAS_DATA=str(work / "live"), ATLAS_SAMPLE="en")
        sys.path.insert(0, str(TESTS.parent))
        import storage, operations
        exercise(storage, operations, work)
