"""Windows smoke test. Edge CLI, disposable profiles, actual Start-Atlas.cmd."""
import http.client
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

TESTS=Path(__file__).resolve().parent
ROOT=TESTS.parent
EDGE=Path(os.environ.get("ProgramFiles(x86)",r"C:\Program Files (x86)"))/"Microsoft/Edge/Application/msedge.exe"


def send(op,expected=200,cookie="",host=None,origin=None,**kwargs):
    u=urlsplit(address)
    conn=http.client.HTTPConnection(u.hostname,u.port,timeout=8)
    conn.request("POST","/api",json.dumps(dict(op=op,**kwargs)).encode(),{
        "Content-Type":"application/json","Cookie":cookie,
        "Host":host or u.netloc,"Origin":origin or address})
    r=conn.getresponse()
    body=r.read()
    conn.close()
    assert r.status==expected,(op,r.status,body[:100])
    if op=="login" and r.status==200:
        return r.getheader("Set-Cookie").split(";")[0]
    return body if op in ("zip","projectZip","packetZip","transferZip") else json.loads(body)


def ticket(who="owner"):
    return atlas.issue(address,who).split("#login=")[1]


@contextmanager
def start():
    global address
    proc=subprocess.Popen(["cmd.exe","/d","/c","Start-Atlas.cmd","--check"],cwd=work,
        stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",
        creationflags=subprocess.CREATE_NO_WINDOW)
    line=proc.stdout.readline()
    assert line.startswith("Qury Atlas 1.4.0 http://127.0.0.1:"),line
    address=line.split()[-1]
    try:
        yield
    finally:
        send("stop",cookie=send("login",code=ticket()))
        assert proc.wait(timeout=12)==0


def browser(width,name,expected=None):
    profile=work/("edge-"+name)
    args=[str(EDGE),"--headless","--no-first-run","--no-default-browser-check",
          "--disable-background-networking","--disable-extensions","--disable-sync",
          "--disable-gpu","--disable-component-update","--disable-features=msEdgeFirstRunExperience",
          "--user-data-dir="+str(profile),"--window-size="+str(width)+",1050",
          "--virtual-time-budget=18000","--hide-scrollbars"]
    if expected:
        args.append("--dump-dom")
    else:
        args.append("--screenshot="+str(TESTS/("preview-"+name+".png")))
    args.append(atlas.issue(address))
    p=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,timeout=55,cwd=work,
                     creationflags=subprocess.CREATE_NO_WINDOW)
    if expected:
        out=p.stdout.decode("utf-8","replace")
        match=re.search(r'data-test="(.*?)"',out)
        if not match or match[1]!=expected:
            print("Edge",p.returncode,len(out),(match[1] if match else "no mark"),
                  re.sub("<[^>]+>"," ",out)[-750:],p.stderr.decode("utf8","replace")[-450:])
            raise AssertionError(name)
        print(expected,"viewport",re.search(r'data-width="(.*?)"',out)[1],flush=True)
        saved=re.search(r'data-saved="(.*?)"',out)
        return saved[1] if saved else None
    else:
        assert p.returncode==0


def access():
    send("board",401)
    send("board",403,host="invalid.test")
    send("board",403,origin="https://invalid.test")
    code=ticket()
    owner=send("login",code=code)
    send("login",401,code=code)
    with atlas.transaction(True) as db:
        db.execute("INSERT INTO grants VALUES('test-reader','P-FIELD')")
    viewer=send("login",code=ticket("test-reader"))
    assert [p["p"] for p in send("board",cookie=viewer)["projects"]]==["P-FIELD"]
    send("task",403,cookie=viewer,p="P-STUDIO",t="T-101")
    send("zip",403,cookie=viewer,p="P-STUDIO",t="T-101",rev=1)
    send("note",403,cookie=viewer,p="P-FIELD",t="T-201",rev=1,run=1,text="x")
    for op in ("firstProject","loadExample","recoveryList","testRestore","prepareRollback","operations","createBackup","checkDatabase","calendarPreview","calendarExport","officeReport","officeSample","officePreview","officeApply","providerPlan","previewRequest","ownerRequest","previewMerge","mergeReply","undoMerge","transferPreview","transferZip","inspectTransfer","applyTransfer"):
        send(op,403,cookie=viewer,p="P-FIELD")
    send("task",404,cookie=owner,p="P-FIELD",t="T-101")
    send("newTask",400,cookie=owner,p="P-FIELD",title="test",profile="Astra",role="QA",
         status="В работе",deps=["T-101"])
    print("access, once, host/origin, project isolation OK",flush=True)
    return owner


