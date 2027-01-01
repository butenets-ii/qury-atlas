"""Portable project archives. Fixed members, no SQL payloads, no filesystem extraction."""
import base64
import hashlib
import hmac
import io
import json
import re
import secrets
import sqlite3
import struct
import uuid
import zipfile

import operations
import storage as st
from transfer_validation import FORMAT, INVALID, MIB, MAX_FILES, MAX_JSON, MAX_ZIP, check, validate

CHANGED = "Состав изменился. Повторите проверку / Changed. Preview again"
_KEY = secrets.token_bytes(32)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf8")


def decode(raw):
    def strict(items):
        obj = dict(items)
        check(len(items)==len(obj))
        return obj
    return json.loads(raw.decode("utf8"), object_pairs_hook=strict)


def capture(db, p, *, rehearsal=False):
    def rows(sql):
        return [dict(r) for r in db.execute(sql, (p,))]
    for table, limit in (("tasks",500),("events",13000 if rehearsal else 10000),("attachments",MAX_FILES),
                         ("snapshots",2000),("runs",3000),("jobs",3000)):
        check(db.execute("SELECT count(*) FROM "+table+" WHERE p=?",(p,)).fetchone()[0] <= limit)
    size = db.execute("SELECT coalesce(sum(length(meta)+length(body)),0) FROM events WHERE p=?",(p,)).fetchone()[0]
    size+=sum(db.execute("SELECT coalesce(sum(length(doc)),0) FROM "+table+" WHERE p=?",(p,)).fetchone()[0] for table in ("tasks","snapshots"))
    check(size<=2*MAX_JSON+(MIB if rehearsal else 0))
    project = rows("SELECT p,rev,doc FROM projects WHERE p=?")[0]
    project["doc"]=dict(st.project_fields(json.loads(project["doc"])),office="")
    data = dict(format=FORMAT, project=project, tasks=rows("SELECT p,t,rev,doc FROM tasks WHERE p=? ORDER BY t"),
                snapshots=rows("SELECT * FROM snapshots WHERE p=? ORDER BY t,n"),
                runs=rows("SELECT * FROM runs WHERE p=? ORDER BY t,n"), events=st.history(db,p),
                attachments=rows("SELECT id,p,t,name,sha256 FROM attachments WHERE p=? ORDER BY id"),
                jobs=rows("SELECT * FROM jobs WHERE p=? ORDER BY id"))
    for row in data["tasks"]+data["snapshots"]:
        row["doc"]=json.loads(row["doc"])
    for row in data["tasks"]:
        row["doc"]=dict({"model":"manual","archived":False,"due":"","priority":"normal"},**row["doc"])
    for row in data["jobs"]:
        st.require(row["state"] not in st.BUSY or rehearsal and row["state"]=="unknown","Сначала сверьте запуски / Reconcile runs first",409)
        row["error"]=""
    for e in data["events"]:
        if e["kind"]=="project":
            e["meta"]["office"]=""
            e["meta"].pop("trial",None)
            e["meta"].pop("localLimit",None)
    blobs={r["id"]:r["content"] for r in db.execute("SELECT id,content FROM attachments WHERE p=?",(p,))}
    return data,blobs


def package(data, blobs):
    members={"project.json":encode(data)}
    st.require(len(members["project.json"])<=MAX_JSON,"Данные проекта превышают 4 МиБ / Project JSON exceeds 4 MiB",413)
    for fid in sorted(blobs):
        members["files/"+fid+".bin"]=blobs[fid]
    manifest=dict(format=FORMAT,p=data["project"]["p"],
                  files={k:dict(size=len(v),sha256=sha(v)) for k,v in members.items()})
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",allowZip64=False) as z:
        for name,raw in [("manifest.json",encode(manifest)),*members.items()]:
            item=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            item.create_system=0
            item.external_attr=0o600<<16
            z.writestr(item,raw,compress_type=zipfile.ZIP_STORED)
    check(out.tell()<=MAX_ZIP)
    return out.getvalue()


