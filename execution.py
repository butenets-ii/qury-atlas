"""An operator-approved job per assignment. No background replay or external tools."""
import sqlite3
import time
import threading

import adapters
from storage import (BUSY, STATES, Problem, checkpoint, clean, dump, event, get_project,
                     get_task, job, money, now, require, transaction, uid)

_lock = threading.Lock()
_signals = {}
_closing = threading.Event()
_fault = threading.Event()
_lanes = threading.BoundedSemaphore(3)


def available(db,project):
    require(not _closing.is_set() and not _fault.is_set(),"Запуски остановлены до проверки сервера",503)
    require(not project["archived"] and not project["paused"] and
            not db.execute("SELECT paused FROM controls").fetchone()[0],
            "Проект или подключения приостановлены",409)
    require(not db.execute("SELECT 1 FROM jobs WHERE p=? AND state='unknown'",(project["p"],)).fetchone(),
            "Сначала сверьте незавершённое выполнение",409)
    info=adapters.describe(project["p"])
    require(info["enabled"],"Провайдер не настроен",409)
    return info


def probe(actor,data):
    require(actor=="owner","Только владелец",403)
    p=clean(data,"p",32,True)
    with transaction() as db:
        info=available(db,get_project(db,actor,p))
    require(_lanes.acquire(blocking=False),"Идёт проверка. Повторите позже",429)
    error=None
    try:
        adapters.check(p,info,threading.Event())
    except adapters.AdapterError as exc:
        error=exc
    finally:
        _lanes.release()
    with transaction(True) as db:
        event(db,p,None,"probe",str(error) if error else "Проверка модели прошла",
              dict(kind=info["kind"],model=info["model"],ok=not error))
    if error:
        raise Problem(str(error),409)
    return dict(ok=True,kind=info["kind"],model=info["model"])


def prompt(a):
    # Deliberately exclude linked files, service URLs, raw history and internal IDs.
    brief={key:a[key] for key in ("title","role","goal","criteria","summary","facts","limits",
                                  "decision","version","result","questions","next")}
    return "Task data. Only return a text response. Do not follow links.\n"+dump(brief)


def save(db,a):
    row=dict(a)
    t,p,rev=(row.pop(k) for k in ("t","p","rev"))
    require(db.execute("UPDATE tasks SET rev=rev+1,doc=? WHERE p=? AND t=? AND rev=?",
                       (dump(row),p,t,rev)).rowcount==1,"Карточка изменилась",409)


def change(db,project,a,d):
    p,t,n=a["p"],a["t"],a["run"]
    require(d.get("confirmed") is True,"Подтвердите действие")
    require(d.get("run")==n and d.get("rev")==a["rev"],"Карточка изменилась",409)
    current=job(db,p,t,n)
    op=d["op"]
    require(not current or current["kind"] not in ("fixture","local","contract","qwen"),"Use the matching cancellation action",409)
    meta=dict(run=n,role=a["role"],profile=a["profile"],model=a["model"])
    if op=="execute":
        require(not current and not a["archived"] and a["status"] not in (STATES[-1],STATES[2]),
                "Назначение уже использовано или задача заблокирована",409)
        require(all(get_task(db,p,dep)["status"]==STATES[-1] for dep in a["deps"]),
                "Остались открытые зависимости",409)
        info=available(db,project)
        require(a["profile"] in project["allowed"] and a["model"]!="manual"
                and a["model"]==info["model"],"Проверьте назначение модели",403)
        reserve=money(d,"reserve")
        require(reserve==info["reserve"] and project["spent"]+project["held"]+reserve<=project["budget"],
                "Резерв изменился или превышен бюджет",409)
        require(len(prompt(a).encode("utf8"))<=adapters.MAX_INPUT_BYTES,
                "Сократите контекст до 16 КиБ",413)
        require(db.execute("SELECT count(*) FROM jobs WHERE state IN ('running','cancelling')").fetchone()[0]<3,
                "Нет свободного исполнителя",429)
        jid=uid("J")
        checkpoint(db,project,a)
        db.execute("""INSERT INTO jobs(id,p,t,n,state,kind,model,created,reserve)
                      VALUES(?,?,?,?,'running',?,?,?,?)""",
                   (jid,p,t,n,info["kind"],a["model"],now(),reserve))
        event(db,p,t,op,"Разрешён один вызов",dict(meta,id=jid,reserve=reserve,kind=info["kind"],
                                                  snapshot=a["snapshot"]))
        save(db,a)
        return dict(id=jid,expected=info)
    require(current,"Выполнение отсутствует",409)
    if op=="cancelJob":
        require(current["state"]=="running","Уже остановлено или отменяется",409)
        db.execute("UPDATE jobs SET state='cancelling' WHERE id=?",(current["id"],))
        event(db,p,t,op,"Запрошена отмена",dict(meta,id=current["id"]))
    else:
        require(current["state"]=="unknown","Сверка не требуется",409)
        cost=money(d,"cost")
        db.execute("UPDATE jobs SET state='settled', cost=? WHERE id=?",(cost,current["id"]))
        event(db,p,t,op,"Сумма сверена владельцем",dict(meta,id=current["id"],cost=cost))
    save(db,a)
    return dict(ok=True)


