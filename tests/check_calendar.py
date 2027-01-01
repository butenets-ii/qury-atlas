"""Offline iCalendar release check against the ordinary Atlas owner API."""
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import storage


@contextmanager
def refused(status):
    try:
        yield
    except storage.Problem as problem:
        assert problem.status == status, problem
    else:
        raise AssertionError("Unexpectedly accepted")


def parse(result):
    assert result["count"] == 1
    data = result["ics"]
    assert data.endswith("END:VCALENDAR\r\n")
    for line in data.split("\r\n"):
        assert "\n" not in line and "\r" not in line and len(line.encode()) <= 75
    lines = data.replace("\r\n ", "").split("\r\n")
    assert lines.count("BEGIN:VEVENT") == lines.count("END:VEVENT") == 1
    props = dict(line.split(":", 1) for line in lines[lines.index("BEGIN:VEVENT")+1:lines.index("END:VEVENT")])
    assert set(props) == {"UID", "DTSTAMP", "SEQUENCE", "DTSTART;VALUE=DATE", "SUMMARY", "CLASS", "TRANSP"}
    assert UUID(props["UID"]).version == 4 and props["CLASS"] == "PRIVATE"
    datetime.strptime(props["DTSTAMP"], "%Y%m%dT%H%M%SZ")
    return props


def check(path):
    def call(d, actor="owner"):
        with closing(storage.connect(path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            return storage.api(db, actor, d)

    def approve(req):
        return dict(req, op="calendarExport", confirmed=True, preview=call(req)["preview"])

    with closing(storage.connect(path)) as db:
        db.executescript(storage.SCHEMA + storage.UPGRADE)
    a, b = [call(dict(op="newProject", name=name))["p"] for name in ("Alpha", "Beta")]
    title = "Срок, Б; " + "🌿" * 22 + "\\x\r\nATTACH:blocked"
    task = dict(op="newTask", title=title, due="2028-02-29", priority="high", profile="Astra",
                status=storage.STATES[0], role="Test", links="https://example.invalid/private")
    t, u = [call(dict(task, p=p))["t"] for p in (a, b)]
    v = call(dict(task, p=a, due=""))["t"]
    req = dict(op="calendarPreview", p=a, items=[dict(t=t, rev=1)], fields=[], lang="ru")
    with refused(403):
        call(req, "reader")
    with refused(404):
        call(dict(req, p=b))
    for items in (req["items"] * 2, [dict(t=v, rev=1)]):
        with refused(400):
            call(dict(req, items=items))
    with refused(400):
        call(dict(req, fields=["links"]))
    ticket = approve(req)
    with closing(storage.connect(path)) as db:
        assert db.execute("SELECT COUNT(*) FROM events WHERE kind='calendar'").fetchone()[0] == 0
    with refused(409):
        call(dict(ticket, fields=["title"]))
    first = call(ticket)
    start = parse(first)
    assert start["DTSTART;VALUE=DATE"] == "20280229" and start["SEQUENCE"] == "0"
    assert start["SUMMARY"] == "Срок задачи"
    assert not any(s in first["ics"] for s in [t, a, "Alpha", "Astra", "ATTACH", "https"])
    assert first == call(ticket)
    other = parse(call(approve(dict(req, p=b, items=[dict(t=u, rev=1)]))))
    assert start["UID"] != other["UID"]
    edit = dict(task, op="edit", p=a, t=t, run=1, rev=1, due="2028-03-01")
    moved = call(edit)
    with refused(409):
        call(ticket)
    updated = dict(req, items=[dict(t=t, rev=moved["rev"])])
    second = parse(call(approve(updated)))
    assert second["UID"] == start["UID"] and second["SEQUENCE"] == "1"
    assert second["DTSTART;VALUE=DATE"] == "20280301"
    detailed = dict(updated, fields=["title", "project", "priority", "profile"], lang="en")
    preview = call(detailed)["events"][0]
    final = parse(call(approve(detailed)))
    assert final["SEQUENCE"] == "2" and final["UID"] == start["UID"]
    assert preview["summary"].endswith("Alpha · Astra · High priority")
    assert final["SUMMARY"].startswith("Срок\\, Б\\; ") and "\\\\x\\nATTACH:" in final["SUMMARY"]
    with closing(storage.connect(path)) as db:
        assert db.execute("SELECT COUNT(*) FROM events WHERE kind='calendar' AND p=?", (a,)).fetchone()[0] == 3
    print("Calendar OK: scope, privacy, stale preview, replay, stable UID, sequence, date, UTF-8 folding")


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        check(Path(tmp) / "demo.sqlite3")
