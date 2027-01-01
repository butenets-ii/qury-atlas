"""Private operations ledger. Paths, credentials and error text never leave the host."""
from contextlib import closing, contextmanager
from hashlib import file_digest
import re
import shutil
import sqlite3
import threading
import time
import uuid

import storage as st

LEDGER=st.DATA/"operations.sqlite3"
COPIES=st.DATA/"backups"
MAX_COPIES=5
_gate=threading.Lock()


@contextmanager
def ledger():
    st.require(LEDGER.resolve()==LEDGER,"Unsafe ledger path",409)
    with closing(st.connect(LEDGER)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS operations(
            seq INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL,
            action TEXT NOT NULL, outcome TEXT NOT NULL, at TEXT NOT NULL,
            reason TEXT NOT NULL, sha256 TEXT NOT NULL, size INTEGER NOT NULL)""")
        yield db


def begin(key,action):
    with ledger() as db:
        db.execute("BEGIN IMMEDIATE")
        old=db.execute("SELECT * FROM operations WHERE id=?",(key,)).fetchone()
        if old:
            st.require(old["action"]==action,"Request ID conflict",409)
            return dict(old)
        db.execute("INSERT INTO operations VALUES(NULL,?,?,?,?,'','',0)",
                   (key,action,"pending",st.now()))


def finish(key,path=None,error=""):
    digest,size="",0
    if path:
        with path.open("rb") as f:
            digest=file_digest(f,"sha256").hexdigest()
        size=path.stat().st_size
    with ledger() as db:
        db.execute("""UPDATE operations SET at=?,outcome=?,reason=?,sha256=?,size=?
                      WHERE id=? AND outcome='pending'""",
                   (st.now(),"error" if error else "ok",error,digest,size,key))
        return dict(db.execute("SELECT * FROM operations WHERE id=?",(key,)).fetchone())


def started():
    with ledger() as db:
        db.execute("""UPDATE operations SET outcome='error',reason='interrupted',at=?
                      WHERE action IN ('backup','check','startup','testRestore','prepareRollback') AND outcome='pending'""",(st.now(),))
    key=uuid.uuid4().hex
    begin(key,"startup")
    finish(key)


def operator_backup(path):
    """Trusted CLI path. Do not retain the destination name."""
    key=uuid.uuid4().hex
    begin(key,"cliBackup")
    try:
        st.maintenance("backup",path)
        finish(key,path)
    except Exception:
        finish(key,error="copy")
        raise


def stock():
    st.require(COPIES.resolve()==COPIES and not COPIES.is_symlink(),
               "Небезопасный каталог копий / Check backup directory",409)
    return sum(1 for f in COPIES.glob("atlas-*.sqlite3")) if COPIES.exists() else 0


def filename(key):
    return "atlas-"+key+".sqlite3"


def public_row(record):
    if not record:
        return None
    result={k:record[k] for k in ("action","at","outcome","reason","sha256","size")}
    if record["action"]=="backup" and record["outcome"]=="ok":
        result["name"]=filename(record["id"])
        path=COPIES/result["name"]
        result["present"]=path.resolve()==path and path.is_file() and path.stat().st_size==record["size"]
    return result


def backup(d):
    st.require(d.get("confirmed") is True,"Подтвердите копирование / Confirm backup")
    key=st.clean(d,"requestId",36,True)
    st.require(re.fullmatch("[a-f0-9]{32}",key))
    st.require(_gate.acquire(blocking=False),"Резервирование выполняется / Backup in progress",409)
    try:
        old=begin(key,"backup")
        if old:
            return public_row(old)
        reason="directory"
        try:
            count=stock()
            COPIES.mkdir(exist_ok=True,mode=0o700)
            if count>=MAX_COPIES:
                return public_row(finish(key,error="limit"))
            if shutil.disk_usage(st.DATA).free<2*st.DB.stat().st_size+64*1024**2:
                return public_row(finish(key,error="space"))
            reason="copy"
            target=COPIES/filename(key)
            st.require(not target.is_symlink() and target.resolve()==target)
            st.maintenance("backup",target)
            return public_row(finish(key,target))
        except (OSError,sqlite3.Error,st.Problem):
            return public_row(finish(key,error=reason))
    finally:
        _gate.release()


def check():
    key=uuid.uuid4().hex
    begin(key,"check")
    try:
        with st.transaction() as db:
            ok=(db.execute("PRAGMA quick_check").fetchone()[0]=="ok"
                and not db.execute("PRAGMA foreign_key_check").fetchone())
        return public_row(finish(key,error="" if ok else "database"))
    except (sqlite3.Error,OSError):
        return public_row(finish(key,error="database"))


def status(server,fault):
    with ledger() as db:
        def last(condition):
            return public_row(db.execute("SELECT * FROM operations WHERE "+condition+
                                         " ORDER BY at DESC,seq DESC LIMIT 1").fetchone())
        history=[public_row(r) for r in db.execute("SELECT * FROM operations ORDER BY seq DESC LIMIT 6")]
        return dict(runtime=server.runtime,version=st.VERSION,started=server.started,
                    uptime=int(time.monotonic()-server.since),fault=fault,
                    backup=last("action IN ('backup','cliBackup') AND outcome='ok'"),
                    check=last("action='check'"),success=last("outcome='ok' AND action!='startup'"),
                    error=last("outcome='error'"),history=history,
                    count=stock(),limit=MAX_COPIES,dbBytes=st.DB.stat().st_size,
                    freeMiB=shutil.disk_usage(st.DATA).free//1024**2)


def handle(server,actor,d,fault):
    st.require(actor=="owner","Только владелец / Owner only",403)
    if d["op"] in ("recoveryList","testRestore","prepareRollback"):
        import recovery
        return recovery.handle(d)
    if d["op"]=="createBackup":
        return backup(d)
    if d["op"]=="checkDatabase":
        return check()
    return status(server,fault)
