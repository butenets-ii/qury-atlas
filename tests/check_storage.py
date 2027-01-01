"""Run an actual isolated Atlas service against a loopback-only test adapter."""
from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread, Event
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import zipfile
from check_adapter import Stub

ROOT=Path(__file__).resolve().parents[1]


def send(op,status=200,**data):
    client=HTTPConnection("127.0.0.1",port,timeout=10)
    body=json.dumps(dict(data,op=op)).encode()
    client.request("POST","/api",body,{"Cookie":session,"Content-Type":"application/json","Origin":origin})
    r=client.getresponse()
    result=r.read()
    client.close()
    assert r.status==status,(op,r.status,result[:120])
    if op=="login":
        return r.getheader("Set-Cookie").split(";")[0]
    if op.endswith("Zip") and status==200:
        return zipfile.ZipFile(io.BytesIO(result))
    return json.loads(result)


def card():
    return send("task",**ids)["task"]


def revision():
    a=card()
    return dict(ids,run=a["run"],rev=a["rev"])


def wait(state):
    for _ in range(100):
        current=card()
        if current.get("job") and current["job"]["state"]==state:
            return current
        time.sleep(.05)
    raise AssertionError(state)


@contextmanager
def serve():
    global session
    session=""
    cmd=[sys.executable,"-B","atlas.py"]
    service=subprocess.Popen(cmd+["--serve"],env=env,cwd=package,stdout=subprocess.PIPE)
    try:
        assert service.stdout.readline().decode().strip().endswith(origin)
        link=subprocess.check_output(cmd+["--issue"],env=env,cwd=package).decode().strip()
        assert link.startswith(origin+"/#login=")
        session=send("login",code=link.split("=")[1])
        yield
    finally:
        if session:
            send("stop")
        if service.poll() is None and not session:
            service.terminate()
        service.wait(timeout=10)


def check():
    global ids
    ids=dict(p="P-STUDIO",t="T-101")
    with serve():
        assert send("board")["version"]=="1.4.0"
        send("probe",p="P-FIELD",status=409)
        assert send("probe",p="P-STUDIO")["kind"]=="test"
        send("attach",400,**revision(),name="../x.txt",content="YQ==")
        send("attach",**revision(),name="brief.txt",content="YQ==")
        fid=card()["files"][0]["id"]
        send("download",404,p="P-FIELD",t="T-201",id=fid)
        send("decision",**revision(),text="OK",evidence=fid)
        send("note",**revision(),text="EXCLUDED-FROM-REQUEST")
        old=revision()
        transfer=dict(profile="Astra",role="Editor",model="atlas-loopback",confirmed=True)
        send("handoff",400,**old,**dict(transfer,confirmed=False))
        send("handoff",**old,**transfer)
        send("note",409,**old,text="stale")
        send("pauseAll",paused=True)
        run=dict(confirmed=True,reserve=0)
        send("execute",409,**revision(),**run)
        send("pauseAll",paused=False)
        send("execute",409,**revision(),confirmed=True,reserve=1)
        req=revision()
        run["ticket"]=send("providerPreview",**req)["ticket"]
        send("execute",**req,**run)
        send("execute",409,**req,**run)
        result=wait("completed")
        assert result["result"]=="Тестовый ответ" and result["job"]["cost"]==0
        send("execute",409,**revision(),**run)
        posts=[q for q in server.calls if q[0]=="/v1/responses"]
        assert len(posts)==1 and not posts[0][1]
        prompt=posts[0][2]["input"]
        assert all(x not in prompt for x in ["EXCLUDED-FROM-REQUEST","brief.txt","P-FIELD","office"])
        send("handoff",**revision(),**transfer)
        server.mode="hold"
        run["ticket"]=send("providerPreview",**revision())["ticket"]
        send("execute",**revision(),**run)
        assert server.started.wait(3)
        send("handoff",409,**revision(),**transfer)
        send("cancelJob",**revision(),confirmed=True)
        wait("unknown")
        server.release.set()
        send("handoff",409,**revision(),**transfer)
        send("settle",**revision(),confirmed=True,cost=0)
        send("archive",**revision(),archived=True)
        send("note",409,**revision(),text="archived")
        send("archive",**revision(),archived=False)
        project=send("board")["projects"][0]
        send("projectFlags",p=ids["p"],rev=project["rev"],favorite=False,archived=True)
        send("note",409,**revision(),text="archived")
        send("projectFlags",p=ids["p"],rev=project["rev"]+1,archived=False)
        expected=card()
    with serve():
        assert card()==expected
        info=send("board")["projects"][0]
        with send("projectZip",p=ids["p"],rev=info["rev"]) as z:
            assert z.testzip() is None
            assert z.read("tasks/T-101/materials/"+fid+".bin")==b"a"
            assert "P-FIELD" not in z.read("timeline.json").decode()
        assert len([q for q in server.calls if q[0]=="/v1/responses"])==2
        print("OK scope, artifacts, handoff, pause, hold, cancellation, settlement, export, restart")


if __name__=="__main__":
    with TemporaryDirectory(prefix="qa-service-",dir=ROOT/"tests") as folder, \
            ThreadingHTTPServer(("127.0.0.1",0),Stub) as server:
        work=Path(folder).resolve()
        assert work.parent==ROOT/"tests"
        package=work/"package"
        package.mkdir()
        for name in ("atlas.py","storage.py","execution.py","adapters.py","handoff.py","office.py","operations.py","calendar_export.py","project_changes.py","owner_requests.py","reply_merge.py","project_transfer.py","transfer_validation.py","recovery.py","received.py","permits.py","model_routes.py","local_model.py","generation.py"):
            shutil.copyfile(ROOT/name,package/name)
        shutil.copytree(ROOT/"web",package/"web")
        server.calls,server.mode,server.model=[],4,"atlas-loopback"
        server.started,server.release=Event(),Event()
        test=Thread(target=server.serve_forever,daemon=True)
        test.start()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        origin=f"http://127.0.0.1:{port}"
        config=work/"cfg"
        config.mkdir()
        (config/"P-STUDIO.json").write_text(json.dumps(dict(kind="test",project="P-STUDIO",
            port=server.server_port,model=server.model)),encoding="utf8")
        env=dict(os.environ,ATLAS_DATA=str(work/"data"),ATLAS_CONNECTIONS=str(config),
                 ATLAS_EMPTY="0",ATLAS_PORT=str(port),ATLAS_ORIGIN="",PYTHONUTF8="1")
        try:
            check()
        finally:
            server.release.set()
            server.shutdown()
            test.join()
