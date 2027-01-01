"""Rehearse the stock restore in a private child. No listener, workers or provider settings."""
import argparse
from contextlib import closing
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
import uuid

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import operations as ops
import storage as st

READY = st.DATA / "rollback-ready"
LIMIT = 256 * 1024**2
SECRET = secrets.token_bytes(32)
CHANGED = "База или копия изменились. Повторите пробу / Data changed. Test again"
OCCUPIED = "Папка отката занята. Сохраните её отдельно / Preserve the existing rollback folder first"
INVALID = "Выберите зарегистрированную копию / Select a managed backup"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def regular(path):
    return (path.resolve() == path and not path.is_symlink() and path.is_file()
            and stat.S_ISREG(path.lstat().st_mode) and path.stat().st_nlink == 1)


def summary(db):
    def count(sql):
        return db.execute("SELECT count(*) FROM " + sql).fetchone()[0]
    return dict(projects=count("projects"), tasks=count("tasks"), events=count("events"),
                decisions=count("events WHERE kind='decision'"), runs=count("runs"),
                snapshots=count("snapshots"), files=count("attachments"), requests=count("events WHERE kind='ownerRequest'"),
                unknown=count("jobs WHERE state IN ('running','cancelling','unknown')"))


def audit_instance(db):
    """Exercise the same records consumed by task views. Return counts only."""
    from project_transfer import capture
    from transfer_validation import validate
    from project_changes import feed
    st.validate(db)
    counts = summary(db)
    for p, in db.execute("SELECT p FROM projects"):
        st.get_project(db, "owner", p)
        records, blobs = capture(db, p, rehearsal=True)
        validate(records, blobs, rehearsal=True)
        del records, blobs
        feed(db, p)
    board = st.board(db, "owner")
    st.require(board["paused"] and len(board["projects"]) == counts["projects"])
    st.require(sum(len(p["tasks"]) for p in board["projects"]) == counts["tasks"])
    st.require(all(not p["connection"]["enabled"] for p in board["projects"]))
    return counts


