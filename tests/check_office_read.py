"""One owner, two offline sources. Run in a fresh process, never on the live database."""
import os
from pathlib import Path
import sys
import tempfile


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
