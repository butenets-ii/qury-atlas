"""Validate portable records before opening a write path. Never extract archive paths."""
from datetime import datetime
import hashlib
import json
import re

import storage as st

FORMAT = "qury-atlas/project-1"
MIB = 1024 * 1024
MAX_JSON = 4 * MIB
MAX_FILES = 256
MAX_ZIP = 37 * MIB
INVALID = "Неверная структура проекта или ссылка / Invalid project or reference"
SENSITIVE = re.compile(
    r"(?i)(?:#login=|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:bearer|basic)\s+[a-z0-9._~+/=-]{12,}"
    r"|(?:gh[pousr]_|github_pat_|tskey-|sk-)[a-z0-9_-]{15,}"
    r"|(?:password|passphrase|api[_-]?key|access[_-]?token|refresh[_-]?token|secret|token|signature)"
    r"[\s\"']{0,4}[:=][\s\"']{0,4}[^\s,\"']{4,}|https?://[^\s/]+@"
    r"|[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,128}\.[a-z]{2,20}\b)")
SECRET_KEYS = {"authorization", "password", "cookie", "secrets", "token", "session", "apikey",
               "authtoken", "accesstoken", "refreshtoken", "providerconfig", "credentials"}
TASK_EVENTS = set("create edit archive note decision import attachment snapshot handoff confirm reopen "
                  "calendar execute cancelJob settle jobResult jobUnknown officeStatus packet "
                  "ownerRequest replyMerge replyUndo".split())
PROJECT_EVENTS = set("project pause restore upgrade officeBinding officeConfig officeQueue officeImport officeRejected probe transfer".split())


def check(value):
    st.require(value, INVALID)


def safe_text(text):
    check(type(text) is str and "\0" not in text)
    st.require(not SENSITIVE.search(text), "Проверьте секреты или контакты / Check for secrets or contact details")


def walk(v, depth=0):
    check(depth <= 20)
    if isinstance(v, dict):
        for k, item in v.items():
            check(k not in ("__proto__", "prototype", "constructor")
                  and re.sub("[^a-z]", "", k.lower()) not in SECRET_KEYS)
            safe_text(k)
            walk(item, depth+1)
    elif isinstance(v, list):
        for item in v:
            walk(item, depth+1)
    elif isinstance(v, str):
        safe_text(v)
    elif type(v) is int:
        check(abs(v) <= 2**53-1)
    else:
        check(v is None or type(v) is bool or type(v) is float and abs(v) < float('inf'))


def integer(n, low=1):
    return type(n) is int and low <= n <= 2**53-1


def when(s):
    check(type(s) is str and len(s) <= 40 and datetime.fromisoformat(s).utcoffset() is not None)


def keys(row, names):
    check(type(row) is dict and set(row) == set(names.split()))


def identifier(value, prefix):
    check(isinstance(value, str) and re.fullmatch(prefix + r"-[A-Z0-9-]{1,30}", value))


