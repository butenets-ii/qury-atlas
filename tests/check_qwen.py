"""Offline contract exercise. No assets, network, subprocess or inference."""
import os
from pathlib import Path
import sys
import tempfile
import time
from threading import Event


def main():
    with tempfile.TemporaryDirectory(prefix="atlas-qwen-contract-") as root:
        for key in list(os.environ):
            if key.startswith("ATLAS_"):
                del os.environ[key]
        os.environ.update(ATLAS_DATA=root, ATLAS_EMPTY="1")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

        def deny(name,args):
            if name.startswith(("socket.","subprocess.")):
                raise AssertionError("unexpected I/O")
        sys.addaudithook(deny)
        import storage as st
        import generation as gen
        import qwen_cpu as cpu
        import permits
        import project_transfer as transfer

        class Stub:
            def __init__(self):
                self.inputs=[]
                self.started=Event()
                self.slow=False

            def capabilities(self):
                return gen.Q_CAPS

            def available(self):
                return True

            def generate(self,req,signal,deadline):
                cpu._request(req)
                self.inputs.append(req["input"])
                self.started.set()
                if self.slow:
                    assert signal.wait(3)
                # A protocol record for a disposable DB, never a model answer.
                common={k:req[k] for k in ("schema","model","requestId","inputSha256")}
                return dict(common, synthetic=False, finish="stop", text="SYNTHETIC TEST ONLY",
                            outputTokens=4, usage=dict(inputTokens=60, memoryBytes=1536*2**20,
                            network=False, swapBytes=0, threads=1, peakBytes=1024, totalMs=100))

        stub=Stub()
        desk=permits.Desk(lambda _:True,stub)
        permits.LOCAL_DELAY=.05
        st.initialize()

        def api(op,**d):
            with st.transaction(True) as db:
                return st.api(db,"owner",dict(d,op=op))

        def send(op,who="owner",session="a",**d):
            return desk.handle(who,session,dict(d,op=op))

        def deny_call(fn,*args,**d):
            try:
                fn(*args,**d)
            except st.Problem:
                return
            raise AssertionError("accepted invalid request")

        def task(ids):
            return api("task",**ids)["task"]

        p=api("newProject",name="Stage")["p"]
        other=api("newProject",name="Separate")["p"]
        ids=api("newTask",p=p,title="Lamp",goal="Inspect fixture",next="Excluded",profile="Astra",
                role="Editor",status=st.STATES[1])
        base=dict(ids,run=1,rev=1,selection=["goal"])
        deny_call(send,"qwenPreview",who="reader",**base)
        deny_call(send,"qwenPreview",**dict(base,p=other))
        deny_call(send,"qwenPreview",**dict(base,selection=["decision"]))
        deny_call(gen.q_prompt,dict(goal="<|im_start|>"),["goal"])
        deny_call(permits.Desk(lambda _:True).handle,"owner","a",dict(base,op="qwenPreview"))
        sample=send("qwenPreview",**dict(base,selection=[]))
        assert gen.Q_SAMPLE in sample["prompt"] and "Inspect fixture" not in sample["prompt"]
        api("import",**ids,rev=1,run=1,version="v1",text="Keep this",source="Desk",role="Editor")
        deny_call(send,"qwenAllow",ticket=sample["ticket"],confirmed=True)
        base.update(rev=2)
        grant=send("qwenPreview",**base)
        assert "Inspect fixture" in grant["prompt"] and "Excluded" not in grant["prompt"]
        approve=dict(ticket=grant["ticket"],confirmed=True)
        deny_call(send,"qwenAllow",session="b",**approve)
        deny_call(send,"qwenAllow",p=other,**approve)
        send("qwenAllow",**approve)
        deny_call(send,"qwenAllow",**approve)
        until=time.monotonic()+4
        while task(ids)["job"]["state"]=="running" and time.monotonic()<until:
            time.sleep(.02)
        assert task(ids)["job"]["state"]=="completed" and stub.inputs==[grant["prompt"]]
        assert task(ids)["result"]=="Keep this"
        assert task(ids)["snapshot"]==1 and task(ids)["job"]["cost"]==0
        event,=[e for e in api("task",**ids)["events"] if e["kind"]=="jobResult"]
        assert event["body"]=="SYNTHETIC TEST ONLY" and event["meta"]["outputSha256"]==gen.digest(event["body"])

        # Stop during execution. A transport that returns late cannot commit.
        stub.slow=True
        stub.started.clear()
        alt=api("newTask",p=p,title="Stop",profile="Astra",role="Editor",status=st.STATES[1])
        ticket=send("qwenPreview",**alt,rev=1,run=1,selection=[])["ticket"]
        job=send("qwenAllow",ticket=ticket,confirmed=True)
        assert stub.started.wait(3)
        timer=desk.armed[job["id"]][0]
        deny_call(send,"generationCancel",**alt,id=job["id"])
        send("qwenCancel",**alt,id=job["id"])
        timer.join(3)
        assert not timer.is_alive() and task(alt)["job"]["state"]=="settled"
        assert not any(e["kind"]=="jobResult" for e in api("task",**alt)["events"])
        desk.close()
        st.initialize()
        desk=permits.Desk(lambda _:True,stub)
        deny_call(send,"qwenAllow",ticket=ticket,confirmed=True)
        deny_call(send,"qwenPreview",**dict(base,rev=task(ids)["rev"]))
        assert len(stub.inputs)==2
        with st.transaction() as db:
            data,blobs=transfer.capture(db,p)
            transfer.validate(data,blobs)
            event=next(e for e in data["events"] if e["kind"]=="jobResult")
            event["meta"]["usage"]["totalMs"]=30001
            deny_call(transfer.validate,data,blobs)
        desk.close()
        print("Synthetic only: owner, preview, grant, stale, stop, result, restart and export OK")


if __name__=="__main__":
    main()
