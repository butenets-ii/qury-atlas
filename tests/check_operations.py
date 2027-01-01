"""Offline maintenance and planning checks. All data belongs to a disposable directory."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]


def exercise(st,ops,work):
    st.initialize()
    ops.started()
    server=SimpleNamespace(runtime="local",started=st.now(),since=time.monotonic())
    def call(op,actor="owner",**values):
        return ops.handle(server,actor,dict(op=op,**values),False)

    try:
        call("operations","guest")
        raise AssertionError("viewer")
    except st.Problem as e:
        assert e.status==403
    assert call("checkDatabase")["outcome"]=="ok"
    with patch.object(st,"validate",side_effect=st.Problem("private marker")):
        failed=call("createBackup",confirmed=True,requestId="a"*32)
        assert failed["reason"]=="copy" and "private marker" not in repr(failed)
    assert not list(ops.COPIES.iterdir())
    def backup():
        return call("createBackup",confirmed=True,requestId="b"*32)
    saved=backup()
    assert backup()==saved and saved["present"]
    status=call("operations")
    assert status["error"] and status["success"] and status["count"]==1
    path=ops.COPIES/saved["name"]
    assert hashlib.sha256(path.read_bytes()).hexdigest()==saved["sha256"]
    assert str(work) not in repr(status)
    with st.transaction() as db:
        plan=dict(op="providerPlan",p="P-STUDIO")
        local=st.api(db,"owner",dict(plan,kind="local"))
        assert not local["enabled"] and not local["contract"]["egress"]
        price=st.api(db,"owner",dict(plan,kind="openai",input_limit=32768,input_rate=1000000,
                                     output_rate=2000000))
        assert price["reserve"]==34816 and not price["contract"]["allow_network"]
    origin="https://atlas.example.invalid"
    restore=work/"restored"
    env=dict(os.environ,ATLAS_DATA=str(restore),ATLAS_PILOT="1",ATLAS_ORIGIN=origin)
    cmd=[sys.executable,"-B",str(ROOT/"storage.py"),"restore",str(path)]
    assert subprocess.run(cmd,env=env,capture_output=True,timeout=12).returncode!=0
    subprocess.run(cmd+["--pilot-origin",origin],env=env,check=True,timeout=12)
    assert (restore/".atlas-pilot").read_text("ascii")==origin
    with st.connect(restore/"atlas.sqlite3") as db:
        st.validate(db)
        assert db.execute("SELECT paused FROM controls").fetchone()[0]==1
    db.close()
    print("Maintenance, private restore, replay, failed backup and offline provider plans OK")


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as directory:
        work=Path(directory)
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                os.environ.pop(key)
        os.environ["ATLAS_DATA"]=str(work/"test")
        sys.path.insert(0,str(ROOT))
        import storage,operations
        exercise(storage,operations,work)