def unpack(raw):
    # Check the ordinary, single-disk EOCD before asking ZipFile to allocate its index.
    check(22<len(raw)<=MAX_ZIP)
    magic,disk,index,a,n,size,offset,comment=struct.unpack("<4s4H2IH",raw[-22:])
    check(magic==b"PK\x05\x06" and not (disk or index or comment) and a==n and 2<=n<=MAX_FILES+2)
    check(size<=n*96 and size+offset==len(raw)-22 and raw[-42:-38]!=b"PK\x06\x07")
    members={}
    with zipfile.ZipFile(io.BytesIO(raw),allowZip64=False) as z:
        check(len(z.infolist())==n)
        for entry in z.infolist():
            name=entry.filename
            check(entry.orig_filename==name and name not in members and not entry.flag_bits
                  and not entry.extra and not entry.comment and not entry.create_system
                  and entry.external_attr==0o600<<16 and entry.compress_type==zipfile.ZIP_STORED)
            limit={"manifest.json":65536,"project.json":MAX_JSON}.get(name)
            check(limit or re.fullmatch(r"files/F-[A-F0-9]{10}\.bin", name))
            check(0<entry.file_size==entry.compress_size<=(limit or MIB))
            members[name]=z.read(entry)
    manifest=decode(members.pop("manifest.json"))
    check(manifest["format"]==FORMAT and set(manifest["files"])==set(members))
    for name,value in members.items():
        check(manifest["files"][name]==dict(size=len(value),sha256=sha(value)))
    data=decode(members.pop("project.json"))
    blobs={name[6:-4]:content for name,content in members.items()}
    check(manifest["p"]==data["project"]["p"])
    validate(data,blobs)
    # A unique encoding rejects hidden/trailing members, path aliases and alternate headers.
    check(package(data,blobs)==raw)
    return data,blobs


def target(db,data,checksum):
    p=data["project"]["p"]
    existing=db.execute("SELECT 1 FROM projects WHERE p=?",(p,)).fetchone()
    if existing:
        st.get_project(db,"owner",p)
        try:
            other,files=capture(db,p)
            validate(other,files)
            last=other["events"][-1]
            if last["kind"]=="transfer" and last["meta"].get("archive")==checksum:
                prior=dict(other,events=other["events"][:-1])
                if sha(encode(prior))==last["meta"].get("destination"):
                    return "same","already"
            if sha(package(other,files))==checksum:
                return "same","identical"
        except st.Problem:
            pass
        return "conflict","project"
    for table,key in (("tasks","t"),("attachments","id"),("jobs","id")):
        if any(db.execute("SELECT 1 FROM "+table+" WHERE "+key+"=?",(r[key],)).fetchone()
               for r in data[table]):
            return "conflict",table
    scopes={e["meta"]["scope"] for e in data["events"] if e["kind"]=="officeBinding"}
    if scopes and any(json.loads(m)["scope"] in scopes for m, in db.execute(
            "SELECT meta FROM events WHERE kind='officeBinding'")):
        return "conflict","office"
    if st.os.environ.get("ATLAS_CONNECTIONS"):
        return "conflict","connection"
    return "new","available"


def overview(data, raw, state, reason):
    project=data["project"]
    checksum=sha(raw)
    seal=hmac.digest(_KEY,encode([checksum,state,reason]),"sha256").hex()
    kinds=[e["kind"] for e in data["events"]]
    return dict(format=FORMAT,p=project["p"],name=project["doc"]["name"],rev=project["rev"],
                tasks=len(data["tasks"]),events=len(kinds),decisions=kinds.count("decision"),
                snapshots=len(data["snapshots"]),sources=kinds.count("officeImport"),
                files=len(data["attachments"]),names=[f["name"] for f in data["attachments"]],
                links=sum(len(r["doc"]["links"].splitlines()) for r in data["tasks"]),
                dated=sum(bool(r["doc"].get("due")) for r in data["tasks"]),
                size=len(raw),state=state,reason=reason,seal=seal,sha256=checksum)


def remap(events, high):
    mapping={e["id"]:high+n
             for n,e in enumerate(events,1)}
    check(max(mapping.values())<2**53-1)
    def link(obj, key):
        if obj.get(key):
            obj[key]=mapping[obj[key]]
    for e in events:
        e["id"]=mapping[e["id"]]
        m,k=e["meta"],e["kind"]
        if k=="decision":
            link(m,"supersedes")
        elif k=="packet":
            for d in m["decisions"]:
                for key in ("id","supersedes","cancelledBy"):
                    link(d,key)
        elif k in ("ownerRequest","replyMerge"):
            if k=="ownerRequest":
                link(m,"id")
                link(m,"previous")
            for key in ("event","cursor"):
                link(m["context"],key)
            # A foreign review is historical. It cannot authorize a local action or undo.
            m["context"]["projectRev"]=0
        elif k=="replyUndo":
            link(m,"target")
    return {str(k):v for k,v in mapping.items() if k!=v}


