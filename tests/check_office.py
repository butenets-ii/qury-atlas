"""Exercise the offline Office contract in an isolated, disposable Atlas database."""
from contextlib import closing, contextmanager
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import office
import storage


def request(project, raw):
    return dict(op="officePreview", p=project, raw=raw, sha256=sha256(raw.encode()).hexdigest())


@contextmanager
def rejected(status):
    try:
        yield
    except storage.Problem as error:
        assert error.status == status, (error.status, str(error))
    else:
        raise AssertionError(f"Expected HTTP {status}")


def check(path):
    with closing(storage.connect(path)) as db:
        db.executescript(storage.SCHEMA + storage.UPGRADE)

        def call(d, actor="owner"):
            with db:
                db.execute("BEGIN IMMEDIATE")
                return storage.api(db, actor, d)

        def confirm(req, keys):
            return dict(req, op="officeApply", preview=call(req)["preview"], confirmed=True, accepted=keys)

        a, b = [call(dict(op="newProject", name=name))["p"] for name in ("Demo A", "Demo B")]
        raw = office.sample(1)
        first = request(a, raw)
        doc = json.loads(raw)
        task = doc["items"][0]
        with rejected(403):
            call(first, "reader")
        with rejected(400):
            call(dict(first, raw=raw + "\n"))
        with rejected(400):
            call(request(a, raw.replace('"revision": 1', '"revision": 1, "revision": 1')))
        for bad in (dict(doc, revision=True), dict(doc, extra=1), dict(doc, items=[]), dict(doc, items=[task, task]),
                    dict(doc, items=[dict(task, title="Free text")]),
                    dict(doc, items=[dict(task, evidence="../example")])):
            with rejected(400):
                call(request(a, json.dumps(bad)))

        # Rejecting the first offer must not reserve the scope or create a card.
        refusal = confirm(dict(first, p=b), [])
        assert call(refusal)["state"] == "rejected" and office.summary(db, b) is None
        assert office.reports(db, b) == [dict(accepted=0, rejected=4, conflicts=0)]
        preview = call(first)
        assert preview["state"] == "ready" and all(not i["t"] for i in preview["items"])
        apply = dict(first, op="officeApply", preview=preview["preview"], confirmed=True)
        with rejected(409):
            call(dict(apply, confirmed=1))
        assert office.summary(db, a) is None and not db.execute("SELECT 1 FROM tasks").fetchone()
        result = call(apply)
        assert result["state"] == "applied" and result["sha256"] == first["sha256"]
        t, other = [i["t"] for i in result["items"]]
        card = storage.get_task(db, a, t)
        assert card["model"] == "manual" and card["facts"] == "" and card["status"] == storage.STATES[0]
        before = db.total_changes
        assert call(apply)["state"] == "duplicate" and db.total_changes == before

        with rejected(409):
            call(dict(first, p=b))
        second = request(b, office.sample(2))
        result_b = call(confirm(second, ["health", "build", "TASK-101.create"]))
        assert result_b["items"][0]["id"] == task["id"] and result_b["items"][0]["t"] != t
        assert office.reference(db, b, t) is None
        for conflict in (dict(doc, source="office-b", revision=2), dict(doc, scope="demo-scope-b", revision=2),
                         dict(doc, build="2.0.0"), dict(doc, revision=2, checkedAt="2025-01-01T12:00:00Z")):
            with rejected(409):
                call(request(a, json.dumps(conflict)))

        update = request(a, office.sample(3))
        selected = ["health", "TASK-101.title", "TASK-102.status"]
        stale = confirm(update, selected)
        call(dict(card, op="edit", title="Owner review", facts="Keep local notes"))
        with rejected(409):
            call(stale)
        for include in (False, True):
            view = call(dict(op="task", p=a, t=t))
            assert "TASK-101" not in view["outbound"] and "TEST-101@" not in view["outbound"]
            packet = call(dict(op="makePacket", p=a, t=t, confirmed=True, includeOffice=include,
                               rev=view["task"]["rev"], run=1, projectRev=view["projectRev"],
                               requestId=f"demo-handoff-{include}"))
            content = call(dict(op="packetZip", p=a, t=t, packetId=packet["packetId"]))
            with ZipFile(BytesIO(content)) as archive:
                report = json.loads(archive.read("report.json"))
                assert ("office" in report) == include
                if include:
                    assert report["office"] == view["office"] and view["office"]["revision"] == 1
                reply = dict(json.loads(archive.read("reply.json")), source="Demo", text="OK")
        old = storage.get_task(db, a, t)
        preview = call(update)
        changes = {c["key"]: c for c in preview["changes"]}
        title = changes["TASK-101.title"]
        assert len(changes) == 5 and title["local"] == "Owner review" and title["conflict"] and title["selectable"]
        decision = dict(stale, preview=preview["preview"])
        with rejected(409):
            call({k: v for k, v in decision.items() if k != "accepted"})
        with rejected(400):
            call(dict(decision, accepted=["health", "health"]))
        partial = call(decision)
        assert partial["health"] == "ready" and partial["build"] == doc["build"]
        assert partial["items"][0]["t"] == t and partial["items"][1]["status"] == "review"
        assert "audit" not in partial and storage.history(db, a)[-1]["meta"]["audit"]["raw"] == update["raw"]
        assert call(decision)["state"] == "duplicate"
        with rejected(409):
            call(dict(decision, accepted=[]))
        with rejected(409):
            call(dict(op="previewReply", p=a, t=t, reply=reply))
        assert storage.get_task(db, a, t) == dict(old, rev=old["rev"] + 1)
        ref = office.reference(db, a, t)
        assert ref["title"] == "Verify restore" and ref["evidence"] == task["evidence"] and ref["revision"] == 2
        assert office.reports(db, a)[-1] == dict(accepted=3, rejected=2, conflicts=1)
        other_before = storage.get_task(db, a, other)
        one = json.loads(update["raw"])["items"][0]
        third = dict(json.loads(update["raw"]), revision=3, items=[one])
        missing = request(a, json.dumps(third))
        omitted = call(missing)["changes"][-1]
        assert omitted["key"] == "TASK-102.missing" and omitted["conflict"] and not omitted["selectable"]
        with rejected(400):
            call(confirm(missing, [omitted["key"]]))
        collision = dict(third, items=[dict(one, evidence=doc["items"][1]["evidence"])])
        with rejected(409):
            call(confirm(request(a, json.dumps(collision)), ["TASK-101.evidence"]))
        latest = call(confirm(missing, ["TASK-101.evidence"]))
        assert len(latest["items"]) == 2 and storage.get_task(db, a, other) == other_before
        declined = confirm(request(a, json.dumps(dict(third, revision=4))), [])
        assert call(declined)["state"] == "rejected" and office.summary(db, a) == latest
        assert call(declined)["state"] == "duplicate"
        assert office.reports(db, a) == [dict(accepted=4, rejected=0, conflicts=0),
                                        dict(accepted=3, rejected=2, conflicts=1),
                                        dict(accepted=1, rejected=2, conflicts=1),
                                        dict(accepted=0, rejected=2, conflicts=1)]
        with rejected(409):
            call(missing)
        assert not db.execute("SELECT 1 FROM jobs").fetchone()
        assert len([e for e in storage.history(db, a) if e["kind"] == "officeBinding"]) == 1
        storage.validate(db)

    with closing(storage.connect(path)) as db:
        assert office.summary(db, a) == latest and office.summary(db, b) == result_b
        assert office.reference(db, a, t)["evidence"] == one["evidence"]
    print("OK Office: scope, selective review, conflicts, replay, handoff, audit, reopen")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="qa-office-") as folder:
        check(Path(folder) / "test.sqlite3")