def worker():
    # Invoked with a fresh data directory in a minimal environment. Input is a
    # fixed, digest-checked copy, never the working database or a web path.
    source = st.DATA.parent / "input.sqlite3"
    step = "database"
    try:
        st.require(sys.flags.isolated and st.DATA.name == "trial" and not st.DATA.exists()
                   and regular(source) and not os.getenv("ATLAS_CONNECTIONS"))
        with closing(sqlite3.connect(source.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA trusted_schema=OFF")
            schema = db.execute("PRAGMA user_version").fetchone()[0]
            st.require(schema in (1,2,3))
            st.validate(db)
            if not within_limits(db,schema):
                return dict(ok=False,reason="capacity")
            before = summary(db) if schema >= 2 else None
            # In-flight offline jobs are settled locally during restore. Network
            # jobs retain their hold and live rollback still requires idle state.
            if before:
                before["unknown"] -= db.execute(
                    "SELECT count(*) FROM jobs WHERE kind IN ('fixture','local','contract','qwen') AND state IN ('running','cancelling')"
                ).fetchone()[0]
        step = "restore"
        st.maintenance("restore", source)
        with st.exclusive():
            st.initialize()
            step = "records"
            with st.transaction() as db:
                after = audit_instance(db)
                added = compare(source,db,schema)
                counts = dict(after, events=after["events"]-added)
                st.require(added >= after["projects"] and (before is None or counts == before))
        return dict(ok=True, counts=counts, added=added, schema=schema,
                    restored=digest(st.DB), version=st.VERSION)
    except Exception:
        return dict(ok=False, reason=step)


def within_limits(db, schema):
    # Bound the restored projections before reading whole histories or file sets.
    def count(table):
        return db.execute("SELECT count(*) FROM "+table).fetchone()[0]
    if count("projects")>250 or count("tasks")>2500 or count("events")>50000:
        return False
    limits = dict(tasks=500,events=10000,runs=3000,snapshots=2000)
    if schema>=2:
        limits.update(attachments=256,jobs=3000)
    for table,limit in limits.items():
        if db.execute("SELECT p FROM "+table+" GROUP BY p HAVING count(*)>? LIMIT 1",(limit,)).fetchone():
            return False
    if schema>=2 and db.execute("""SELECT p FROM attachments GROUP BY p
                 HAVING sum(length(content))>33554432 OR max(length(content))>1048576""").fetchone():
        return False
    return not db.execute("""SELECT p FROM (
             SELECT p,length(meta)+length(body) AS n FROM events
             UNION ALL SELECT p,length(doc) FROM tasks
             UNION ALL SELECT p,length(doc) FROM snapshots)
             GROUP BY p HAVING sum(n)>8388608""").fetchone()


def compare(source,db,schema):
    # A real restore appends maintenance events, pauses controls and reconciles
    # interrupted runs. Existing history, files and card documents must survive.
    from itertools import zip_longest
    with closing(sqlite3.connect(source.as_uri()+"?mode=ro&immutable=1",uri=True)) as src:
        src.row_factory=sqlite3.Row
        src.execute("PRAGMA trusted_schema=OFF")
        last=src.execute("SELECT coalesce(max(id),0) FROM events").fetchone()[0]
        tables=["projects","grants","events","tasks","runs","snapshots"]
        if schema>=2:
            tables.append("attachments")
        if schema==3:
            tables.append("reviews")
        for table in tables:
            sql="SELECT * FROM "+table
            old=src.execute(sql+" ORDER BY rowid")
            new=db.execute(sql+" WHERE id<=? ORDER BY rowid",(last,)) if table=="events" else db.execute(sql+" ORDER BY rowid")
            for a,b in zip_longest(old,new):
                if a==b:
                    continue
                st.require(a and b and table=="tasks" and schema>=2)
                changed=src.execute("""SELECT count(*) FROM jobs WHERE p=? AND t=?
                                       AND state IN ('running','cancelling')""",(a["p"],a["t"])).fetchone()[0]
                st.require(dict(a,rev=a["rev"]+changed)==dict(b))
        if schema>=2:
            for a,b in zip_longest(src.execute("SELECT * FROM jobs ORDER BY rowid"),
                                   db.execute("SELECT * FROM jobs ORDER BY rowid")):
                st.require(a and b)
                if a["state"] in ("running","cancelling"):
                    if a["kind"] in ("fixture","local","contract","qwen"):
                        st.require(dict(a,state="settled",finished=b["finished"],cost=0)==dict(b))
                    else:
                        st.require(dict(a,state="unknown",finished=b["finished"],error="interrupted")==dict(b))
                else:
                    st.require(a==b)
        return db.execute("SELECT count(*) FROM events WHERE id>?",(last,)).fetchone()[0]


def standalone(path):
    return regular(path) and all(not os.path.lexists(str(path)+suffix) for suffix in ("-wal","-shm","-journal"))


def live_stamp(db):
    # Use only the SQLite connection. Closing another descriptor of the same
    # database during a transaction can release process-wide POSIX locks.
    h=hashlib.sha256()
    for table in ("controls","projects","tasks","grants","attachments","events","runs",
                  "snapshots","jobs","reviews","sqlite_sequence"):
        h.update(table.encode("ascii")+b"\0")
        for row in db.execute("SELECT rowid,* FROM "+table+" ORDER BY rowid"):
            for value in row:
                raw=value if isinstance(value,bytes) else str(value).encode("utf8")
                h.update(type(value).__name__.encode("ascii")+len(raw).to_bytes(8,"big"))
                h.update(raw)
    return h.hexdigest()


def source_info(name):
    match = re.fullmatch(r"atlas-([a-f0-9]{32})\.sqlite3",name)
    st.require(match,INVALID)
    ops.stock()
    with ops.ledger() as db:
        row=db.execute("SELECT * FROM operations WHERE id=? AND action='backup' AND outcome='ok'",
                       (match[1],)).fetchone()
    st.require(row is not None,INVALID,404)
    return ops.public_row(row)


def ready_info():
    if not os.path.lexists(READY):
        return None
    try:
        manifest = READY/"RECOVERY.json"
        db = READY/"atlas.sqlite3"
        if (regular(manifest) and standalone(db) and manifest.stat().st_size < 4096
                and db.stat().st_size <= LIMIT*2 and
                {p.name for p in READY.iterdir()} <= {"atlas.sqlite3","RECOVERY.json","instance.lock"}):
            row = json.loads(manifest.read_bytes())
            if (all(re.fullmatch("[a-f0-9]{64}",row[k]) for k in ("sha256","source"))
                    and row["sha256"] == digest(db)):
                return dict(ok=True,sha256=row["sha256"],source=row["source"])
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return dict(ok=False)


def inventory():
    ops.stock()
    names = [p.name for p in ops.COPIES.glob("atlas-*.sqlite3")
             if re.fullmatch(r"atlas-[a-f0-9]{32}\.sqlite3", p.name) and regular(p)]
    copies = []
    for name in names[:ops.MAX_COPIES]:
        try:
            copies.append(source_info(name))
        except st.Problem:
            continue
    return dict(copies=sorted(copies,key=lambda x:x["at"],reverse=True),ready=ready_info())


def freeze(source, workspace, expected):
    if not standalone(source):
        return dict(ok=False,reason="missing")
    size = source.stat().st_size
    if size > LIMIT:
        return dict(ok=False,reason="capacity")
    if shutil.disk_usage(workspace).free < size*3 + 64*1024**2:
        return dict(ok=False,reason="space")
    snapshot = workspace/"input.sqlite3"
    checksum = hashlib.sha256()
    with source.open("rb") as src, snapshot.open("xb") as out:
        total=0
        while block := src.read(1024**2):
            total+=len(block)
            if total>size:
                return dict(ok=False,reason="checksum")
            out.write(block)
            checksum.update(block)
    if total!=size or checksum.hexdigest()!=expected or digest(snapshot)!=expected:
        return dict(ok=False,reason="checksum")
    keep={"SYSTEMROOT","WINDIR","LANG","LC_ALL"}
    env={k:v for k,v in os.environ.items() if k.upper() in keep}
    env.update(ATLAS_DATA=str(workspace/"trial"),ATLAS_EMPTY="1",TEMP=str(workspace),
               TMP=str(workspace),TMPDIR=str(workspace))
    try:
        job=subprocess.run([sys.executable,"-I","-S","-B",str(Path(__file__).resolve()),"--worker"],
                           cwd=workspace,stdin=subprocess.DEVNULL,capture_output=True,timeout=45,env=env)
    except subprocess.TimeoutExpired:
        return dict(ok=False,reason="timeout")
    if job.returncode or len(job.stdout)>4096:
        return dict(ok=False,reason="restore")
    result=json.loads(job.stdout)
    if result.get("ok"):
        st.require(result["version"]==st.VERSION and digest(workspace/"trial"/"atlas.sqlite3")==result["restored"],CHANGED,409)
    return dict(result,sha256=expected,size=size)


def baseline(db,info):
    # Atlas uses SQLite rollback journals. Hold a shared read lock while
    # fingerprinting the file and publishing a staged directory, never writing it.
    live=summary(db)
    st.require(db.execute("PRAGMA journal_mode").fetchone()[0]=="delete" and regular(st.DB),
               "Нужен штатный режим SQLite / Default SQLite journal required",409)
    key="|".join((st.VERSION,info["name"],info["sha256"],live_stamp(db)))
    return live,hmac.digest(SECRET,key.encode("ascii"),"sha256").hex()


def run(info, confirm, seal):
    source=ops.COPIES/info["name"]
    if confirm:
        st.require(not os.path.lexists(READY),OCCUPIED,409)
        with st.transaction() as db:
            _,expected=baseline(db,info)
            st.require(seal==expected,CHANGED,409)
    with tempfile.TemporaryDirectory(dir=st.DATA,prefix=".restore-check-") as folder:
        workspace=Path(folder)
        result=freeze(source,workspace,info["sha256"])
        if not result["ok"]:
            return result
        with st.transaction() as db:
            live,expected=baseline(db,info)
            result.update(live=live,at=info["at"],name=info["name"],ready=ready_info())
            if not confirm:
                result["seal"]=expected
                return result
            st.require(seal==expected and standalone(source) and digest(source)==info["sha256"],CHANGED,409)
            st.require(not live["unknown"],"Сначала сверьте запуски / Reconcile active or uncertain jobs first",409)
            st.require(not os.path.lexists(READY),OCCUPIED,409)
            trial=workspace/"trial"
            receipt=dict(ok=True,sha256=result["restored"],source=info["sha256"])
            with (trial/"RECOVERY.json").open("x",encoding="ascii") as f:
                json.dump(dict(receipt,version=st.VERSION,at=st.now()),f)
                f.flush()
                os.fsync(f.fileno())
            trial.rename(READY)
            result["ready"]=receipt
            return result


def handle(d):
    if d["op"]=="recoveryList":
        return inventory()
    st.require(d["op"] in ("testRestore","prepareRollback"))
    confirm=d["op"]=="prepareRollback"
    st.require(not confirm or d.get("confirmed") is True, "Подтвердите подготовку / Confirm preparation",409)
    name=st.clean(d,"name",64,True)
    st.require(ops._gate.acquire(blocking=False),"Хранилище занято / Storage busy",409)
    try:
        info=source_info(name)
        key=uuid.uuid4().hex
        ops.begin(key,d["op"])
        try:
            result=run(info,confirm,d.get("seal"))
        except st.Problem:
            ops.finish(key,error="changed")
            raise
        except (OSError,sqlite3.Error,ValueError):
            result=dict(ok=False,reason="restore")
        ops.finish(key,error=result.get("reason",""))
        return result
    finally:
        ops._gate.release()


if __name__=="__main__":
    os.umask(0o077)
    if sys.argv[1:]==["--worker"]:
        print(json.dumps(worker()))
        sys.exit()
    parser=argparse.ArgumentParser(description="Test a trusted offline Atlas backup without starting a server")
    parser.add_argument("action",choices=("check",))
    parser.add_argument("file",type=Path)
    parser.add_argument("--sha256",required=True)
    args=parser.parse_args()
    if not re.fullmatch("[0-9a-fA-F]{64}",args.sha256):
        parser.error("Expected a SHA-256 digest, 64 hex digits")
    try:
        source=args.file.absolute()
        st.require(source.resolve()!=st.DB,"Select a backup")
        with tempfile.TemporaryDirectory(prefix="atlas-recovery-") as directory:
            report=freeze(source,Path(directory).resolve(),args.sha256.lower())
        print(json.dumps(report,indent=2))
        sys.exit(0 if report["ok"] else 1)
    except (OSError,ValueError,st.Problem):
        sys.exit("Cannot rehearse this file. Check storage and select a trusted independent backup.")
