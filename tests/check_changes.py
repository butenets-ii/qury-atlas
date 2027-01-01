"""Two independent grants, an in-flight edit and a private review cursor."""
import json
import os
import sys
import tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def exercise(st, path):
    # Start with the actual schema used by 0.6.0.
    with closing(st.connect()) as db:
        db.executescript(st.SCHEMA + st.UPGRADE)
        st.seed(db)
        db.execute("INSERT INTO grants VALUES('reader','P-FIELD')")
    st.initialize()
    assert len(list(path.glob("schema2-*.sqlite3"))) == 1
    with st.transaction(True) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3

        def call(op, p, actor="owner", **kwargs):
            return st.api(db, actor, dict(op=op, p=p, **kwargs))

        def denied(op, p, code, **kwargs):
            try:
                call(op, p, **kwargs)
            except st.Problem as exc:
                assert exc.status == code
            else:
                raise AssertionError(op)

        a, b = "P-STUDIO", "P-FIELD"
        denied("changes", a, 403, actor="reader")
        x = call("changes", b, actor="reader")
        assert [v["p"] for v in x["projects"]] == [b]
        other = x["selected"]["receipt"]
        denied("markChanges", b, 409, **other, confirmed=True)
        call("markChanges", b, actor="reader", **other, confirmed=True)
        assert call("changes", b)["selected"]["count"] == 2
        assert call("changes", b, actor="reader")["selected"]["count"] == 0

        initial = call("changes", a)["selected"]
        receipt = initial["receipt"]
        denied("markChanges", b, 409, **receipt, confirmed=True)
        denied("markChanges", a, 409, **dict(receipt, through=receipt["through"]+1), confirmed=True)
        call("attach", a, t="T-101", rev=1, run=1, name="private-name.txt", content="YWJj")
        events = st.history(db, a)
        for state in ("saved", "duplicate"):
            assert call("markChanges", a, **receipt, confirmed=True)["state"] == state
        assert st.history(db, a) == events
        current = call("changes", a)["selected"]
        assert current["count"] == 1 and current["rows"][0]["kind"] == "attachment"
        assert "private-name" not in json.dumps(current) and "meta" not in current["rows"][0]
        assert call("changes", b)["selected"]["count"] == 2
        sample = call("officeSample", a, index=1)
        review = call("officePreview", a, **sample)
        call("officeApply", a, **sample, preview=review["preview"], confirmed=True,
             accepted=[c["key"] for c in review["changes"]])
        view = call("changes", a)["selected"]
        assert any(r["kind"] == "officeImport" and r["revision"] == 1 for r in view["rows"])
        assert "Verify backup" not in json.dumps(view)
        st.validate(db)

    # Exercise a boundary by enqueuing a batch plus one visible event.
    with st.transaction(True) as db:
        for n in range(51):
            st.event(db, b, "T-201", "decision", "Synthetic", {"version": "demo-02"})
        x = call("changes", b, actor="reader")["selected"]
        assert len(x["rows"]) == 50 and x["count"] == 51
        call("markChanges", b, actor="reader", **x["receipt"], confirmed=True)
        assert call("changes", b, actor="reader")["selected"]["count"] == 1
        assert call("changes", b)["selected"]["count"] == 53
    print("Schema 2 to 3, scoped acknowledgements, race, privacy, Office and batch boundary OK")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                os.environ.pop(key)
        os.environ["ATLAS_DATA"] = tmp
        sys.path.insert(0, str(ROOT))
        import storage
        exercise(storage, Path(tmp))
