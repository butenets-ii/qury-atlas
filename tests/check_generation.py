"""Exercise only a synthetic adapter. No network, credentials or live data."""
from pathlib import Path
import os
import sys
import tempfile
import json
import time
from threading import Event
from concurrent.futures import CancelledError


def main():
    with tempfile.TemporaryDirectory(prefix="atlas-contract-") as tmp:
        for k in list(os.environ):
            if k.startswith("ATLAS_"):
                del os.environ[k]
        os.environ.update(ATLAS_DATA=tmp,ATLAS_EMPTY="1")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
        def deny_network(name,args):
            if name.startswith("socket."):
                raise AssertionError("network")
        sys.addaudithook(deny_network)
        import generation as gen
        import storage as st
        import permits
        import project_transfer as transfer
        import transfer_validation as validation
        assert st.DATA.resolve()==Path(tmp).resolve()
        st.initialize()
        desk=permits.Desk(lambda _:True)
        def call(op,**data):
            with st.transaction(True) as db:
                return st.api(db,"owner",dict(data,op=op))
        def send(op,session="owner-session",actor="owner",**data):
            return desk.handle(actor,session,dict(data,op=op))
        def denied(fn,*args,**data):
            try:
                fn(*args,**data)
            except st.Problem:
                return
            raise AssertionError("not blocked")

        # A valid declaration is never a working connection.
        ids=call("firstProject",name="Stage",title="Stage cues",profile="Astra",role="Editor",
                 goal="Choose the lighting",next="Private note")
        p=ids["p"]
        status=call("generationStatus",p=p,raw=gen.encode(gen.EXAMPLE))
        assert status["report"]["compatible"] and not status["connected"]
        for key,value in [("fallback",True),("memoryEnforced",False),("cancel",0)]:
            assert key in gen.inspect(dict(gen.EXAMPLE,**{key:value}))["issues"]
        caps=dict(gen.LIMITS,memoryMiB=2049,downloadMiB=601)
        assert set(gen.inspect(dict(gen.EXAMPLE,limits=caps))["issues"])=={"memoryMiB","downloadMiB"}
        denied(gen.inspect,dict(gen.EXAMPLE,endpoint="forbidden"))
        denied(gen.parse,'{"model":"one","model":"two"}')
        stopped=Event()
        stopped.set()
        for signal,deadline in [(stopped,time.monotonic()+5),(Event(),time.monotonic()-1)]:
            try:
                gen.run("J",{},'',signal,deadline)
            except CancelledError:
                pass
            else:
                raise AssertionError("cancel/deadline")
        request=dict(schema=gen.SCHEMA,requestId="J",model=gen.MODEL,limits=gen.LIMITS,
                     input=gen.PROBE,inputSha256=gen.digest(gen.PROBE))
        reply=gen.Synthetic().generate(request,Event(),time.monotonic()+2)
        denied(gen.validate,dict(reply,synthetic=False),request)
        denied(gen.validate,dict(reply,requestId="another"),request)

        base=dict(ids,rev=1,run=1)
        denied(send,"generationPreview",**base,actor="reader",selection=[])
        denied(send,"generationPreview",**base,selection=["links"])
        old=send("generationPreview",**base,selection=[])
        assert json.loads(old["prompt"])=={"sample":gen.PROBE}
        call("import",**base,source="Workshop",version="cue-1",role="Editor",text="Earlier result")
        denied(send,"generationAllow",ticket=old["ticket"],confirmed=True)
        cancelled=call("newTask",p=p,title="Alternate",role="Editor",profile="Astra",status=st.STATES[1])
        v=send("generationPreview",**cancelled,rev=1,run=1,selection=[])
        j=send("generationAllow",ticket=v["ticket"],confirmed=True)
        denied(send,"localCancel",**cancelled,id=j["id"])
        send("generationCancel",**cancelled,id=j["id"])
        assert call("task",**cancelled)["task"]["job"]["state"]=="settled"

        v=send("generationPreview",**ids,rev=2,run=1,selection=["goal"])
        assert json.loads(v["prompt"])=={"goal":"Choose the lighting"}
        permit=dict(ticket=v["ticket"],confirmed=True)
        denied(send,"generationAllow",session="different",**permit)
        send("generationAllow",**permit)
        denied(send,"generationAllow",**permit)
        until=time.monotonic()+9
        while time.monotonic()<until:
            task=call("task",**ids)
            if task["task"]["job"]["state"]!="running":
                break
            time.sleep(.1)
        desk.close()
        assert task["task"]["job"]["state"]=="completed" and task["task"]["result"]=="Earlier result"
        event,=[e for e in task["events"] if e["kind"]=="jobResult"]
        assert event["meta"]["synthetic"] is True and event["body"]==gen.RECEIPT
        with st.transaction() as db:
            data,blobs=transfer.capture(db,p)
            validation.validate(data,blobs)
            item=next(e for e in data["events"] if e["kind"]=="jobResult")
            item["meta"]["synthetic"]=False
            denied(validation.validate,data,blobs)
        print("Contract only: offline, caps, cancellation, scope, receipt, prior result, transfer OK")


if __name__=="__main__":
    main()
