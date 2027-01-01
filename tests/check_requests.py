"""One manual decision, two competing answers, two isolated demo projects."""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
A = dict(p="P-STUDIO", t="T-102")
B = dict(p="P-FIELD", t="T-201")


def exercise(st, work):
    st.initialize()
    with st.transaction(True) as db:
        db.execute("INSERT INTO grants VALUES('reader',?)", (B["p"],))
        task = st.get_task(db, A["p"], A["t"])
        st.api(db, "owner", dict(task, op="edit", version="labels-1"))

    def call(data, actor="owner"):
        with st.transaction(True) as db:
            return st.api(db, actor, data)

    def denied(data, *codes, actor="owner"):
        try:
            call(data, actor)
        except st.Problem as exc:
            assert exc.status in codes, str(exc)
        else:
            raise AssertionError(data["op"])

    def card(key=A):
        return call(dict(key, op="task"))

    def change(action, key=A, **fields):
        detail = card(key)
        data = dict(key, op="ownerRequest", action=action,
                    context=detail["requestContext"], **fields)
        if action != "open":
            item = detail["requests"][0]
            data.update(id=item["id"], step=item["step"])
        return data

    draft = dict(question="Which layout?", arguments="Compare legibility.",
                 alternatives=["Wide", "Compact", "Stacked"], consequences="One more page.",
                 action="Prepare one mock-up", scope="Draft only", evidence="fixture-proof-17",
                 independent="Check spelling")
    opened = change("open", source="manual", proposal=draft)
    denied(dict(opened, proposal=dict(draft, alternatives=["Wide"])), 400)
    denied(dict(opened, p=B["p"]), 404)
    denied(dict(A, op="task"), 403, actor="reader")
    raw = dict(format="atlas-owner-request/1", context=opened["context"], proposal=draft)
    preview = dict(A,op="previewRequest",raw=json.dumps(raw))
    assert call(preview)["proposal"] == draft and not card()["requests"]
    denied(dict(preview,raw=json.dumps(dict(raw,choice=1))),400)
    denied(dict(preview,raw='{"format":"other",'+preview["raw"][1:]),400)
    assert call(opened)["status"] == "pending"
    denied(preview,409)
    other = change("open", B, source="manual", proposal=dict(draft, evidence="fixture-proof-21"))
    denied(other, 403, actor="reader")
    call(other)
    for op in ("task", "project", "board", "changes"):
        assert "fixture-proof-21" not in json.dumps(call(dict(B,op=op),actor="reader"))
    denied(dict(change("accept", choice=1), **B), 400, 409, 404)
    assert call(change("cancel", B))["status"] == "cancelled"
    denied(change("accept", B, choice=1), 409)
    call(change("open", B, source="manual", proposal=other["proposal"]))
    outdated = change("accept", B, choice=2)
    modified = card(B)["task"]
    call(dict(modified, op="edit", version="journal-2"))
    denied(outdated, 409)
    assert card(B)["requests"][0]["status"] == "stale"
    rejected = call(change("reject", comment="Keep the old draft."))
    assert rejected["status"] == "rejected"
    assert call(change("open", source="manual", proposal=draft))["status"] == "pending"
    early = change("accept", choice=0)
    assert call(change("clarify", comment="How many copies?"))["status"] == "clarify"
    updated = dict(draft, scope="One printed draft only")
    call(change("revise", source="manual", proposal=updated, comment="One copy."))
    denied(early, 409)
    denied(change("accept", choice=3), 400, 409)

    # Both writers saw the same proposal. Neither can silently replace the other.
    answers = [change("accept", choice=i, comment="fixture-vote-17") for i in (0, 2)]
    barrier = Barrier(2)

    def vote(data):
        barrier.wait(timeout=5)
        try:
            return call(data)["status"]
        except st.Problem as exc:
            assert exc.status == 409
            return "conflict"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(vote, answers))
    assert sorted(results) == ["accepted", "conflict"]
    winner = answers[results.index("accepted")]
    saved = card()
    current, prior = saved["requests"]
    assert current["choice"] == winner["choice"] and current["scope"] == updated["scope"]
    assert current["comment"] == winner["comment"] and prior["id"] == rejected["id"]
    assert prior["status"] == "rejected" and prior["comment"] == "Keep the old draft."
    assert (saved["task"]["profile"], saved["task"]["run"]) == (task["profile"], task["run"])
    assert "One copy." in json.dumps(saved["events"]) and "How many copies?" in json.dumps(saved["events"])

    st.initialize()
    try:
        call(winner)
    except st.Problem as exc:
        assert exc.status == 409
    assert card()["events"] == saved["events"] and card()["requests"] == saved["requests"]
    feed = call(dict(op="changes", p=A["p"]))["selected"]
    assert len(feed["rows"]) > 3 and "fixture-" not in json.dumps(feed)
    assert "fixture-proof-17" not in json.dumps(card(B))
    with st.transaction() as db:
        assert db.execute("SELECT count(*) FROM jobs").fetchone()[0] == 0
        st.validate(db)

    backup = work / "accepted.sqlite3"
    st.maintenance("backup", backup)
    call(dict(op="note", p=A["p"], t="T-101", rev=1, run=1, text="Route changed."))
    assert card()["requests"][0]["status"] == "stale"
    denied(change("accept", choice=0), 409)
    subprocess.run([sys.executable, "-B", "-c", """
import storage as st, sys
from pathlib import Path
st.maintenance("restore", Path(sys.argv[1]))
st.initialize()
with st.transaction() as db:
    restored = st.api(db, "owner", dict(op="task", p="P-STUDIO", t="T-102"))
    decision = restored["requests"][0]
    assert decision["status"] == "accepted" and decision["choice"] == int(sys.argv[2])
    assert len(restored["events"]) == int(sys.argv[3])
    assert db.execute("SELECT paused FROM controls").fetchone()[0] == 1
""", str(backup), str(winner["choice"]), str(len(saved["events"]))],
                   cwd=ROOT, env=dict(os.environ, ATLAS_DATA=str(work / "restored")),
                   check=True, timeout=20)
    print("Owner decisions, scoped answers, concurrent writes, stale dependency and restore OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=TESTS, prefix="qa-check-requests-") as folder:
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                del os.environ[key]
        os.environ.update(ATLAS_DATA=str(Path(folder) / "source"), ATLAS_SAMPLE="en")
        sys.path.insert(0, str(ROOT))
        import storage
        exercise(storage, Path(folder))
