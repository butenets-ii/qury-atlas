"""Small offline exercise. Use only a disposable database, never the user's workspace."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import sleep,monotonic


def main():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    with TemporaryDirectory(prefix="atlas-action-") as tmp:
        for name in list(os.environ):
            if name.startswith("ATLAS_"):
                del os.environ[name]
        os.environ.update(ATLAS_DATA=tmp,ATLAS_EMPTY="1")

        def offline(event,args):
            if event.startswith("socket."):
                raise AssertionError("unexpected network access")
        sys.addaudithook(offline)
        import storage as st, permits, project_transfer, transfer_validation
        assert st.DATA.resolve()==Path(tmp).resolve()
        st.initialize()
        desk=permits.Desk(lambda _:True)

        def call(op,**data):
            with st.transaction(True) as db:
                return st.api(db,"owner",dict(data,op=op))

        def request(op,session="first",**data):
            return desk.handle("owner",session,dict(data,op=op))

        def denied(op,**data):
            try:
                request(op,**data)
            except st.Problem:
                return
            raise AssertionError(op)

        p=call("newProject",name="Night studio")["p"]
        other=call("newProject",name="Other studio")["p"]
        step="Проверить схему освещения в третьем зале."
        def new(project):
            return call("newTask",p=project,title="Light",status=st.STATES[1],role="Editor",
                        profile="Astra",criteria="Omit this field",model="manual",summary=step,
                        facts="Старая заявка отменена.",next="Плакаты уже готовы.")
        ids=new(p)
        blocked=new(other)
        denied("localPreview",**ids,rev=1,run=1)
        request("localSettings",p=p,rev=1,limit=1)
        denied("localPreview",**blocked,rev=1,run=1)
        os.environ["ATLAS_DISABLE_LOCAL"]="1"
        denied("localPreview",**ids,rev=1,run=1)
        assert not call("board")["projects"][0]["localModel"]["enabled"]
        del os.environ["ATLAS_DISABLE_LOCAL"]
        view=request("localPreview",**ids,rev=1,run=1)
        assert set(json.loads(view["prompt"]))=={"summary","facts","next"}
        old=dict(ticket=view["ticket"],confirmed=True)
        denied("localAllow",session="other",**old)
        call("decision",**ids,rev=1,run=1,version="light-2",text="Soft lighting")
        denied("localAllow",**old)

        def allow(task,rev):
            view=request("localPreview",**task,rev=rev,run=1)
            grant=dict(ticket=view["ticket"],confirmed=True)
            j=request("localAllow",**grant)
            denied("localAllow",**grant)
            return j["id"]
        cancel=new(p)
        first=allow(cancel,1)
        denied("localPreview",**ids,rev=2,run=1)
        denied("trialCancel",**cancel,id=first)
        request("localCancel",**cancel,id=first)
        assert call("task",**cancel)["task"]["job"]["state"]=="settled"
        jid=allow(ids,2)
        until=monotonic()+9
        while monotonic()<until:
            card=call("task",**ids)
            if card["task"]["job"]["state"]!="running":
                break
            sleep(.15)
        desk.close()
        a=card["task"]
        assert a["job"]["id"]==jid and a["job"]["state"]=="completed" and a["job"]["cost"]==0
        assert a["result"]==step and a["decision"]=="Soft lighting" and a["next"]=="Плакаты уже готовы."
        e,=[v for v in card["events"] if v["kind"]=="jobResult"]
        assert e["meta"]["usage"]["field"]=="summary" and e["meta"]["model"]=="atlas-action-v1"
        with st.transaction() as db:
            budget=permits.local_budget(db,p)
            assert (budget["spent"],budget["held"])==(1,0)
            data,blobs=project_transfer.capture(db,p)
            assert "localLimit" not in data["project"]["doc"]
            transfer_validation.validate(data,blobs)
            entry=next(x for x in data["events"] if x["kind"]=="jobResult")
            entry["body"]="Invented response"
            try:
                transfer_validation.validate(data,blobs)
            except st.Problem:
                pass
            else:
                raise AssertionError("unsubstantiated response")
        print("Offline CPU / session, stale, cancel, limits, snapshot, transfer OK")
        print(a["result_source"],e["meta"]["usage"],step)


if __name__=="__main__":
    main()
