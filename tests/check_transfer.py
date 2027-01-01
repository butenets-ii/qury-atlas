"""One portable project crosses isolated databases, then restore the original target."""
import base64
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TESTS = Path(__file__).resolve().parent
PROOF = b"Layout B, 12 seats.\n"
NOTE = "External reference only: /offline/plan.pdf"


def encode(content):
    return base64.b64encode(content).decode("ascii")


def call(op, actor="owner", **fields):
    import storage as st
    with st.transaction(True) as db:
        return st.api(db, actor, dict(op=op, **fields))


def denied(op, *codes, **fields):
    import storage as st
    try:
        call(op, **fields)
    except st.Problem as exc:
        assert exc.status in codes, (op, str(exc))
    else:
        raise AssertionError(op)


def timeline(p):
    return [[e["t"], e["at"], e["kind"]] for e in call("project", p=p)["events"]]


def source(st, _):
    st.initialize()
    p = call("newProject", name="Exhibition layout")["p"]
    with st.transaction(True) as db:
        db.execute("INSERT INTO grants VALUES('reader',?)", (p,))
    fields = dict(p=p, profile="Astra", status=st.STATES[0], role="Planner", version="draft-2")
    first = call("newTask", **fields, title="Plan the room", due="2030-03-01")
    second = call("newTask", **fields, title="Print the signs", deps=[first["t"]])
    call("attach", **first, rev=1, run=1, name="plan.txt", content=encode(PROOF))
    fid = call("task", **first)["task"]["files"][0]["id"]
    call("decision", **first, rev=2, run=1, text="Layout B", evidence=fid)
    call("note", **first, rev=3, run=1, text=NOTE)
    denied("transferPreview", 403, p=p, actor="reader")
    stale = call("transferPreview", p=p)
    call("schedule", **first, rev=4, run=1, due="2030-03-04", priority="high")
    denied("transferZip", 409, p=p, seal=stale["seal"], confirmed=True)
    seal = call("transferPreview", p=p)["seal"]
    rows = timeline(p)
    raw = call("transferZip", p=p, seal=seal, confirmed=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert all(Path(name).name != "plan.pdf" for name in z.namelist())
        for name, details in json.loads(z.read("manifest.json"))["files"].items():
            data = z.read(name)
            assert len(data) == details["size"] and hashlib.sha256(data).hexdigest() == details["sha256"]
    return dict(content=encode(raw), first=first, second=second, evidence=fid, rows=rows)


def destination(st, data):
    st.initialize()
    other = call("newProject", name="Existing studio")["p"]
    existing = call("newTask", p=other, title="Keep this task", profile="Claude",
                    status=st.STATES[0], role="Editor")
    before = call("task", **existing)
    content, first, second = data["content"], data["first"], data["second"]
    p, fid = first["p"], data["evidence"]
    denied("inspectTransfer", 403, actor="reader", content=content)
    raw = base64.b64decode(content)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        project = z.read("project.json")
    assert project in raw
    damaged = raw.replace(project, project[:-1] + b"!", 1)
    denied("inspectTransfer", 400, 409, content=encode(damaged))
    bad_path = io.BytesIO(raw)
    with zipfile.ZipFile(bad_path, "a") as z:
        z.writestr("../outside.txt", b"invalid")
    denied("inspectTransfer", 400, 409, content=encode(bad_path.getvalue()))
    # Valid checksums cannot legitimize a cross-project dependency.
    from project_transfer import package, unpack
    incoming, blobs = unpack(raw)
    incoming["tasks"][0]["doc"]["deps"] = [existing["t"]]
    denied("inspectTransfer", 400, content=encode(package(incoming, blobs)))
    preview = call("inspectTransfer", content=content)
    assert preview["state"] == "new" and preview["p"] == p
    post = dict(content=content, seal=preview["seal"], confirmed=True)
    denied("applyTransfer", 403, actor="reader", **post)
    assert [x["p"] for x in call("board")["projects"]] == [other]
    result = call("applyTransfer", **post)
    assert result["state"] == "imported"
    backup = result["backup"]
    path, = [x for x in st.DATA.rglob("*.sqlite3") if x.name == backup["name"]]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == backup["sha256"]

    st.initialize()
    assert call("task", **existing) == before
    denied("project", 403, actor="reader", p=p)
    denied("task", 404, p=other, t=first["t"])
    detail = call("task", **first)
    assert detail["task"]["due"] == "2030-03-04" and detail["task"]["priority"] == "high"
    assert call("task", **second)["task"]["deps"] == [first["t"]]
    decision, = detail["decisions"]
    assert decision["text"] == "Layout B" and decision["evidence"] == fid
    assert any(e["body"] == NOTE for e in detail["events"])
    assert call("download", **first, id=fid)["content"] == encode(PROOF)
    assert len(detail["task"]["files"]) == 1
    rows = timeline(p)
    assert rows[:len(data["rows"])] == data["rows"]
    assert call("inspectTransfer", content=content)["state"] == "same"
    try:
        assert call("applyTransfer", **post)["state"] == "same"
    except st.Problem as exc:
        assert exc.status == 409
    assert timeline(p) == rows and len(call("board")["projects"]) == 2
    call("note", **first, rev=detail["task"]["rev"], run=1, text="Destination edit")
    assert call("inspectTransfer", content=content)["state"] == "conflict"
    denied("applyTransfer", 409, **post)
    assert call("task", **first)["events"][-1]["body"] == "Destination edit"
    return dict(path=str(path), existing=existing, original=before["task"])


def restored(st, data):
    st.maintenance("restore", Path(data["path"]))
    st.initialize()
    assert [x["p"] for x in call("board")["projects"]] == [data["existing"]["p"]]
    assert call("task", **data["existing"])["task"] == data["original"]
    with st.transaction() as db:
        st.validate(db)
        assert db.execute("SELECT count(*) FROM attachments").fetchone()[0] == 0
        assert db.execute("SELECT paused FROM controls").fetchone()[0] == 1


def worker():
    sys.path.insert(0, str(TESTS.parent))
    import storage as st
    assert st.DATA.parent.parent == TESTS and st.DATA.parent.name.startswith("qa-check-transfer-")
    action = {"source": source, "destination": destination, "restored": restored}[sys.argv[1]]
    print(json.dumps(action(st, json.load(sys.stdin))))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=TESTS, prefix="qa-check-transfer-") as folder:
        env = {k: v for k, v in os.environ.items() if not k.startswith("ATLAS_")}
        data = None
        for step in ("source", "destination", "restored"):
            output = subprocess.check_output(
                [sys.executable, "-B", "-c", "from check_transfer import worker; worker()", step],
                cwd=TESTS, input=json.dumps(data).encode("ascii"), timeout=30,
                env=dict(env, ATLAS_EMPTY="1", ATLAS_DATA=str(Path(folder) / step)))
            data = json.loads(output)
    print("Project transfer, evidence, corruption, access, repeat, conflict and pre-import restore OK")