def insert(db,data,blobs,checksum):
    project=data["project"]
    p=project["p"]
    doc=dict(project["doc"],paused=True,budget=0,office="")
    db.execute("INSERT INTO projects VALUES(?,?,?)",(p,project["rev"]+1,st.dump(doc)))
    db.execute("INSERT INTO grants VALUES('owner',?)",(p,))
    for row in data["tasks"]:
        fields=dict(row["doc"],model="manual")
        db.execute("INSERT INTO tasks VALUES(?,?,?,?)",(p,row["t"],row["rev"],st.dump(fields)))
    for row in data["snapshots"]:
        db.execute("INSERT INTO snapshots VALUES(:p,:t,:n,:at,:doc)",dict(row,doc=st.dump(row["doc"])))
    for row in data["runs"]:
        db.execute("INSERT INTO runs VALUES(:p,:t,:n,:profile,:role,:started,:ended,:snapshot)",row)
    for row in data["attachments"]:
        db.execute("INSERT INTO attachments VALUES(:p,:t,:id,:name,:sha256,:content)",
                   dict(row,content=blobs[row["id"]]))
    for row in data["jobs"]:
        db.execute("INSERT INTO jobs VALUES(:id,:p,:t,:n,:state,:kind,:model,:created,:finished,:reserve,:cost,:error)",row)
    mapping=remap(data["events"],db.execute("SELECT coalesce(max(id),0) FROM events").fetchone()[0])
    for e in data["events"]:
        db.execute("INSERT INTO events VALUES(:id,:p,:t,:at,:kind,:author,:body,:meta)",
                   dict(e,meta=st.dump(e["meta"])))
    local,_=capture(db,p)
    destination=sha(encode(local))
    st.event(db,p,None,"transfer","Проект перенесён · подключения на паузе",
             dict(archive=checksum,destination=destination,eventMap=mapping),author="Atlas")
    # Verify the local projection, including ID rewrites and receipt, before committing.
    final,stored=capture(db,p)
    validate(final,stored)
    check(len(encode(final))<=MAX_JSON)
    from owner_requests import Register
    from reply_merge import review_index
    from project_changes import feed
    reg=Register(db,st.get_project(db,"owner",p))
    for task in final["tasks"]:
        reg.cards(st.get_task(db,p,task["t"]))
    review_index(db,p)
    feed(db,p)
    check(not db.execute("PRAGMA foreign_key_check").fetchone())
    return len(mapping)


def handle(db,actor,d):
    st.require(actor=="owner","Только владелец / Owner only",403)
    op=d["op"]
    try:
        if op in ("transferPreview","transferZip"):
            p=st.clean(d,"p",32,True)
            st.get_project(db,actor,p)
            data,blobs=capture(db,p)
            validate(data,blobs)
            raw=package(data,blobs)
            view=overview(data,raw,"export","private")
            if op=="transferPreview":
                return view
            st.require(d.get("confirmed") is True and d.get("seal")==view["seal"],CHANGED,409)
            return raw
        check(op in ("inspectTransfer","applyTransfer"))
        if "binary" in d:
            raw=d["binary"]
            check(type(raw) is bytes)
        else:
            raw=base64.b64decode(d["content"],validate=True)
        data,blobs=unpack(raw)
        checksum=sha(raw)
        state,reason=target(db,data,checksum)
        view=overview(data,raw,state,reason)
        if op=="inspectTransfer" or state=="same":
            return view
        st.require(state=="new" and d.get("confirmed") is True and d.get("seal")==view["seal"],CHANGED,409)
        # The outer BEGIN IMMEDIATE excludes all competing writers during backup and import.
        path=db.execute("PRAGMA database_list").fetchone()["file"]
        check(db.in_transaction and st.DB.samefile(path))
        backup=operations.backup(dict(confirmed=True,requestId=uuid.uuid4().hex))
        st.require(backup.get("outcome")=="ok" and backup.get("present"),
                   "Не удалось создать резерв. Проверьте место и лимит копий / Backup unavailable. Check space and backup limit",409)
        count=insert(db,data,blobs,checksum)
        return dict(view,state="imported",backup=backup,remapped=count)
    except (ValueError, KeyError, AttributeError, TypeError, IndexError, OverflowError,
            struct.error, RecursionError, zipfile.BadZipFile, sqlite3.IntegrityError, EOFError):
        raise st.Problem(INVALID) from None