def attachment(row, raw, rehearsal=False):
    name = row["name"]
    check(re.fullmatch(r"F-[A-F0-9]{10}", row["id"]))
    check(re.fullmatch(r"[\w][\w ()-]{0,90}\.(?:txt|md|csv|json|log|png|jpe?g|pdf)", name, re.I)
          and not re.fullmatch(r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", name.split(".")[0], re.I))
    check(0 < len(raw) <= MIB and row["sha256"] == hashlib.sha256(raw).hexdigest())
    header = {"pdf": b"%PDF-", "png": b"\x89PNG\r\n\x1a\n", "jpg": b"\xff\xd8\xff", "jpeg": b"\xff\xd8\xff"}
    sig = header.get(name.rsplit(".", 1)[-1].lower())
    if sig:
        check(raw.startswith(sig))
    else:
        text = raw.decode("utf8")
        if not rehearsal:
            safe_text(text)


def validate(data, blobs, *, rehearsal=False):
    keys(data, "format project tasks events snapshots runs attachments jobs")
    check(data["format"] == FORMAT)
    # Private backups stay local. Never block a restore solely on contact details.
    if not rehearsal:
        walk(data)
    project = data["project"]
    keys(project, "p rev doc")
    p = project["p"]
    identifier(p, "P")
    check(integer(project["rev"]) and project["doc"] == st.project_fields(project["doc"])
          and not project["doc"]["office"])
    for table, limit in {"tasks":500, "events":13000 if rehearsal else 10000, "snapshots":2000, "runs":3000,
                         "attachments":MAX_FILES, "jobs":3000}.items():
        check(type(data[table]) is list and len(data[table]) <= limit)
        for row in data[table]:
            check(row["p"] == p)
    cards, graph = {}, {}
    for row in data["tasks"]:
        keys(row, "p t rev doc")
        t, d = row["t"], row["doc"]
        identifier(t, "T")
        check(t not in cards and integer(row["rev"]) and d["profile"] in st.PROFILES
              and d["status"] in st.STATES and integer(d["run"]) and integer(d["snapshot"], 0))
        fields = st.task_fields(dict(d, status=st.STATES[0]))
        check(all(d[k] == v for k,v in fields.items() if k != "status"))
        check({"result","decision","archived","profile","model","due","priority"} <= set(d))
        extra = set(d)-set(fields)-set("profile run result decision snapshot archived model".split())
        check(extra <= {"result_run","result_source","result_version"} and type(d["archived"]) is bool)
        check(all(type(d.get(k,"")) is str for k in ("result","decision","model","result_source","result_version")))
        check("result_run" not in d or integer(d["result_run"]) and d["result_run"] <= d["run"])
        cards[t] = d
        graph[t] = set(d["deps"]) | ({d["parent"]} if d["parent"] else set())
    while graph:
        ready = {key for key, deps in graph.items() if not deps}
        check(ready)
        graph = {key:deps-ready for key,deps in graph.items() if key not in ready}
    snapshots, runs, attachments, jobs = {}, {}, {}, {}
    for row in data["snapshots"]:
        keys(row, "p t n at doc")
        t,n,c = row["t"],row["n"],row["doc"]
        when(row["at"])
        check(t in cards and integer(n) and n <= cards[t]["snapshot"] and (t,n) not in snapshots)
        check(c["p"] == p and c["t"] == t and integer(c["rev"]) and (c["format"] == "qury-atlas/2" or rehearsal and c["format"] == "qury-atlas/1")
              and c["profile"] in st.PROFILES and integer(c["run"]) and c["run"] <= cards[t]["run"])
        check(all(isinstance(c.get(k,""), str) for k in ("title","links","facts","decision","summary",
                  "goal","version","role","next","criteria","questions","result","limits")))
        check(all(k in cards for k in [c["parent"], *c["deps"]] if k))
        st.task_fields(dict(c,status=st.STATES[0]))
        snapshots[t,n] = c
    for row in data["runs"]:
        keys(row, "p t n profile role started ended snapshot")
        t,n = row["t"],row["n"]
        check(t in cards and integer(n) and n <= cards[t]["run"] and (t,n) not in runs)
        check(row["profile"] in st.PROFILES and st.clean(row,"role",65,True))
        when(row["started"])
        if row["ended"] is not None:
            when(row["ended"])
        check((row["ended"] is None) == (n == cards[t]["run"] and cards[t]["status"] != st.STATES[-1]))
        check(row["snapshot"] is None or (t,row["snapshot"]) in snapshots)
        runs[t,n] = row
    check(len(runs) == sum(d["run"] for d in cards.values()))
    check(len(snapshots) == sum(d["snapshot"] for d in cards.values()))
    for t, d in cards.items():
        check(all(runs[t,d["run"]][k] == d[k] for k in ("profile","role")))
    fixtures={}
    checks={}
    qwen_jobs={}
    local_jobs={}
    entries={}
    assignments=set()
    for row in data["jobs"]:
        keys(row, "id p t n state kind model created finished reserve cost error")
        identifier(row["id"], "J")
        check((row["t"],row["n"]) in runs and row["id"] not in jobs and (row["state"] in ("completed","settled") or rehearsal and row["state"]=="unknown"))
        check(st.money(row,"reserve") >= 0 and st.money(row,"cost") >= 0 and not row["error"])
        when(row["created"])
        when(row["finished"])
        assignment=(row["t"],row["n"])
        check(assignment not in assignments)
        assignments.add(assignment)
        if row["kind"]=="qwen":
            import generation as gen
            check(row["model"]==gen.QWEN and row["reserve"]==row["cost"]==0
                  and row["state"] in ("completed","settled"))
            qwen_jobs[row["id"]]=row
        if row["kind"]=="contract":
            check(row["model"]=="contract-check-v1" and row["reserve"]==row["cost"]==0
                  and row["state"] in ("completed","settled"))
            checks[row["id"]]=row
        if row["kind"]=="local":
            check(row["model"]=="atlas-action-v1" and row["reserve"]==row["cost"]==0
                  and row["state"] in ("completed","settled"))
            local_jobs[row["id"]]=row
        if row["kind"]=="fixture":
            from permits import UNITS
            check(row["model"] in UNITS and row["reserve"]==row["cost"]==0 and
                  row["state"] in ("completed","settled"))
            fixtures[row["id"]]=row
        jobs[row["id"]] = row["t"]
    seen = set()
    for row in data["attachments"]:
        keys(row, "id p t name sha256")
        fid = row["id"]
        check(row["t"] in cards and fid not in attachments and (row["t"], row["sha256"]) not in seen)
        attachment(row,blobs[fid],rehearsal)
        attachments[fid] = row
        seen.add((row["t"],row["sha256"]))
    check(set(blobs) == set(attachments) and sum(map(len,blobs.values())) <= 32*MIB)
    journal(data["events"],p,cards,snapshots,runs,attachments,jobs)
    # Imported jobs retain history, never local permission. The model ID fixes
    # the unit cost. Require a single queue record and matching final entry.
    pending=set()
    done=set()
    for e in data["events"]:
        if e["kind"] not in ("execute","cancelJob","settle","jobResult","jobUnknown"):
            continue
        m=e["meta"]
        jid=m["id"]
        if jid in qwen_jobs:
            import generation as gen
            row=qwen_jobs[jid]
            check(e["t"]==row["t"] and m["run"]==row["n"] and m["model"]==gen.QWEN
                  and m["kind"]=="qwen" and m["synthetic"] is False and m["schema"]==gen.SCHEMA
                  and jid not in done)
            if e["kind"]=="execute":
                check(jid not in entries and m["reserve"]==0 and re.fullmatch("[0-9a-f]{64}",m["scope"]))
                original=snapshots[e["t"],m["snapshot"]]
                prompt=gen.q_prompt(original,m["selection"])
                check(original["run"]==row["n"] and original["model"]=="manual"
                      and original["profile"]==m["profile"] and original["role"]==m["role"]
                      and gen.digest(prompt)==m["inputSha256"] and m["fingerprint"]==gen.Q_FINGERPRINT
                      and m["requestId"]==gen.q_receipt_id(jid,m["inputSha256"]))
                entries[jid]=m
            elif row["state"]=="completed":
                check(jid in entries and e["kind"]=="jobResult" and m["cost"]==0
                      and e["author"]==gen.Q_AUTHOR and e["body"].strip() and len(e["body"].encode())<=4096
                      and gen.digest(e["body"])==m["outputSha256"] and m["finish"] in ("stop","unknown")
                      and gen.q_metrics(m["usage"]) and all(entries[jid][k]==m[k] for k in
                        ("requestId","inputSha256","selection","fingerprint","snapshot","role","profile")))
                done.add(jid)
            else:
                check(jid in entries and e["kind"]=="settle" and m["cost"]==0
                      and m["reason"] in ("cancelled","interrupted","timeout","invalid","unavailable"))
                done.add(jid)
            continue
        if jid in checks:
            import generation
            row=checks[jid]
            check(e["t"]==row["t"] and m["run"]==row["n"] and m["model"]==row["model"]
                  and m["kind"]=="contract" and m["synthetic"] is True and jid not in done
                  and m["schema"]==generation.SCHEMA)
            if e["kind"]=="execute":
                check(jid not in entries and m["reserve"]==0 and re.fullmatch("[0-9a-f]{64}",m["scope"]))
                original=snapshots[e["t"],m["snapshot"]]
                text=generation.brief(original,m["selection"])
                check(original["run"]==row["n"] and generation.digest(text)==m["inputSha256"]
                      and m["fingerprint"]==generation.digest(generation.encode(generation.CHECK)))
                entries[jid]=(m,text)
            elif row["state"]=="completed":
                check(jid in entries and e["kind"]=="jobResult" and e["body"]==generation.RECEIPT
                      and e["author"]=="Atlas · TEST" and m["cost"]==0)
                request,text=entries[jid]
                check(all(request[k]==m[k] for k in ("inputSha256","selection","fingerprint","snapshot"))
                      and m["usage"]==dict(inputBytes=len(text.encode()),outputTokens=0))
                done.add(jid)
            else:
                check(jid in entries and e["kind"]=="settle" and m["cost"]==0)
                done.add(jid)
            continue
        if jid in local_jobs:
            row=local_jobs[jid]
            check(m["model"]==row["model"] and m["kind"]=="local" and m["run"]==row["n"]
                  and e["t"]==row["t"] and jid not in done)
            if e["kind"]=="execute":
                check(jid not in entries and m["reserve"]==0 and
                      all(re.fullmatch("[0-9a-f]{64}",m[k]) for k in ("scope","fingerprint","inputSha256")))
                c=snapshots[e["t"],m["snapshot"]]
                fields={k:c[k] for k in ("facts","summary","next")}
                brief=json.dumps(fields,ensure_ascii=False,separators=(",",":"))
                check(c["run"]==row["n"] and hashlib.sha256(brief.encode()).hexdigest()==m["inputSha256"])
                entries[jid]=(m,fields)
            elif row["state"]=="completed":
                check(jid in entries and e["kind"]=="jobResult" and m["cost"]==0)
                request,fields=entries[jid]
                check(all(request[k]==m[k] for k in ("inputSha256","snapshot","fingerprint")))
                u=m["usage"]
                keys(u,"field score label input_bytes")
                check(integer(u["score"],0) and u["score"]<=100 and
                      u["input_bytes"]==sum(len(x.encode()) for x in fields.values())<=8192)
                if u["label"]=="action":
                    check(u["field"] in fields and e["body"] and e["body"] in
                          fields[u["field"]].splitlines())
                else:
                    check(u["label"]=="abstain" and u["field"]=="" and
                          e["body"]=="Нет уверенного выбора / No confident match")
                done.add(jid)
            else:
                check(jid in entries and e["kind"]=="settle" and m["cost"]==0)
                done.add(jid)
            continue
        if jid not in fixtures:
            check(m.get("kind") not in ("fixture","local","contract","qwen") and not m.get("fixture"))
            continue
        row=fixtures[jid]
        price=UNITS[row["model"]]
        check(m["model"]==row["model"] and m["run"]==row["n"] and jid not in done)
        if e["kind"]=="execute":
            check(jid not in pending and m["kind"]=="fixture" and m["reserve"]==0 and
                  integer(m["reservedUnits"]) and m["reservedUnits"]==price and
                  re.fullmatch("[0-9a-f]{64}",m["scope"]))
            pending.add(jid)
        else:
            check(jid in pending and m["cost"]==0 and integer(m["usedUnits"],0))
            if row["state"]=="completed":
                check(e["kind"]=="jobResult" and m["kind"]=="fixture" and m["usedUnits"]==price)
            else:
                check(e["kind"]=="settle" and m["fixture"] is True and m["usedUnits"]==0)
            done.add(jid)
    check(done==set(fixtures)|set(local_jobs)|set(checks)|set(qwen_jobs))


def journal(events,p,cards,snapshots,runs,attachments,jobs):
    import office
    from owner_requests import proposal, TRANSITIONS
    from reply_merge import EDITABLE, validate as validate_reply
    created, evidence, ids, decisions, packets, requests, linked = set(),set(),{}, {}, {}, {},set()
    from handoff import decisions as project_decisions
    from owner_requests import fingerprint
    prior_decisions = {}
    projected = {}
    binding = None
    configured = False
    last_queue = None
    last = 0
    check(events and events[0]["kind"] == "project")
    for e in events:
        keys(e, "id p t at kind author body meta")
        i,t,kind,m = e["id"],e["t"],e["kind"],e["meta"]
        check(integer(i) and i > last and type(m) is dict and type(e["body"]) is str and type(e["author"]) is str)
        last = i
        when(e["at"])
        check(kind in PROJECT_EVENTS if t is None else t in cards and kind in TASK_EVENTS)
        check(t is None or kind=="create" or t in created)
        if kind in ("ownerRequest","replyMerge"):
            ctx=m["context"]
            keys(ctx,"p t rev run profile role version projectRev related card request event cursor")
            check(ctx["p"]==p and ctx["t"]==t and integer(ctx["run"]) and integer(ctx["rev"])
                  and integer(ctx["projectRev"],0) and ctx["profile"] in st.PROFILES
                  and runs[t,ctx["run"]]["role"]==ctx["role"] and type(ctx["version"]) is str)
            check(integer(ctx["event"]) and ids[ctx["event"]][0]==t and integer(ctx["cursor"],0)
                  and (not ctx["cursor"] or ids[ctx["cursor"]]==(t,"ownerRequest")))
            check(all(re.fullmatch("[a-f0-9]{64}",ctx[k]) for k in ("card","related")))
            check(not ctx["request"] or re.fullmatch("[a-f0-9]{64}",ctx["request"]))
        if "run" in m:
            check(integer(m["run"]) and (t,m["run"]) in runs)
        if "snapshot" in m and m["snapshot"]:
            check(integer(m["snapshot"]) and (t,m["snapshot"]) in snapshots)
        if kind == "project":
            check(not m.get("office"))
            st.project_fields(m)
        elif kind == "create":
            check(t not in created and m["profile"] in st.PROFILES and all(k in cards for k in m.get("deps",[])))
            check(not m.get("parent") or m["parent"] in cards)
            created.add(t)
            st.task_fields(m)
        elif kind == "attachment":
            f=attachments[m["id"]]
            check(f["t"]==t and f["sha256"]==m["sha256"] and f["name"]==e["body"] and f["id"] not in evidence)
            evidence.add(f["id"])
        elif kind == "decision":
            previous=m.get("supersedes")
            if previous is not None:
                check(integer(previous) and decisions.pop(previous,None)==t)
            ref=m.get("evidence","")
            if ref.startswith("F-"):
                check(ref in evidence and attachments[ref]["t"]==t)
            else:
                st.url(ref)
            decisions[i]=t
            projected[t]=e["body"]
            prior_decisions.setdefault(t,[]).append(e)
        elif kind == "packet":
            pid=m["packetId"]
            identifier(pid, "H")
            c=snapshots[t,m["snapshot"]]
            check(pid not in packets and m["p"]==p and m["t"]==t and m["sourceRev"]==c["rev"]
                  and m["replyRev"]==m["sourceRev"]+1 and m["lang"] in ("ru","en"))
            check(all(m[k]==c[k] for k in ("profile","run","version","role")))
            check(isinstance(m["files"],list) and len(m["files"])<=8 and isinstance(m["decisions"],list))
            check(m["decisions"]==project_decisions(prior_decisions.get(t,[])))
            check(len({f["id"] for f in m["files"]})==len(m["files"]))
            for f in m["files"]:
                check(f["id"] in evidence)
                ref=attachments[f["id"]]
                suffix=ref["name"].rsplit(".",1)[-1].lower()
                check(ref["t"]==t and all(f[k]==ref[k] for k in ("name","sha256"))
                      and f["path"]=="evidence/"+f["id"]+"."+suffix)
            for item in m["decisions"]:
                check(integer(item["id"]) and ids.get(item["id"])==(t,"decision"))
                for k in ("supersedes","cancelledBy"):
                    if item.get(k) is not None:
                        check(ids.get(item[k])==(t,"decision"))
            packets[pid]=m
        elif kind == "ownerRequest":
            keys(m,"question arguments alternatives action scope consequences evidence independent "
                   "id transition status context source choice comment previous")
            ctx=m["context"]
            check(ctx["p"]==p and ctx["t"]==t and (t,ctx["run"]) in runs and integer(ctx["rev"]))
            check(integer(m["previous"],0) and (not m["previous"] or ids[m["previous"]]==(t,"ownerRequest")))
            check(integer(m["id"],0) and m["source"] in ("manual","file") and TRANSITIONS[m["transition"]]==m["status"])
            check(m["id"]==0 if m["transition"]=="open" else requests.get(m["id"])==t)
            check(type(m["choice"]) is int and -1<=m["choice"]<len(m["alternatives"]))
            check(isinstance(m["comment"],str))
            proposal({k:m[k] for k in ("question","arguments","consequences","action","scope","evidence",
                                       "independent","alternatives")})
            requests[m["id"] or i]=t
        elif kind in ("replyMerge","replyUndo"):
            packet=packets[m["packetId"]]
            check(packet["t"]==t and packet["packetId"]==m["reply"]["packetId"])
            validate_reply(m["reply"],packet)
            check(m["digest"]==fingerprint(m["reply"]) and m["state"] in ("merged","deferred","undone"))
            check(all(m[k]==packet[k] for k in ("snapshot","run","profile","version")))
            check(type(m["pending"]) is list and all(k in (*EDITABLE,"result") for k in m["pending"]))
            check(type(m["changes"]) is dict and type(m["previous"]) is dict and integer(m["conflicts"],0))
            if kind=="replyMerge":
                check(type(m["comment"]) is str and type(m["absent"]) is list and type(m["seal"]) is str)
                check(type(m["choices"]) is dict and type(m["rows"]) is list and type(m["context"]) is dict)
                check(all(type(x) is dict and type(x["key"]) is str and x["kind"] in
                          ("unknown","protected","owner","conflict","same","incoming")
                          and all(x[k] is None or type(x[k]) is str for k in ("base","current","incoming"))
                          for x in m["rows"]))
            else:
                check(ids.get(m["target"])==(t,"replyMerge"))
        elif kind=="import" and m.get("packetId"):
            check(packets[m["packetId"]]["t"]==t)
        elif kind in ("execute","cancelJob","settle","jobResult","jobUnknown"):
            check(jobs[m["id"]]==t)
        elif kind=="officeBinding":
            check(binding is None and office.matches("[a-z][a-z0-9-]{7,47}",m["scope"]))
            binding=(m["source"],m["scope"])
        elif kind in ("officeConfig","officeQueue"):
            check(binding==(m["source"],m["scope"]))
            check(configured==(kind=="officeQueue"))
            office.validate_channel_event(kind,m,p)
            if kind=="officeQueue":
                pending=last_queue["deferred"] if last_queue else []
                prior=last_queue["revision"] if last_queue else 0
                check(m["revision"]==(prior if pending else prior+1))
                if pending:
                    check((m["accepted"] or m["rejected"]) and
                          set(pending)==set(m["accepted"]+m["rejected"]+m["deferred"]))
                last_queue=m
            configured=True
        elif kind.startswith("office"):
            if kind!="officeRejected":
                check(binding==(m["source"],m["scope"]))
            check(integer(m["revision"],0))
            if kind=="officeImport":
                check(type(m["items"]) is list and len(m["items"])<=64)
                for item in m["items"]:
                    check(item["t"] in cards and (item["t"],item["id"]) in linked and type(item["evidence"]) is str)
            if kind=="officeStatus":
                check(office.matches("TASK-[1-9][0-9]{0,8}",m["id"]) and office.matches(office.TITLE,m["title"]))
                check(m["status"] in ("queued","active","blocked","review","done"))
                linked.add((t,m["id"]))
            if "audit" in m:
                office.parse(m["audit"]["raw"],m["sha256"])
                check(all(type(m["audit"][k]) is list for k in ("accepted","rejected","conflicts")))
        if "changes" in m and kind in ("edit","replyMerge","replyUndo"):
            fields=m["changes"]
            check(type(fields) is dict and all(k in cards for k in fields.get("deps",[])))
            check(not fields.get("parent") or fields["parent"] in cards)
        ids[i]=(t,kind)
    check(created==set(cards) and evidence==set(attachments))
    check(all(projected.get(t,"")==a["decision"] for t,a in cards.items()))
