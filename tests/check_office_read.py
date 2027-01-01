"""One owner, two offline sources. Run in a fresh process, never on the live database."""
import json
import os
import subprocess
from pathlib import Path
import sys
import tempfile


def queue_scenario(st, api, card):
    def expect_refusal(op, **fields):
        try:
            api(op, **fields)
        except st.Problem:
            return
        raise AssertionError(f"{op} should have been blocked")

    def settings(p, suffix):
        return dict(schema="atlas-office-read/1", mode="read-only", project=p,
                    source=f"office-{suffix}", scope=f"demo-scope-{suffix}")

    def configure(p, suffix):
        raw = json.dumps(settings(p, suffix))
        preview = api("officeConfigPreview", p=p, raw=raw)["preview"]
        assert not api("project", p=p)["officeChannel"]
        payload = dict(p=p, raw=raw, preview=preview, confirmed=True)
        assert api("officeConfigApply", **payload)["state"] == "configured"
        assert api("officeConfigApply", **payload)["state"] == "duplicate"

    a, b = [api("newProject", name="Channel " + suffix)["p"] for suffix in ("A", "B")]
    config = settings(a, "a")
    for patch in (dict(url="forbidden"), dict(path="blocked"), dict(token="blocked"),
                  dict(mode="write"), dict(project=b), dict(scope="demo-scope-b")):
        expect_refusal("officeConfigPreview", p=a, raw=json.dumps(dict(config, **patch)))
    expect_refusal("officeConfigPreview", p=a, raw='{"mode":"write",' + json.dumps(config)[1:])
    legacy = api("officeSample", p=a, index=1)
    old_preview = api("officePreview", p=a, **legacy)
    configure(a, "a")
    expect_refusal("officeApply", p=a, **legacy, confirmed=True, preview=old_preview["preview"])
    with st.transaction(False) as db:
        try:
            st.api(db, "reader", dict(op="officeRead", p=a, revision=1))
        except st.Problem as exc:
            assert exc.status == 403
        else:
            raise AssertionError("A non-owner read the queue")
    expect_refusal("officeConfigPreview", p=b, raw=json.dumps(settings(b, "a")))
    configure(b, "b")
    expect_refusal("officePreview", p=a, **api("officeSample", p=a, index=1))
    expect_refusal("officeRead", p=a, revision=2)
    preview = api("officeRead", p=a, revision=1)
    submit = dict(p=a, revision=1, preview=preview["preview"], confirmed=True,
                  accepted=["TASK-101.create"], rejected=["health"], deferred=["build", "TASK-102.create"])
    expect_refusal("officeDecide", **dict(submit, p=b))
    expect_refusal("officeDecide", **dict(submit, rejected=["build"]))
    assert api("officeDecide", **submit)["state"] == "deferred"
    assert api("officeDecide", **submit)["state"] == "duplicate"
    expect_refusal("officeDecide", **dict(submit, accepted=["health"], rejected=["TASK-101.create"]))
    project = api("project", p=a)
    assert sum(e["kind"] == "officeBinding" for e in project["events"]) == 1
    t = project["office"]["items"][0]["t"]
    assert not api("project", p=b)["office"]
    expect_refusal("officeRead", p=a, revision=2)
    pending = api("officeRead", p=a, revision=1)
    assert {c["key"] for c in pending["changes"]} == set(submit["deferred"])
    # No transaction remains open. A separate interpreter reloads the same temporary store.
    subprocess.run([sys.executable, "-B", "-c", """
import sys
def offline(name, args):
    if name.startswith('socket.'):
        raise AssertionError('network')
sys.addaudithook(offline)
import storage as st
st.initialize()
with st.transaction(False) as db:
    def state(p):
        return st.api(db, 'owner', dict(p=p, op='project'))['officeChannel']
    a, b = sys.argv[1:]
    assert not state(b)['history']
    review = state(a)['history'][0]
    assert review['deferred'] == ['TASK-102.create', 'build'] and review['rejected'] == ['health']
    assert review['accepted'] == ['TASK-101.create']
    assert len(st.api(db, 'owner', dict(p=a, op='officeRead', revision=1))['changes']) == 2
""", a, b], cwd=Path(__file__).resolve().parents[1], timeout=20, check=True)
    edited = dict(card(a, t), title="Local checklist", due="2027-04-04")
    api("edit", **edited)
    finish = dict(submit, preview=pending["preview"], accepted=submit["deferred"], deferred=[], rejected=[])
    expect_refusal("officeDecide", **finish)
    finish["preview"] = api("officeRead", p=a, revision=1)["preview"]
    assert api("officeDecide", **finish)["state"] == "applied"
    assert api("officeRead", p=a, revision=1)["state"] == "duplicate"
    update = api("officeRead", p=a, revision=2)
    assert [r["key"] for r in update["changes"] if r["conflict"]] == ["TASK-101.title"]
    changes = [c["key"] for c in update["changes"]]
    api("officeDecide", p=a, revision=2, preview=update["preview"], accepted=changes,
        rejected=[], deferred=[], confirmed=True)
    assert card(a, t)["title"] == edited["title"] and card(a, t)["due"] == edited["due"]
    assert api("officeReport", p=a)["accepted"] == 3 + len(changes)
    assert api("project", p=b)["officeChannel"]["history"] == []
    import project_transfer as transfer
    with st.transaction(False) as db:
        data, blobs = transfer.capture(db, a)
        transfer.validate(data, blobs)
        transfer.validate(data, blobs, rehearsal=True)
    print("OK: strict settings, isolated scopes, accepted/declined/deferred, restart, stale/replay")


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    with tempfile.TemporaryDirectory(prefix="atlas-office-read-") as private:
        os.environ["ATLAS_DATA"] = private
        os.environ["ATLAS_EMPTY"] = "1"
        os.environ.pop("ATLAS_CONNECTIONS", None)
        os.environ.pop("ATLAS_SAMPLE", None)

        def offline(name, args):
            if name.startswith("socket."):
                raise AssertionError("Unexpected network operation")

        sys.addaudithook(offline)
        import storage as st

        assert Path(st.DATA).resolve() == Path(private).resolve()
        st.initialize()

        def api(op, **fields):
            with st.transaction(True) as db:
                return st.api(db, "owner", dict(fields, op=op))

        def read(p, index):
            packet = api("officeSample", p=p, index=index)
            return packet, api("officePreview", p=p, **packet)

        def apply(p, packet, preview):
            keys = [c["key"] for c in preview["changes"] if c["selectable"]]
            return api("officeApply", p=p, **packet, confirmed=True,
                       preview=preview["preview"], accepted=keys)

        def card(p, t):
            with st.transaction(False) as db:
                return st.get_task(db, p, t)

        if "--queue" in sys.argv:
            return queue_scenario(st, api, card)

        a, b = [api("newProject", name="Sample " + name)["p"] for name in ("A", "B")]
        initial = apply(a, *read(a, 1))
        other = apply(b, *read(b, 2))
        first, kept = [i["t"] for i in initial["items"]]
        second = other["items"][0]["t"]
        assert initial["items"][0]["id"] == other["items"][0]["id"] == "TASK-101"
        before = card(b, second)
        packet, preview = read(a, 3)
        assert len(preview["changes"]) == 5
        edited = dict(card(a, first), title="Local backup checklist", due="2027-04-03")
        api("edit", **edited)
        try:
            apply(a, packet, preview)
        except st.Problem:
            pass
        else:
            raise AssertionError("Stale review accepted")
        packet, preview = read(a, 3)
        assert [row["key"] for row in preview["changes"] if row["conflict"]] == ["TASK-101.title"]
        apply(a, packet, preview)
        packet, preview = read(a, 5)
        assert any(c["key"] == "TASK-102.missing" and not c["selectable"] for c in preview["changes"])
        result = apply(a, packet, preview)
        tasks = {i["id"]: i for i in result["items"]}
        assert tasks["TASK-101"]["status"] == "done" and tasks["TASK-101"]["t"] == first
        assert tasks["TASK-102"]["t"] == kept and tasks["TASK-103"]["t"]
        current = card(a, first)
        assert all(current[k] == edited[k] for k in ("title", "due", "status", "profile"))
        assert read(a, 5)[1]["state"] == "duplicate"
        assert apply(a, packet, preview)["state"] == "duplicate"
        assert card(a, first) == current and card(b, second) == before
        assert apply(b, *read(b, 4))["items"][0]["t"] == second
        assert card(a, first) == current
        print("OK: A r1-r3, B r1-r2, stale preview, local edit, retained ID, replay, offline")


if __name__ == "__main__":
    main()
    if "--queue" not in sys.argv:
        subprocess.run([sys.executable, "-B", __file__, "--queue"], timeout=40, check=True)
