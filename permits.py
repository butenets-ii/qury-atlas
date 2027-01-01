"""Session-bound, one-use approval for a previewed brief. No model discovery."""
from dataclasses import asdict
from hashlib import sha256
import json
from secrets import token_urlsafe
from threading import Event, RLock, Timer
from time import monotonic

import adapters
import generation
import execution
import storage as st
import model_routes as routes

UNITS={"fixture-a":1,"fixture-b":2}
DELAY=20
TTL=120
CONFIRM=90  # Keep the cancellation window inside the original lifetime.
OPS={"trialPreview","trialSettings","trialAllow","trialCancel","providerPreview","execute"}


QWEN=generation.QWEN
OPS.update({"qwenPreview","qwenAllow","qwenCancel"})
CONTRACT=generation.MODEL
OPS.update({"generationPreview","generationAllow","generationCancel"})
LOCAL=adapters.ACTION_MODEL
LOCAL_DELAY=5
OPS.update({"localPreview","localAllow","localCancel","localSettings"})


def quota(limit):
    st.require(type(limit) is int and 0<=limit<=1000,
               "Лимит от 0 до 1000 / Limit must be 0–1000")
    return limit


def local_budget(db,p):
    raw=db.execute("SELECT doc FROM projects WHERE p=?",(p,)).fetchone()
    limit=quota(json.loads(raw[0]).get("localLimit",0))
    stats=db.execute("""SELECT count(*) FILTER (WHERE state='completed'),
                                count(*) FILTER (WHERE state IN ('running','cancelling'))
                        FROM jobs WHERE p=? AND kind='local'""",(p,)).fetchone()
    return dict(adapters.action.describe(p),limit=limit,spent=stats[0],held=stats[1])


def local_settings(actor,d):
    p=st.clean(d,"p",32,True)
    with st.transaction(True) as db:
        pr=st.get_project(db,actor,p)
        require(not pr["archived"] and type(d.get("rev")) is int and d["rev"]==pr["rev"])
        limit=quota(d.get("limit"))
        stats=local_budget(db,p)
        require(limit==0 or stats["enabled"] and limit>=stats["spent"])
        stop_waiting(db,p)
        doc=json.loads(db.execute("SELECT doc FROM projects WHERE p=?",(p,)).fetchone()[0])
        doc["localLimit"]=limit
        db.execute("UPDATE projects SET rev=rev+1,doc=? WHERE p=?",(st.dump(doc),p))
        st.event(db,p,None,"project","Лимит локальной модели / Local model limit",
                 dict(st.project_fields(doc),localLimit=limit))
    return dict(ok=True,p=p)


def require(ok):
    st.require(ok,"Условия изменились. Проверьте карточку заново / Review the current card again",409)


def digest(text):
    return sha256(text.encode()).hexdigest()


def policy(data):
    enabled=data.get("enabled")
    limit=data.get("limit")
    st.require(type(enabled) is list and len(enabled)<=len(UNITS) and
               all(type(m) is str and m in UNITS for m in enabled)
               and len(set(enabled))==len(enabled) and type(limit) is int and 0<=limit<=10000,
               "Проверьте исполнителей и лимит / Check the runners and limit")
    return dict(enabled=sorted(enabled),limit=limit)


def budget(db,p):
    raw=db.execute("SELECT doc FROM projects WHERE p=?",(p,)).fetchone()
    cfg=policy(json.loads(raw[0]).get("trial",dict(enabled=[],limit=0)))
    spent=held=0
    for model,state,n in db.execute("""SELECT model,state,count(*) FROM jobs
            WHERE p=? AND kind='fixture' GROUP BY model,state""",(p,)):
        require(model in UNITS)
        if state=="completed":
            spent+=n*UNITS[model]
        if state in st.BUSY:
            held+=n*UNITS[model]
    return dict(cfg,held=held,spent=spent)


