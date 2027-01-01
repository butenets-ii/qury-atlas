"""Session-bound, one-use approval for a previewed brief. No model discovery."""
from dataclasses import asdict
from hashlib import sha256
import json
from secrets import token_urlsafe
from threading import Event, RLock, Timer
from time import monotonic

import execution
import storage as st
import model_routes as routes

UNITS={"fixture-a":1,"fixture-b":2}
DELAY=20
TTL=120
CONFIRM=90  # Keep the cancellation window inside the original lifetime.
OPS={"trialPreview","trialSettings","trialAllow","trialCancel","providerPreview","execute"}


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


def stop_waiting(db,p=None,jid=None):
    clauses=["kind='fixture'","state IN ('running','cancelling')"]
    params=[]
    for col,v in (("p",p),("id",jid)):
        if v is not None:
            clauses.append(col+"=?")
            params.append(v)
    rows=db.execute("SELECT * FROM jobs WHERE "+" AND ".join(clauses),params).fetchall()
    for j in rows:
        db.execute("UPDATE jobs SET state='settled',finished=?,cost=0 WHERE id=?",(st.now(),j["id"]))
        st.event(db,j["p"],j["t"],"settle","Тест отменён / Test cancelled",
                 dict(id=j["id"],run=j["n"],model=j["model"],cost=0,usedUnits=0,fixture=True),author="Atlas")
        db.execute("UPDATE tasks SET rev=rev+1 WHERE p=? AND t=?",(j["p"],j["t"]))
    return len(rows)


def scope_for(db,p,t,model,held=None):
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
                and current["kind"]=="fixture" and current["model"]==model)
    if model is not None:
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
    prompt=execution.prompt(a)
    st.require(len(prompt.encode())<=16384,"Сократите текст до 16 КиБ / Limit the brief to 16 KiB",413)
    pause=db.execute("SELECT max(id) FROM events WHERE p=? AND kind='pause'",(p,)).fetchone()[0]
    scope=dict(p=p,t=t,actor="owner",run=a["run"],profile=a["profile"],role=a["role"],version=a["version"],
               rev=a["rev"],projectRev=pr["rev"],pause=pause,route=route,limit=stats["limit"],
               deps={x["t"]:x["rev"] for x in deps},context=digest(prompt))
    return scope,stats,pr,a,prompt


class Desk:
    def __init__(self,active):
        self.lock=RLock()
        self.pending={}
        self.armed={}
        self.active=active
        self.closed=False

    def handle(self,actor,session,d):
        st.require(actor=="owner","Только владелец / Owner only",403)
        who=digest(session)
        with self.lock:
            op=d["op"]
            if op=="trialCancel":
                p,t,jid=[st.clean(d,k,32,True) for k in ("p","t","id")]
                with st.transaction(True) as db:
                    st.get_project(db,actor,p)
                    a=st.get_task(db,p,t)
                    current=st.job(db,p,t,a["run"])
                    require(current and current["id"]==jid and stop_waiting(db,p,jid)==1)
                self.forget(jid)
                return dict(ok=True)
            require(not self.closed and not execution._fault.is_set() and not execution._closing.is_set())
            if op=="trialSettings":
                result=configure(actor,d)
                self.prune()
                return result
            now=monotonic()
            self.pending={k:v for k,v in self.pending.items() if v[1]>now}
            if op in ("trialPreview","providerPreview"):
                p,t=[st.clean(d,k,32,True) for k in ("p","t")]
                model=st.clean(d,"model",32,True) if op=="trialPreview" else None
                with st.transaction() as db:
                    scope,stats,_,a,prompt=scope_for(db,p,t,model)
                    require(all(type(d.get(k)) is int and d[k]==a[k] for k in ("rev","run")))
                require(len(self.pending)<128)
                ticket=token_urlsafe(32)
                self.pending[digest(ticket)]=(who,now+TTL,scope,model)
                return dict(scope=scope,stats=stats,prompt=prompt,ticket=ticket,expiresIn=CONFIRM if model else TTL,delay=DELAY)
            token=digest(st.clean(d,"ticket",64))
            permit=self.pending.get(token)
            require(permit and permit[0]==who)
            _,expires,scope,model=self.pending.pop(token)
            require(d.get("confirmed") is True and (op=="execute")== (model is None))
            p,t=scope["p"],scope["t"]
            with st.transaction(True) as db:
                fresh,_,pr,a,_=scope_for(db,p,t,model)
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
                    jid=st.uid("J")
                    st.checkpoint(db,pr,a)
                    db.execute("""INSERT INTO jobs(id,p,t,n,state,kind,model,created,reserve)
                                VALUES(?,?,?,?,'running','fixture',?,?,0)""",
                               (jid,p,t,a["run"],model,st.now()))
                    st.event(db,p,t,"execute","Тест в очереди / Test queued",
                             dict(id=jid,run=a["run"],scope=digest(st.dump(scope)),model=model,kind="fixture",
                                  profile=a["profile"],role=a["role"],snapshot=a["snapshot"],reserve=0,
                                  reservedUnits=UNITS[model]),author=actor)
                    execution.save(db,a)
                    armed=scope_for(db,p,t,model,jid)[0]
            if model is None:
                return execution.dispatch(result)
            timer=Timer(DELAY,self.deliver,args=(jid,))
            timer.daemon=True
            self.armed[jid]=(timer,who,armed,min(expires,monotonic()+DELAY+10))
            try:
                timer.start()
            except RuntimeError:
                with st.transaction(True) as db:
                    stop_waiting(db,p,jid)
                self.forget(jid)
                raise st.Problem("Очередь недоступна / Queue unavailable",503)
            return dict(ok=True,id=jid,delay=DELAY)

    def forget(self,jid):
        item=self.armed.pop(jid,None)
        if item:
            item[0].cancel()

    def deliver(self,jid):
        # Only pure local functions may run under this write lock. The network
        # provider has a separate worker and reconciliation path in execution.
        with self.lock:
            if jid not in self.armed:
                return
            _,who,scope,deadline=self.armed[jid]
            p,t=scope["p"],scope["t"]
            model=scope["route"]["model"]
            try:
                with st.transaction(True) as db:
                    fresh,_,_,a,prompt=scope_for(db,p,t,model,jid)
                    require(not self.closed and not execution._fault.is_set() and not execution._closing.is_set())
                    require(scope==fresh and self.active(who) and monotonic()<deadline)
                    result=routes.run(routes.Route(**scope["route"]),prompt,Event())
                    require(result["cost"]==UNITS[model])
                    db.execute("UPDATE jobs SET state='completed',finished=?,cost=0 WHERE id=?",(st.now(),jid))
                    a.update(result=result["text"],result_run=a["run"],result_version=a["version"],
                             result_source="TEST · "+model+" · #"+str(a["run"]))
                    st.event(db,p,t,"jobResult",a["result"],
                             dict(id=jid,model=model,kind="fixture",run=a["run"],version=a["version"],
                                  profile=a["profile"],role=a["role"],usedUnits=UNITS[model],cost=0),
                             author="Atlas · TEST")
                    execution.save(db,a)
            except Exception:
                # A fixture has no side effects outside the rolled-back transaction.
                try:
                    with st.transaction(True) as db:
                        stop_waiting(db,p,jid)
                except Exception:
                    execution._fault.set()
            finally:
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