def check_zip():
    login=send("login",code=ticket())
    raw=send("zip",cookie=login,p="P-STUDIO",t="T-101",n=4)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert set(z.namelist())=={"context.json","ASSIGNMENT.txt"}
        ctx=json.loads(z.read("context.json"))
        assert ctx["t"]=="T-101" and ctx["profile"]=="Astra" and ctx["run"]==3
        assert ctx["version"]=="demo-a19c72" and "DEMO-42" in ctx["decision"]
        assert "events" not in ctx and "Field Notes" not in z.read("ASSIGNMENT.txt").decode()
        print("ZIP OK",ctx["t"],ctx["run"],ctx["version"],flush=True)


if __name__=="__main__":
    assert EDGE.exists()
    with tempfile.TemporaryDirectory(dir=TESTS,prefix="qa-check-",ignore_cleanup_errors=True) as tmp:
        work=Path(tmp).resolve()
        assert work.parent==TESTS and work.name.startswith("qa-check-")
        os.environ["ATLAS_DATA"]=str(work/"state")
        for key in ("ATLAS_SAMPLE","ATLAS_EMPTY","ATLAS_CONNECTIONS","ATLAS_PORT","ATLAS_ORIGIN"):
            os.environ.pop(key,None)
        sys.path.insert(0,str(ROOT))
        import atlas
        assert atlas.DATA==work/"state"
        for f in ["atlas.py","storage.py","adapters.py","execution.py","handoff.py","office.py","operations.py","calendar_export.py","project_changes.py","owner_requests.py","reply_merge.py","project_transfer.py","transfer_validation.py","recovery.py","received.py","permits.py","model_routes.py","local_model.py","generation.py","Start-Atlas.cmd"]:
            shutil.copy2(ROOT/f,work/f)
        shutil.copytree(ROOT/"web",work/"web")
        if "--qwen" in sys.argv:
            # Test-only injection in a disposable copy, never in the source web server.
            # No Docker transport, assets or live operator endpoint are in this build.
            os.environ["ATLAS_EMPTY"]="1"
            server=work/"atlas.py"
            assert not (work/"qwen_cpu.py").exists() and work.name.startswith("qa-check-")
            start_code=server.read_text("utf8")
            anchor="        main()\n"
            assert start_code.count(anchor)==1
            mock="""        class Stub:
            def available(self):
                return True
            def capabilities(self):
                return permits.generation.Q_CAPS
            def generate(self,request,signal,deadline):
                raise AssertionError("no inference")
        main(Stub())
"""
            server.write_text(start_code.replace(anchor,mock),"utf8")
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"qwen.js").read_bytes()
            def qwen_step(phase,width,capture=False):
                app.write_bytes(source+b"\nconst qwenMock=true,phase="+json.dumps(phase).encode()+b";\n"+fixture)
                browser(width,"qwen-"+phase,None if capture else "qwen-ok")
            with start():
                cookie=send("login",code=ticket())
                send("firstProject",cookie=cookie,name="Световая мастерская",title="План выставки",
                     goal="Проверить освещение витрин.",role="Редактор",profile="Локальная модель",
                     next="Для владельца")
                if "--preview" in sys.argv:
                    qwen_step("preview",1340,True)
                qwen_step("preview",1340)
                qwen_step("cancel",500)
        elif "--generation" in sys.argv:
            os.environ["ATLAS_EMPTY"]="1"
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"generation.js").read_bytes()
            def step(phase,width,expected=None):
                app.write_bytes(source+b"\nconst phase="+json.dumps(phase).encode()+b";\n"+fixture)
                browser(width,"gen-"+phase,expected)
            with start():
                cookie=send("login",code=ticket())
                send("firstProject",cookie=cookie,name="Световая мастерская",title="План выставки",
                     goal="Подготовить краткий план проверки света.",role="Редактор",profile="Astra",
                     next="Только для владельца")
                if "--preview" in sys.argv:
                    step("capabilities",1440)
                    step("preview",500)
                step("cancel",500,"contract-ok")
                step("office",1140,"queue-ok")
        elif "--local-model" in sys.argv:
            import time
            os.environ["ATLAS_EMPTY"]="1"
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"local_model.js").read_bytes()
            def local_step(step):
                app.write_bytes(source+b"\nconst localStep="+json.dumps(step).encode()+b";\n"+fixture)
            with start():
                cookie=send("login",code=ticket())
                p=send("newProject",cookie=cookie,name="Световая мастерская")["p"]
                step="Проверить схему освещения в третьем зале."
                ids=send("newTask",cookie=cookie,p=p,role="Редактор",title="Открытие выставки",
                         status=send("board",cookie=cookie)["states"][1],profile="Astra",summary=step,
                         facts="Старая заявка отменена.",next="Плакаты уже готовы.")
                send("decision",cookie=cookie,**ids,rev=1,run=1,text="Сохранить мягкий свет в зале графики",version="gallery-2")
                if "--preview" in sys.argv:
                    local_step("mobile")
                    browser(500,"local-mobile")
                local_step("allow")
                browser(500,"local-allow","local-ok")
                for _ in range(50):
                    card=send("task",cookie=cookie,**ids)["task"]
                    if card["job"]["state"]!="running":break
                    time.sleep(.2)
                assert card["result"]==step and card["job"]["state"]=="completed"
                assert card["job"]["kind"]=="local" and card["job"]["cost"]==0
                print("Saved CPU result",card["job"]["model"],"snapshot",card["snapshot"])
                if "--preview" in sys.argv:
                    local_step("desktop")
                    browser(1440,"local")
                local_step("office")
                browser(1220,"office-read","office-ok")
        elif "--permits" in sys.argv:
            os.environ["ATLAS_EMPTY"]="1"
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"permits.js").read_bytes()
            def prepare_step(step):
                app.write_bytes(source+b"\nconst trialStep="+json.dumps(step).encode()+b";\n"+fixture)
            with start():
                cookie=send("login",code=ticket())
                ids=send("firstProject",cookie=cookie,name="Световая мастерская",title="План света для галереи",
                         goal="Подобрать освещение для трёх залов",role="Редактор",profile="Astra")
                send("decision",cookie=cookie,**ids,rev=1,run=1,text="Сохранить мягкий свет в зале графики",version="gallery-2")
                if "--preview" in sys.argv:
                    prepare_step("desktop")
                    browser(1440,"runners")
                    prepare_step("mobile")
                    browser(500,"runners-mobile")
                prepare_step("queue")
                browser(500,"trial-cancel","trial-ok")
        elif "--roundtrip" in sys.argv:
            import base64,hashlib
            os.environ["ATLAS_EMPTY"]="1"
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"roundtrip.js").read_bytes()
            primary=atlas.AUTH
            def prepare(step,content=b""):
                settings=json.dumps(dict(step=step,content=base64.b64encode(content).decode(),
                                         sha=hashlib.sha256(content).hexdigest())).encode()
                app.write_bytes(source+b"\nconst roundTrip="+settings+b";\n"+fixture)
            with start():
                if "--preview" in sys.argv:
                    browser(1440,"welcome")
                prepare("origin")
                packet=base64.b64decode(browser(1440,"primary","sent"),validate=True)
                assert packet.startswith(b"PK")
            atlas.AUTH=work/"qa-check-reviewer"/"state"/"local-auth.sqlite3"
            os.environ["ATLAS_DATA"]=str(atlas.AUTH.parent)
            with start():
                if "--preview" in sys.argv:
                    prepare("preview",packet)
                    browser(500,"assignment-mobile")
                prepare("reply",packet)
                reply=base64.b64decode(browser(500,"reviewer","replied"),validate=True)
                assert json.loads(reply)["source"]=="Lighting review"
                assert not send("board",cookie=send("login",code=ticket()))["projects"]
            atlas.AUTH=primary
            os.environ["ATLAS_DATA"]=str(primary.parent)
            with start():
                prepare("return",reply)
                browser(1440,"primary-return","returned")
            print("First card, evidence, packet, independent reply and reviewed result OK")
        elif "--recovery" in sys.argv:
            import hashlib
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"recovery.js").read_bytes()
            def prepare(step):
                app.write_bytes(source+b"\nconst recoveryCase="+json.dumps(step).encode()+b";\n"+fixture)
            with start():
                owner=send("login",code=ticket())
                send("recoveryList",403,cookie=send("login",code=ticket("reader")))
                key=dict(cookie=owner,p="P-STUDIO",t="T-101",run=1)
                send("attach",**key,rev=1,name="route.txt",content="QXRsYXM=")
                fid=send("task",cookie=owner,p=key["p"],t=key["t"])["task"]["files"][0]["id"]
                send("decision",**key,rev=2,text="Route B",evidence=fid)
                send("snapshot",**key,rev=3)
                send("createBackup",cookie=owner,confirmed=True,requestId="f"*32)
                send("newTask",cookie=owner,p="P-FIELD",profile="Claude",role="Editor",status="В работе",title="Draft the poster")
                digest=hashlib.sha256((atlas.DATA/"atlas.sqlite3").read_bytes()).hexdigest()
                if "--preview" in sys.argv:
                    prepare("preview")
                    browser(1440,"recovery")
                    browser(500,"recovery-mobile")
                prepare("stage")
                browser(1440,"recovery-stage","prepared-ok")
                assert hashlib.sha256((atlas.DATA/"atlas.sqlite3").read_bytes()).hexdigest()==digest
            with start():
                prepare("restart")
                browser(500,"recovery-restart","restart-ok")
                assert hashlib.sha256((atlas.DATA/"atlas.sqlite3").read_bytes()).hexdigest()==digest
                assert not list(atlas.DATA.glob(".restore-check-*"))
                print("Prepared folder survives restart. Working database unchanged.")
        elif "--transfer" in sys.argv:
            import base64,hashlib
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"transfer.js").read_bytes()

            def prepare(step,**kw):
                settings=json.dumps(dict(step=step,**kw)).encode()
                app.write_bytes(source+b"\nconst transferFixture="+settings+b";\n"+fixture)
            with start():
                owner=send("login",code=ticket())
                p=send("newProject",cookie=owner,name="Mosaic Gallery",color="teal")["p"]
                fields=dict(p=p,profile="Astra",role="Curator",status="В работе",cookie=owner)
                item=send("newTask",**fields,title="Plan exhibition",due="2030-10-15")
                send("newTask",**fields,title="Prepare the guide",deps=[item["t"]])
                key=dict(item,cookie=owner,run=1)
                send("attach",**key,rev=1,name="gallery.txt",content="TW9zYWlj")
                f=send("task",cookie=owner,**item)["task"]["files"][0]["id"]
                send("decision",**key,rev=2,text="North door",evidence=f,version="v2")
                send("schedule",**key,rev=3,due="2030-10-17",priority="high")
                send("note",**key,rev=4,text="External reference /offline/gallery.pdf")
                view=send("transferPreview",cookie=owner,p=p)
                raw=send("transferZip",cookie=owner,p=p,seal=view["seal"],confirmed=True)
                assert hashlib.sha256(raw).hexdigest()==view["sha256"]
                assert b"P-STUDIO" not in raw and b"P-FIELD" not in raw
                prepare("export",p=p,sha=view["sha256"])
                browser(1440,"transfer-export","export-ok")
            atlas.AUTH=work/"qa-check-destination"/"state"/"local-auth.sqlite3"
            os.environ["ATLAS_DATA"]=str(atlas.AUTH.parent)
            os.environ["ATLAS_EMPTY"]="1"
            setup=dict(**item,f=f,content=base64.b64encode(raw).decode(),sha=view["sha256"])
            with start():
                other=send("newProject",cookie=send("login",code=ticket()),name="Studio notes")["p"]
                if "--preview" in sys.argv:
                    prepare("preview",**setup)
                    browser(1440,"transfer")
                    browser(500,"transfer-mobile")
                prepare("import",**setup)
                browser(1440,"transfer-import","import-ok")
            with start():
                prepare("restored",**setup)
                browser(500,"transfer-restored","restored-ok")
                owner=send("login",code=ticket())
                assert {x["p"] for x in send("board",cookie=owner)["projects"]}=={p,other}
                assert send("download",cookie=owner,**item,id=f)["content"]=="TW9zYWlj"
                print("Separate instances, SHA-256, two projects and attachment OK")
        elif "--merge" in sys.argv:
            app=work/"web/app.js"
            source=app.read_bytes()
            fixture=(TESTS/"merge.js").read_bytes()

            def seed_reply(cookie,en=False):
                key=dict(cookie=cookie,p="P-STUDIO",t="T-101")
                def card():
                    return send("task",**key)
                def update(op,**fields):
                    task=card()["task"]
                    return send(op,**key,run=task["run"],rev=task["rev"],**fields)
                update("decision",version="plan-1",text="East entrance" if en else "Восточный вход")
                initial=card()
                receipt=update("makePacket",confirmed=True,requestId="test-route-review",
                               projectRev=initial["projectRev"],files=[])
                package=send("packetZip",packetId=receipt["packetId"],**key)
                with zipfile.ZipFile(io.BytesIO(package)) as bundle:
                    obj=json.loads(bundle.read("reply.json"))
                current=card()["task"]
                current.update(title="Tour through the north gallery" if en else "Экскурсия через северную галерею",
                               summary="North entrance only" if en else "Вход только с севера",due="2030-05-12")
                send("edit",cookie=cookie,**current)
                update("decision",version="plan-2",text="North entrance" if en else "Северный вход",
                       supersedes=initial["decisions"][-1]["id"])
                obj.update(source="Studio review" if en else "Редактор выставки",
                           text="All three galleries checked." if en else "Проверены все три зала.",
                           changes=dict(title="Tour from the east hall" if en else "Маршрут от восточного зала",
                                        due="2030-05-15",next="Proofread labels" if en else "Вычитать подписи",
                                        decision=initial["task"]["decision"],floor="2"))
                return obj

            def prepare(reply,preview=False):
                config=dict(reply=reply,preview=preview)
                app.write_bytes(source+("\nconst mergeFixture="+json.dumps(config)+";\n").encode()+fixture)
            with start():
                old=access()
                response=seed_reply(old)
                if "--preview" in sys.argv:
                    prepare(response,True)
                    browser(1440,"merge")
                prepare(response)
                browser(1440,"merge-wide","merge-ok")
            with start():
                send("board",401,cookie=old)
                browser(500,"merge-narrow","merge-restart-ok")
            if "--preview" in sys.argv:
                atlas.AUTH=work/"qa-check-en"/"state"/"local-auth.sqlite3"
                os.environ["ATLAS_DATA"]=str(atlas.AUTH.parent)
                os.environ["ATLAS_SAMPLE"]="en"
                with start():
                    prepare(seed_reply(send("login",code=ticket()),True),True)
                    browser(500,"merge-mobile")
        elif "--requests" in sys.argv:
            app=work/"web/app.js"
            source=app.read_bytes()
            def sample(cookie,p,t,question,action,scope,answer=None):
                key=dict(cookie=cookie,p=p,t=t)
                def ctx():
                    return send("task",**key)["requestContext"]
                proposal=dict(question=question,arguments="A/B",alternatives=["A","B","C"],
                    consequences="45 min",action=action,scope=scope,evidence="Demo #2")
                row=send("ownerRequest",action="open",source="manual",context=ctx(),proposal=proposal,**key)
                if answer:
                    send("ownerRequest",action=answer,comment="Layout B",context=ctx(),
                         id=row["id"],step=row["step"],**({"choice":1} if answer=="accept" else {}),**key)
            with start():
                old=access()
                sample(old,"P-FIELD","T-201","Какой формат удобнее для наблюдений?","Подготовить шаблон","Одна страница дневника","clarify")
                sample(old,"P-FIELD","T-202","Сколько дней показать на развороте?","Сравнить два макета","Только черновики","accept")
                sample(old,"P-STUDIO","T-102","Добавить к подписям короткое описание?","Обновить макет этикетки","Первый зал, три экспоната")
                if "--preview" in sys.argv:
                    app.write_bytes(source+b'\nsetTimeout(()=>location.hash="requests",800);\n')
                    browser(1440,"requests")
                app.write_bytes(source+(TESTS/"requests.js").read_bytes())
                browser(1440,"requests-wide","requests-ok")
            with start():
                send("board",401,cookie=old)
                browser(500,"requests-narrow","requests-restart-ok")
            if "--preview" in sys.argv:
                atlas.AUTH=work/"qa-check-en"/"state"/"local-auth.sqlite3"
                os.environ["ATLAS_DATA"]=str(atlas.AUTH.parent)
                os.environ["ATLAS_SAMPLE"]="en"
                app.write_bytes(source+b'\nsetTimeout(()=>location.hash="requests",800);\n')
                with start():
                    cookie=send("login",code=ticket())
                    sample(cookie,"P-STUDIO","T-101","Which gallery opens the tour?","Draft a route","One guided visit")
                    sample(cookie,"P-FIELD","T-201","How should we record sightings?","Compare layouts","One journal page","clarify")
                    sample(cookie,"P-STUDIO","T-102","Should we add a second line?","Update labels","Three draft labels","accept")
                    browser(500,"requests-mobile")
        elif "--changes" in sys.argv:
            app=work/"web/app.js"
            source=app.read_bytes()
            with start():
                old=access()
                p,t="P-STUDIO","T-101"
                def revise(op,**kwargs):
                    task=send("task",cookie=old,p=p,t=t)["task"]
                    send(op,cookie=old,p=p,t=t,rev=task["rev"],run=task["run"],**kwargs)
                revise("decision",text="First plan",version="v1")
                previous=send("task",cookie=old,p=p,t=t)["events"][-1]["id"]
                revise("decision",text="Second plan",version="v2",supersedes=previous)
                revise("handoff",profile="Claude",role="Review",model="manual",confirmed=True)
                revise("attach",name="private-name.txt",content="YWJj")
                if "--preview" in sys.argv:
                    app.write_bytes(source+b'\nsetTimeout(()=>location.hash="changes/P-STUDIO",800);\n')
                    browser(1440,"changes")
                    browser(500,"changes-mobile")
                    app.write_bytes(source+b'\nsetTimeout(()=>location.hash="plan",800);\n')
                    browser(1440,"focus")
                app.write_bytes(source+(TESTS/"changes.js").read_bytes())
                browser(1440,"changes-wide","changes-ok")
            with start():
                send("board",401,cookie=old)
                browser(500,"changes-narrow","changes-restart-ok")
        elif "--week" in sys.argv:
            app=work/"web/app.js"
            source=app.read_bytes()
            app.write_bytes(source+(TESTS/"week.js").read_bytes())
            with start():
                old=access()
                browser(1440,"week-test","week-ok")
            with start():
                send("board",401,cookie=old)
                browser(500,"week-phone","week-restart-ok")
                if "--preview" in sys.argv:
                    schedule=b'\nsetTimeout(()=>location.hash="plan",700);\n'
                    app.write_bytes(source+schedule)
                    browser(1440,"week")
                    browser(500,"narrow-week")
                    app.write_bytes(source+schedule+b'\nsetTimeout(()=>calendarForm("P-STUDIO"),1400);\n'
                                    b'setTimeout(()=>{click("pickDates");$("#editor").requestSubmit()},2000);\n')
                    browser(1320,"calendar")
        elif "--operations" in sys.argv:
            with (work/"web/app.js").open("ab") as f:
                f.write((TESTS/"ops.js").read_bytes())
            with start():
                old=access()
                browser(1440,"initial","prepared")
            shutil.copyfile(ROOT/"web/app.js",work/"web/app.js")
            with (work/"web/app.js").open("ab") as f:
                f.write(b'\nsetTimeout(()=>location.hash="project/P-STUDIO/office",850);\n')
            with start():
                send("board",401,cookie=old)
                if "--preview" in sys.argv:
                    with (work/"web/app.js").open("ab") as f:
                        f.write(b'\nsetTimeout(()=>document.querySelector(\'[data-a=officeDemo][data-k="3"]\').click(),1600);\n')
                    browser(1360,"diff")
                shutil.copyfile(ROOT/"web/app.js",work/"web/app.js")
                with (work/"web/app.js").open("ab") as f:
                    f.write((TESTS/"ops.js").read_bytes())
                browser(1440,"operations","ops-ok")
            with start():
                if "--preview" in sys.argv:
                    shutil.copyfile(ROOT/"web/app.js",work/"web/app.js")
                    with (work/"web/app.js").open("ab") as f:
                        f.write(b'\nsetTimeout(()=>location.hash="project/P-STUDIO/office",850);\n')
                    browser(1400,"office")
                    shutil.copyfile(ROOT/"web/app.js",work/"web/app.js")
                    with (work/"web/app.js").open("ab") as f:
                        f.write(b'\nsetTimeout(()=>location.hash="plan",850);\n')
                    browser(1420,"plan")
                shutil.copyfile(ROOT/"web/app.js",work/"web/app.js")
                with (work/"web/app.js").open("ab") as f:
                    f.write((TESTS/"ops.js").read_bytes())
                browser(500,"ops-phone","ops-restart-ok")
        elif "--preview" in sys.argv:
            with start():
                browser(1460,"desktop")
                browser(500,"phone")
                with (work/"web/app.js").open("ab") as f:
                    f.write(b'\nsetTimeout(()=>location.hash="task/P-STUDIO/T-101",850);\n')
                browser(1360,"card")
            shutil.copyfile(ROOT/"web/app.js",work/"web/app.js")
            atlas.AUTH=work/"qa-check-en"/"state"/"local-auth.sqlite3"
            os.environ["ATLAS_DATA"]=str(atlas.AUTH.parent)
            os.environ["ATLAS_SAMPLE"]="en"
            with start():
                browser(1440,"en")
        else:
            with (work/"web/app.js").open("ab") as f:
                f.write((TESTS/"scenario.js").read_bytes())
            with start():
                old=access()
                browser(1440,"desktop","handoff-ok")
            with start():
                send("board",401,cookie=old)
                browser(500,"phone","restart-ok")
                check_zip()