def configure(actor,d):
    with st.transaction(True) as db:
        p=st.clean(d,"p",32,True)
        pr=st.get_project(db,actor,p)
        require(not pr["archived"] and type(d.get("rev")) is int and d["rev"]==pr["rev"])
        new=policy(d)
        balance=budget(db,p)
        st.require(new["limit"]>=balance["spent"],"Лимит ниже расхода / Limit below units used",409)
        # A permission change revokes queued fixtures in this same transaction.
        stop_waiting(db,p)
        doc=json.loads(db.execute("SELECT doc FROM projects WHERE p=?",(p,)).fetchone()[0])
        doc["trial"]=new
        db.execute("UPDATE projects SET rev=rev+1,doc=? WHERE p=?",(st.dump(doc),p))
        st.event(db,p,None,"project","Тестовые исполнители / Test runners",dict(st.project_fields(doc),trial=new))
        return dict(ok=True,p=p)


def stop_waiting(db,p=None,jid=None,reason="cancelled"):
    clauses=["kind IN ('fixture','local','contract','qwen')","state IN ('running','cancelling')"]
    params=[]
    for col,v in (("p",p),("id",jid)):
        if v is not None:
            clauses.append(col+"=?")
            params.append(v)
    rows=db.execute("SELECT * FROM jobs WHERE "+" AND ".join(clauses),params).fetchall()
    for j in rows:
        db.execute("UPDATE jobs SET state='settled',finished=?,cost=0 WHERE id=?",(st.now(),j["id"]))
        local=j["kind"]=="local"
        label=("Локальная модель остановлена / Local run stopped" if local else "Тест отменён / Test cancelled")
        metadata=dict(kind="local",reason=reason) if local else dict(fixture=True,usedUnits=0)
        if j["kind"]=="qwen":
            label={"cancelled":"Qwen · отменено / Cancelled","timeout":"Qwen · время истекло / Timed out",
                   "invalid":"Qwen · ответ не принят / Response rejected",
                   "unavailable":"Qwen · недоступна / Unavailable"}.get(reason,"Qwen · прервано / Interrupted")
            metadata=dict(kind="qwen",synthetic=False,reason=reason,schema=generation.SCHEMA)
        if j["kind"]=="contract":
            label="Проверка контракта остановлена / Contract check stopped"
            metadata=dict(kind="contract",synthetic=True,reason=reason,schema=generation.SCHEMA)
        st.event(db,j["p"],j["t"],"settle",label,
                 dict(id=j["id"],run=j["n"],model=j["model"],cost=0,**metadata),author="Atlas")
        db.execute("UPDATE tasks SET rev=rev+1 WHERE p=? AND t=?",(j["p"],j["t"]))
    return len(rows)


def kind_of(model):
    return "qwen" if model==QWEN else "contract" if model==CONTRACT else "local" if model==LOCAL else "fixture"


def scope_for(db,p,t,model,held=None,selection=None,runtime=None):
    pr=st.get_project(db,"owner",p)
    a=st.get_task(db,p,t)
    require(not pr["archived"] and not pr["paused"] and not a["archived"])
    require(not db.execute("SELECT paused FROM controls").fetchone()[0])
    require(not db.execute("SELECT 1 FROM jobs WHERE p=? AND state='unknown'",(p,)).fetchone())
    require(a["status"] not in (st.STATES[2],st.STATES[-1]) and a["profile"] in pr["allowed"])
    deps=[st.get_task(db,p,k) for k in a["deps"]]
    require(all(x["status"]==st.STATES[-1] for x in deps))
    current=st.job(db,p,t,a["run"])
    if held is None:
        require(not current)
    else:
        require(current and current["id"]==held and current["state"]=="running"
                and current["kind"]==kind_of(model) and current["model"]==model)
    if model in (QWEN,CONTRACT):
        require(a["model"]=="manual")
        if model==QWEN:
            route,prompt=generation.q_route(a,selection,runtime,held is not None)
        else:
            route,prompt=generation.readiness(a,selection)
        stats=dict(limit=1,spent=0,held=1 if held else 0)
    elif model==LOCAL:
        stats=local_budget(db,p)
        st.require(stats["enabled"],"Локальная модель недоступна / Local model unavailable",409)
        require(a["model"]=="manual" and stats["limit"]>0)
        st.require(stats["limit"]-stats["spent"]-stats["held"]>=(0 if held else 1),
                   "Исчерпан лимит запросов / Run limit reached",409)
        route={k:stats[k] for k in ("kind","model","reserve","project","enabled","reason","fingerprint")}
    elif model is not None:
        stats=budget(db,p)
        require(a["model"]=="manual" and model in stats["enabled"])
        price=UNITS[model]
        require(stats["limit"]-stats["spent"]-stats["held"]>=(0 if held else price))
        route=asdict(routes.Route(p,a["profile"],"fixture",model,pr["rev"],price))
    else:
        info=execution.available(db,pr)
        require(a["model"]!="manual" and info["model"]==a["model"])
        require(pr["spent"]+pr["held"]+info["reserve"]<=pr["budget"])
        route={k:info[k] for k in ("kind","model","reserve","fingerprint")}
        stats=dict(limit=pr["budget"],spent=pr["spent"],held=pr["held"])
    try:
        if model not in (CONTRACT,QWEN):
            prompt=adapters.action.brief(a) if model==LOCAL else execution.prompt(a)
    except adapters.AdapterError:
        raise st.Problem("Нужен текст до 8 КиБ, 96 строк по 512 символов / Add text up to 8 KiB, 96 lines of 512 characters")
    st.require(model==LOCAL or len(prompt.encode())<=16384,"Сократите текст до 16 КиБ / Limit the brief to 16 KiB",413)
    pause=db.execute("SELECT max(id) FROM events WHERE p=? AND kind='pause'",(p,)).fetchone()[0]
    scope=dict(p=p,t=t,actor="owner",run=a["run"],profile=a["profile"],role=a["role"],version=a["version"],
               rev=a["rev"],projectRev=pr["rev"],pause=pause,route=route,limit=stats["limit"],
               deps={x["t"]:x["rev"] for x in deps},context=digest(prompt))
    return scope,stats,pr,a,prompt


