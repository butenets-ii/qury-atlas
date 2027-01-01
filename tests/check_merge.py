"""One late packet, a concurrent edit, deferred choices and a restored undo."""
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
CARD = dict(p="P-STUDIO", t="T-101")
OTHER = dict(p="P-FIELD", t="T-201")


def call(op, actor="owner", **fields):
    import storage as st
    with st.transaction(True) as db:
        return st.api(db, actor, dict(CARD, op=op, **fields))


def denied(op, *codes, **fields):
    import storage as st
    try:
        call(op, **fields)
    except st.Problem as exc:
        assert exc.status in codes, (op, str(exc))
    else:
        raise AssertionError(op)


def manual_fields(task):
    return {k: task.get(k) for k in ("title", "due", "summary", "next", "result", "result_run",
                                    "result_source", "result_version", "decision", "version",
                                    "profile", "role", "run", "files")}


def restore(backup, event, before):
    import storage as st
    st.maintenance("restore", Path(backup))
    st.initialize()
    detail = call("task")
    assert detail["task"]["result"] == "Route checked"
    undo = dict(eventId=event, rev=detail["task"]["rev"], confirmed=True)
    denied("undoMerge", 409, **dict(undo, rev=undo["rev"] - 1))
    call("undoMerge", **undo)
    reverted = call("task")
    assert manual_fields(reverted["task"]) == before
    assert reverted["requests"][0]["status"] == "stale"
    assert reverted["events"][:len(detail["events"])] == detail["events"]
    with st.transaction() as db:
        st.validate(db)
        assert db.execute("SELECT paused FROM controls").fetchone()[0] == 1


def exercise(work):
    import storage as st
    st.initialize()
    with st.transaction(True) as db:
        db.execute("INSERT INTO grants VALUES('reader',?)", (CARD["p"],))

    def write(op, **values):
        t = call("task")["task"]
        return call(op, rev=t["rev"], run=t["run"], **values)

    write("attach", name="plan.txt", content="Ymx1ZQ==")
    evidence = call("task")["task"]["files"][0]["id"]
    write("decision", text="Use east door", evidence=evidence)
    original = call("task")
    packet = write("makePacket", projectRev=original["projectRev"], requestId="route-review-09",
                   files=[evidence], confirmed=True)["packetId"]
    blob = call("packetZip", packetId=packet)
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        assert archive.read("evidence/" + evidence + ".txt") == b"blue"
        reply = dict(json.loads(archive.read("reply.json")), source="Reviewer", text="Route checked",
                     changes=dict(title="fixture-old-title", due="2030-03-08", next="Proof the map",
                                  summary=original["task"]["summary"], decision="Use east door",
                                  extension="fixture-hidden-field"))

    call("edit", **dict(call("task")["task"], title="North route", due="2030-03-06", summary="North only"))
    write("decision", text="Use north door", supersedes=original["decisions"][-1]["id"])
    denied("previewMerge", 403, actor="reader", reply=reply)
    denied("previewMerge", 404, 409, reply=reply, **OTHER)
    denied("previewMerge", 400, reply=dict(reply, changes={"result":"ambiguous"}))
    denied("previewMerge", 400, raw='{"text":"extra",'+json.dumps(reply)[1:])
    preview = call("previewMerge", raw=json.dumps(reply))
    assert preview["state"] == "review" and preview["packetId"] == packet
    rows = {r["key"]: r for r in preview["rows"]}
    assert rows["title"]["base"] == original["task"]["title"]
    assert rows["title"]["current"] == "North route" and rows["title"]["incoming"] == "fixture-old-title"
    assert rows["title"]["kind"] == rows["due"]["kind"] == "conflict"
    assert rows["summary"]["kind"] == "owner" and rows["next"]["kind"] == "incoming"
    assert rows["decision"]["kind"] == "protected" and any(r["kind"] == "unknown" for r in rows.values())
    choices = {k: "keep" if k == "title" else "defer" for k, r in rows.items()
               if r["kind"] in ("conflict", "incoming")}
    post = dict(reply=reply, seal=preview["seal"], choices=choices, override=[], confirmed=True)
    write("note", text="Confirm the new entrance.")
    denied("mergeReply", 409, **post)
    post["seal"] = call("previewMerge", reply=reply)["seal"]
    assert call("mergeReply", **post)["state"] == "deferred"

    # The owner approves the manual scope, then reopens the pending choices.
    st.initialize()
    draft = dict(question="Use the north route?", arguments="Short walk.",
                 alternatives=["North", "South"], action="Draft a map", scope="One draft",
                 consequences="One revision", evidence=evidence, independent="")
    request = call("ownerRequest", context=call("task")["requestContext"], action="open",
                   source="manual", proposal=draft)
    call("ownerRequest", action="accept", id=request["id"], step=request["step"],
         context=call("task")["requestContext"], choice=0)
    before = call("task")
    assert before["requests"][0]["status"] == "accepted"
    reopened = call("previewMerge", packetId=packet)
    remaining = {r["key"]: "accept" for r in reopened["rows"] if r["kind"] in ("conflict", "incoming")}
    assert set(remaining) == {"due", "next", "result"}
    post = dict(packetId=packet, seal=reopened["seal"], choices=remaining,
                override=["due"], confirmed=True, comment="fixture-override")
    denied("mergeReply", 400, 409, **dict(post, override=[]))
    merged = call("mergeReply", **post)
    assert merged["state"] == "merged" and type(merged["eventId"]) is int
    saved = call("task")
    task = saved["task"]
    assert (task["title"], task["due"], task["summary"]) == ("North route", "2030-03-08", "North only")
    assert task["next"] == "Proof the map" and task["result"] == reply["text"]
    assert task["decision"] == "Use north door" and saved["decisions"] == before["decisions"]
    assert saved["decisions"][0]["state"] == "cancelled" and saved["requests"][0]["status"] == "stale"
    assert call("packetZip", packetId=packet) == blob
    assert "fixture-" not in json.dumps(call("changes"))
    assert "fixture-" not in json.dumps(call("task", **OTHER))
    for op in ("task", "project", "changes", "board"):
        assert "fixture-" not in json.dumps(call(op, actor="reader"))

    st.initialize()
    try:
        assert call("mergeReply", **post)["state"] == "duplicate"
    except st.Problem as exc:
        assert exc.status == 409
    assert call("task")["events"] == saved["events"]
    backup = work / "review.sqlite3"
    st.maintenance("backup", backup)
    subprocess.run([sys.executable, "-B", "-c",
                    "import json, sys, check_merge as m; sys.path.insert(0, str(m.ROOT)); "
                    "m.restore(*json.load(sys.stdin))"], cwd=TESTS,
                   input=json.dumps([str(backup), merged["eventId"], manual_fields(before["task"])]).encode(),
                   env=dict(os.environ, ATLAS_DATA=str(work / "restored")), check=True, timeout=20)
    assert call("task")["task"] == task
    print("Stale review, explicit conflicts, protected decisions, deferred replay and restored undo OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=TESTS, prefix="qa-check-merge-") as folder:
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                del os.environ[key]
        os.environ.update(ATLAS_DATA=str(Path(folder) / "source"), ATLAS_SAMPLE="en")
        sys.path.insert(0, str(ROOT))
        exercise(Path(folder))
