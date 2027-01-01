"""Focused regression for packet identity, replay, evidence scope and manual-only pilot."""
import base64
import hashlib
import http.client
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def exercise(st):
    ids=dict(p="P-STUDIO",t="T-101")

    def call(op,expected=200,actor="owner",**values):
        try:
            with st.transaction(True) as db:
                result=st.api(db,actor,dict(ids,op=op,**values))
            assert expected==200,op
            return result
        except st.Problem as e:
            assert e.status==expected,(op,e.status,str(e))

    def ident():
        a=call("task")["task"]
        return dict(rev=a["rev"],run=a["run"])

    def packet(key,**values):
        return dict(**ident(),requestId=key,projectRev=call("task")["projectRev"],
                    confirmed=True,**values)

    st.initialize()
    with st.transaction(True) as db:
        db.execute("INSERT INTO grants VALUES('viewer','P-STUDIO')")
    call("attach",name="note.txt",content=base64.b64encode(b"blue").decode(),**ident())
    f=call("task")["task"]["files"][0]["id"]
    call("decision",text="Draft",evidence=f,version="A",**ident())
    past=call("task")["decisions"][-1]["id"]
    call("decision",text="Final",version="B",supersedes=past,
         evidence="https://example.org/source?private=yes#local",**ident())
    call("decision",409,text="Again",supersedes=past,**ident())
    call("makePacket",404,**packet("wrong-file-id",files=["F-000"]))
    req=packet("valid-request-key",files=[f])
    call("makePacket",403,actor="viewer",**req)
    call("makePacket",409,**dict(req,projectRev=0))
    m=call("makePacket",**req)
    assert m==call("makePacket",**req)
    pid=m["packetId"]
    call("packetZip",403,actor="viewer",packetId=pid)
    call("packetZip",404,p="P-FIELD",t="T-201",packetId=pid)
    blob=call("packetZip",packetId=pid)
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for line in z.read("SHA256SUMS.txt").decode().splitlines():
            digest,name=line.split("  ")
            assert hashlib.sha256(z.read(name)).hexdigest()==digest
            assert b"private=yes" not in z.read(name)
        assert z.read("evidence/"+f+".txt")==b"blue"
        assert [d["state"] for d in m["decisions"]][-2:]==["cancelled","current"]
        reply=dict(json.loads(z.read("reply.json")),source="QA",text="Reviewed")
    for patch in [dict(p="P-FIELD"),dict(version="C"),dict(role="other"),dict(run=20)]:
        call("previewReply",409,reply=dict(reply,**patch))
    assert call("previewReply",reply=reply)["state"]=="ready"
    post=dict(**ident(),reply=reply,confirmed=True)
    assert call("acceptReply",**post)["state"]=="accepted"
    a=call("task")
    assert call("acceptReply",**post)["state"]=="duplicate" and call("task")==a
    call("acceptReply",409,**dict(post,reply=dict(reply,text="Another")))
    new=call("makePacket",**packet("second-request-key"))
    with zipfile.ZipFile(io.BytesIO(call("packetZip",packetId=new["packetId"]))) as z:
        assert not any(p.startswith("evidence/") for p in z.namelist())
        stale=dict(json.loads(z.read("reply.json")),source="QA",text="Old")
    call("decision",text="New version",version="C",**ident())
    call("acceptReply",409,reply=stale,confirmed=True,**ident())
    call("confirm",409,confirmed=True,resultRun=1,**ident())
    call("confirm",confirmed=True,resultRun=1,reviewedVersion=True,**ident())
    assert call("packetZip",packetId=pid)==blob
    print("Packet, evidence, scope, conflicts, replay and version review OK")


def pilot(work):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    host="atlas.example.invalid"
    origin="https://"+host
    env=dict(os.environ,ATLAS_DATA=str(work/"pilot"),ATLAS_PORT=str(port),
             ATLAS_PILOT="1",ATLAS_ORIGIN=origin)
    cmd=[sys.executable,"-B",str(ROOT/"atlas.py")]

    def refused(mode,**config):
        r=subprocess.run(cmd+[mode],env=dict(env,**config),capture_output=True,timeout=8)
        assert r.returncode!=0 and b"Traceback" not in r.stderr

    refused("--serve")
    refused("--pilot",ATLAS_CONNECTIONS=str(work/"missing"))
    refused("--pilot",ATLAS_DATA=str(work/"demo"))
    refused("--pilot",ATLAS_ORIGIN="http://"+host)
    proc=subprocess.Popen(cmd+["--pilot"],env=env,stdout=subprocess.PIPE)
    try:
        assert proc.stdout.readline().decode().strip().endswith(" pilot")
        link=subprocess.check_output(cmd+["--issue"],env=env,timeout=8).decode().strip()
        assert link.startswith(origin+"/#login=")
        def send(op,status,cookie="",**request):
            conn=http.client.HTTPConnection("127.0.0.1",port,timeout=5)
            conn.request("POST","/api",json.dumps(dict(request,op=op)),{
                "Host":host,"Origin":origin,"Content-Type":"application/json","Cookie":cookie})
            r=conn.getresponse()
            assert r.status==status,(op,r.status)
            body=json.loads(r.read())
            conn.close()
            return r.getheader("Set-Cookie"),body
        cookie,_=send("login",200,code=link.split("#login=")[1])
        assert cookie.startswith("__Host-") and "Secure" in cookie and "HttpOnly" in cookie
        key=cookie.split(";")[0]
        b=send("board",200,key)[1]
        assert b["runtime"]=="pilot" and not b["local"] and not any(p["connection"]["enabled"] for p in b["projects"])
        for op in ("execute","probe","stop"):
            send(op,403,key)
        print("Loopback pilot, origin configuration, secure cookie and manual-only policy OK")
    finally:
        proc.terminate()
        proc.wait(timeout=8)
        proc.stdout.close()


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as directory:
        work=Path(directory)
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                os.environ.pop(key)
        os.environ["ATLAS_DATA"]=str(work/"demo")
        sys.path.insert(0,str(ROOT))
        import storage
        exercise(storage)
        pilot(work)