class Desk:
    def __init__(self,active,runtime=None):
        self.runtime=runtime
        self.executing=set()
        self.lock=RLock()
        self.pending={}
        self.armed={}
        self.active=active
        self.closed=False

    def annotate(self,op,result):
        if op=="task":
            result["qwen"]=generation.q_status(self.runtime)
            tasks=[result["task"]]
        else:
            tasks=[a for project in result["projects"] for a in project["tasks"]]
        with self.lock:
            for a in tasks:
                j=a.get("job")
                if j and j["kind"]=="qwen" and j["state"]=="running":
                    j["phase"]="executing" if j["id"] in self.executing else "queued"

    def handle(self,actor,session,d):
        st.require(actor=="owner","Только владелец / Owner only",403)
        who=digest(session)
        with self.lock:
            op=d["op"]
            if op=="qwenPreview":
                require(set(d)=={"op","p","t","rev","run","selection"})
            if op=="qwenAllow":
                require(set(d)=={"op","ticket","confirmed"})
            if op=="qwenCancel":
                require(set(d)=={"op","p","t","id"})
            if op in ("trialCancel","localCancel","generationCancel","qwenCancel"):
                p,t,jid=[st.clean(d,k,32,True) for k in ("p","t","id")]
                with st.transaction(True) as db:
                    st.get_project(db,actor,p)
                    a=st.get_task(db,p,t)
                    current=st.job(db,p,t,a["run"])
                    require(current and current["id"]==jid and current["kind"]=={"localCancel":"local","trialCancel":"fixture","generationCancel":"contract","qwenCancel":"qwen"}[op]
                            and stop_waiting(db,p,jid)==1)
                self.forget(jid)
                return dict(ok=True)
            require(not self.closed and not execution._fault.is_set() and not execution._closing.is_set())
            if op in ("trialSettings","localSettings"):
                result=(local_settings if op=="localSettings" else configure)(actor,d)
                self.prune()
                return result
            now=monotonic()
            self.pending={k:v for k,v in self.pending.items() if v[1]>now}
            if op in ("trialPreview","providerPreview","localPreview","generationPreview","qwenPreview"):
                p,t=[st.clean(d,k,32,True) for k in ("p","t")]
                model=QWEN if op=="qwenPreview" else CONTRACT if op=="generationPreview" else LOCAL if op=="localPreview" else None
                if op=="trialPreview":
                    model=st.clean(d,"model",32,True)
                    require(model in UNITS)
                with st.transaction() as db:
                    scope,stats,_,a,prompt=scope_for(db,p,t,model,selection=d.get("selection"),runtime=self.runtime)
                    require(all(type(d.get(k)) is int and d[k]==a[k] for k in ("rev","run")))
                require(len(self.pending)<128)
                ticket=token_urlsafe(32)
                self.pending[digest(ticket)]=(who,now+TTL,scope,model)
                return dict(scope=scope,stats=stats,prompt=prompt,ticket=ticket,expiresIn=CONFIRM if model else TTL,
                            delay=LOCAL_DELAY if model in (LOCAL,CONTRACT,QWEN) else DELAY)
            token=digest(st.clean(d,"ticket",64))
            permit=self.pending.get(token)
            require(permit and permit[0]==who)
            _,expires,scope,model=self.pending.pop(token)
            require(d.get("confirmed") is True and op==("execute" if model is None else
                    "qwenAllow" if model==QWEN else "generationAllow" if model==CONTRACT else "localAllow" if model==LOCAL else "trialAllow"))
            p,t=scope["p"],scope["t"]
            with st.transaction(True) as db:
                selection=scope["route"].get("selection")
                fresh,_,pr,a,_=scope_for(db,p,t,model,selection=selection,runtime=self.runtime)
                require(fresh==scope and monotonic()<expires and self.active(who))
                if model is None:
                    require(all(d.get(k)==scope[k] for k in ("p","t","run","rev")))
                    result=execution.change(db,pr,a,d)
                    require(result["expected"]["fingerprint"]==scope["route"]["fingerprint"])
                    result["expectedScope"]=scope
                    result["valid"]=lambda: monotonic()<expires and self.active(who)
                else:
                    require(monotonic()<expires-TTL+CONFIRM)
                    require(db.execute("SELECT count(*) FROM jobs WHERE state IN ('running','cancelling')").fetchone()[0]<3)
                    local=model==LOCAL
                    if local or model in (CONTRACT,QWEN):
                        require(not self.executing)
                        require(not db.execute("SELECT 1 FROM jobs WHERE kind IN ('local','contract','qwen') AND state='running'").fetchone())
                    jid=st.uid("J")
                    st.checkpoint(db,pr,a)
                    kind=kind_of(model)
                    db.execute("""INSERT INTO jobs(id,p,t,n,state,kind,model,created,reserve)
                                VALUES(?,?,?,?,'running',?,?,?,0)""",
                               (jid,p,t,a["run"],kind,model,st.now()))
                    details=(dict(fingerprint=scope["route"]["fingerprint"],inputSha256=scope["context"])
                             if local or model in (CONTRACT,QWEN) else dict(reservedUnits=UNITS[model]))
                    label="Локальная модель в очереди / Local run queued" if local else "Тест в очереди / Test queued"
                    if model==QWEN:
                        details.update(synthetic=False,selection=selection,schema=generation.SCHEMA,
                                       requestId=generation.q_receipt_id(jid,scope["context"]))
                        label="Qwen · разовое разрешение / Single use"
                    if model==CONTRACT:
                        details.update(synthetic=True,selection=selection,schema=generation.SCHEMA)
                        label="Учебная проверка контракта / Synthetic contract check"
                    st.event(db,p,t,"execute",label,
                             dict(id=jid,run=a["run"],scope=digest(st.dump(scope)),model=model,kind=kind,
                                  profile=a["profile"],role=a["role"],snapshot=a["snapshot"],reserve=0,**details),
                             author=actor)
                    execution.save(db,a)
                    armed=scope_for(db,p,t,model,jid,selection,self.runtime)[0]
            if model is None:
                return execution.dispatch(result)
            delay=LOCAL_DELAY if model in (LOCAL,CONTRACT,QWEN) else DELAY
            timer=Timer(delay,self.deliver,args=(jid,))
            timer.daemon=model!=QWEN
            deadline=monotonic()+delay+(30 if model==QWEN else 10)
            self.armed[jid]=(timer,who,armed,deadline if model==QWEN else min(expires,deadline),Event())
            try:
                timer.start()
            except RuntimeError:
                with st.transaction(True) as db:
                    stop_waiting(db,p,jid)
                self.forget(jid)
                raise st.Problem("Очередь недоступна / Queue unavailable",503)
            return dict(ok=True,id=jid,delay=delay)

    def forget(self,jid):
        item=self.armed.pop(jid,None)
        if item:
            item[4].set()
            item[0].cancel()

    def deliver(self,jid):
        with self.lock:
            if jid not in self.armed:
                return
            _,who,scope,deadline,signal=self.armed[jid]
        p,t=scope["p"],scope["t"]
        model=scope["route"]["model"]
        local=model==LOCAL

        def verify(db):
            fresh,_,_,a,prompt=scope_for(db,p,t,model,jid,scope["route"].get("selection"),self.runtime)
            require(not self.closed and not execution._fault.is_set() and not execution._closing.is_set())
            require(scope==fresh and self.active(who) and monotonic()<deadline and not signal.is_set())
            return a,prompt

        try:
            # No model processing while holding a database transaction or a
            # session lock. A cancellation wins until the commit check.
            with st.transaction() as db:
                _,prompt=verify(db)
            if model==QWEN:
                with self.lock:
                    require(jid in self.armed and not signal.is_set() and not self.executing)
                    self.executing.add(jid)
                result=generation.q_run(self.runtime,jid,scope["route"],prompt,signal,deadline)
            elif model==CONTRACT:
                result=generation.run(jid,scope["route"],prompt,signal,deadline)
            elif local:
                result=adapters.action.run(p,scope["route"],prompt,signal)
                require(result["cost"]==0)
            else:
                result=routes.run(routes.Route(**scope["route"]),prompt,signal)
                require(result["cost"]==UNITS[model])
            with self.lock,st.transaction(True) as db:
                a,_=verify(db)
                db.execute("UPDATE jobs SET state='completed',finished=?,cost=0 WHERE id=?",(st.now(),jid))
                source="Atlas CPU" if local else "TEST"
                if model not in (CONTRACT,QWEN):
                    a.update(result=result["text"],result_run=a["run"],result_version=a["version"],
                             result_source=source+" · "+model+" · #"+str(a["run"]))
                extra=(dict(kind=kind_of(model),usage=result["usage"],snapshot=a["snapshot"],
                            fingerprint=scope["route"]["fingerprint"],inputSha256=scope["context"])
                       if local or model in (CONTRACT,QWEN) else dict(kind="fixture",usedUnits=UNITS[model]))
                if model==QWEN:
                    extra.update(synthetic=False,selection=scope["route"]["selection"],schema=generation.SCHEMA,
                                 requestId=result["requestId"],finish=result["finish"],outputSha256=digest(result["text"]))
                if model==CONTRACT:
                    extra.update(synthetic=True,selection=scope["route"]["selection"],schema=generation.SCHEMA)
                st.event(db,p,t,"jobResult",result["text"],
                         dict(id=jid,model=model,run=a["run"],version=a["version"],
                              profile=a["profile"],role=a["role"],cost=0,**extra),
                         author=generation.Q_AUTHOR if model==QWEN else source if local else "Atlas · TEST")
                execution.save(db,a)
        except Exception as exc:
            reason=exc.code if isinstance(exc,adapters.AdapterError) else "interrupted"
            if model==QWEN:
                reason=("timeout" if monotonic()>=deadline else "cancelled" if signal.is_set()
                        else "invalid" if isinstance(exc,st.Problem) and str(exc)==generation.INVALID
                        else "unavailable" if isinstance(exc,(OSError,RuntimeError)) else "interrupted")
            try:
                with st.transaction(True) as db:
                    stop_waiting(db,p,jid,reason=reason)
            except Exception:
                execution._fault.set()
        finally:
            with self.lock:
                self.executing.discard(jid)
                self.forget(jid)

    def prune(self):
        with self.lock,st.transaction() as db:
            for jid in list(self.armed):
                if not db.execute("SELECT 1 FROM jobs WHERE id=? AND state='running'",(jid,)).fetchone():
                    self.forget(jid)

    def close(self,session=None):
        with self.lock:
            if session is None:
                self.closed=True
            who=digest(session) if session else None
            self.pending={k:v for k,v in self.pending.items() if who and v[0]!=who}
            ids=[j for j,v in self.armed.items() if not who or who==v[1]]
            if ids:
                with st.transaction(True) as db:
                    for jid in ids:
                        stop_waiting(db,jid=jid)
            for jid in ids:
                self.forget(jid)