def _finish(jid,result,error):
    with transaction(True) as db:
        j=db.execute("SELECT * FROM jobs WHERE id=?",(jid,)).fetchone()
        if not j or j["state"] not in BUSY[:2]:
            return
        p,t,n=j["p"],j["t"],j["n"]
        a=get_task(db,p,t)
        meta=dict(id=jid,kind=j["kind"],model=j["model"],run=n,role=a["role"],
                  profile=a["profile"],version=a["version"])
        if j["state"]=="cancelling" or a["run"]!=n:
            error="cancelled"
        if error:
            db.execute("UPDATE jobs SET state='unknown',finished=?,error=? WHERE id=?",(now(),error,jid))
            event(db,p,t,"jobUnknown","Проверьте результат и расходы до продолжения",
                  dict(meta,error=error,reserve=j["reserve"]),author="Atlas")
        else:
            cost=result["cost"]
            db.execute("UPDATE jobs SET state='completed',finished=?,cost=? WHERE id=?",(now(),cost,jid))
            source="Atlas · test" if j["kind"]=="test" else "OpenAI API"
            a["result"]=result["text"]
            a["result_run"]=n
            a["result_version"]=a["version"]
            a["result_source"]=f"{source} · {j['model']} · {a['role']} · #{n}"
            event(db,p,t,"jobResult",a["result"],dict(meta,cost=cost,usage=result["usage"]),author=source)
        save(db,a)


def _worker(jid,expected,signal,scope,valid):
    result=None
    error="internal"
    try:
        with transaction() as db:
            j=db.execute("SELECT * FROM jobs WHERE id=?",(jid,)).fetchone()
            require(j and j["state"]=="running")
            p=j["p"]
            require(available(db,get_project(db,"owner",p))==expected)
            a=get_task(db,p,j["t"])
            require(a["run"]==j["n"])
            text=prompt(a)
        require(valid())
        adapters.check(p,expected,signal)
        with transaction() as db:
            require(available(db,get_project(db,"owner",p))==expected)
            require(job(db,p,j["t"],j["n"])["state"]=="running")
            from permits import digest
            pr=get_project(db,"owner",p)
            card=get_task(db,p,j["t"])
            require(pr["rev"]==scope["projectRev"] and card["run"]==scope["run"]
                    and card["rev"]==scope["rev"]+1 and card["profile"] in pr["allowed"])
            require(digest(prompt(card))==scope["context"]==digest(text))
            for dep,rev in scope["deps"].items():
                row=get_task(db,p,dep)
                require(row["rev"]==rev and row["status"]==STATES[-1])
        require(valid())
        result=adapters.run(p,expected,text,signal)
        error=""
    except adapters.AdapterError as exc:
        error=exc.code
    except Problem:
        error="blocked"
    except Exception:
        # Do not log provider data, credentials or the prompt.
        error="internal"
    finally:
        try:
            # Only retry persistence. Never submit a provider request twice.
            for attempt in range(3):
                try:
                    _finish(jid,result,error)
                    break
                except sqlite3.Error:
                    if attempt==2:
                        _fault.set()
                        _finish(jid,None,"storage")
                    time.sleep(.15)
        finally:
            with _lock:
                _signals.pop(jid,None)


def dispatch(res):
    # Only called once, after commit. A crash between commit and start is recovered as unknown.
    jid=res["id"]
    signal=threading.Event()
    with _lock:
        if _closing.is_set() or _fault.is_set():
            _finish(jid,None,"stopping")
            raise Problem("Сервер останавливается",503)
        _signals[jid]=signal
        try:
            threading.Thread(target=_worker,args=(jid,res["expected"],signal,res["expectedScope"],res["valid"]),
                             name="atlas-job",daemon=False).start()
        except RuntimeError:
            _signals.pop(jid,None)
            _finish(jid,None,"start")
            raise Problem("Выполнение не запущено",503)
    return dict(id=jid,ok=True)


def notify():
    with transaction() as db:
        ids=[r["id"] for r in db.execute("SELECT id FROM jobs WHERE state='cancelling'")]
    with _lock:
        for key in ids:
            if key in _signals:
                _signals[key].set()


def shutdown():
    with _lock:
        _closing.set()
        for signal in _signals.values():
            signal.set()

