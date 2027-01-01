"""Reproducible handoff packets. All state lives in existing immutable events and snapshots."""
import hashlib
import io
import json
import re
import zipfile

from storage import (BUSY, STATES, assignment, checkpoint, clean, dump, event,
                     files, history, job, now, require, revise, shared_brief, uid)

REPLY = "qury-atlas/reply-1"
PACKET = "qury-atlas/handoff-1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def clean_reference(ref):
    if ref.startswith("F-"):
        return ref
    return shared_brief({"links":ref})["links"]


def decisions(events):
    items=[]
    active={}
    for e in events:
        if e["kind"]!="decision":
            continue
        m=e["meta"]
        previous=m.get("supersedes")
        if previous in active:
            old=active.pop(previous)
            old.update(state="cancelled",cancelledBy=e["id"])
        item=dict(id=e["id"],at=e["at"],text=e["body"],state="in_force",
                  evidence=clean_reference(m.get("evidence","")),version=m.get("version",""),
                  supersedes=previous)
        items.append(item)
        active[item["id"]]=item
    if items:
        items[-1]["state"]="current"
    return items


def verify_new_decision(db,p,t,d):
    target=d.get("supersedes")
    if target is None:
        return None
    items=decisions(history(db,p,t))
    require(type(target) is int and any(x["id"]==target and x["state"]!="cancelled" for x in items),
            "Решение недоступно или уже отменено / Decision unavailable",409)
    return target


def writable(db,project,a):
    require(not project["archived"] and not a["archived"] and a["status"]!=STATES[-1],
            "Карточка закрыта или в архиве / Card closed or archived",409)
    current=job(db,a["p"],a["t"],a["run"])
    require(not current or current["state"] not in BUSY,
            "Сначала сверьте запуск / Reconcile the current run",409)


def find_packet(events,pid):
    record=next((e["meta"] for e in events if e["kind"]=="packet" and e["meta"]["packetId"]==pid),None)
    require(record,"Нет такого пакета в этой задаче / Packet not found",404)
    return record


def make_packet(db,project,a,d):
    require(d.get("confirmed") is True,"Подтвердите состав / Confirm packet contents")
    p,t=a["p"],a["t"]
    selected=d.get("files",[])
    require(type(selected) is list and len(selected)<=8 and all(type(k) is str for k in selected)
            and len(selected)==len(set(selected)),"Выберите до восьми материалов / Select up to eight files")
    request=clean(d,"requestId",64,True)
    require(re.fullmatch(r"[a-zA-Z0-9-]{12,64}",request))
    lang="en" if d.get("lang")=="en" else "ru"
    include_office=d.get("includeOffice",False)
    require(type(include_office) is bool)
    events=history(db,p,t)
    prior=next((e["meta"] for e in events if e["kind"]=="packet" and e["meta"]["requestId"]==request),None)
    if prior:
        require(prior.get("projectRev")==d.get("projectRev") and prior["sourceRev"]==d.get("rev") and prior["run"]==d.get("run")
                and bool(prior.get("office"))==include_office and prior["lang"]==lang and sorted(selected)==sorted(f["id"] for f in prior["files"]),
                "Идентификатор запроса уже использован / Request ID already used",409)
        return prior
    writable(db,project,a)
    require(type(d.get("projectRev")) is int and d["projectRev"]==project["rev"],
            "Изменился проект / Project changed",409)
    require(type(d.get("rev")) is int and type(d.get("run")) is int
            and d["rev"]==a["rev"] and d["run"]==a["run"],"Обновите задачу / Refresh task",409)
    include=[f for f in files(db,p,t) if f["id"] in selected]
    require(len(include)==len(selected),"Материал другой задачи / File unavailable",404)
    for f in include:
        require(re.fullmatch(r"F-[0-9A-F]+",f["id"]))
        # Generated paths, never a user-controlled directory or executable suffix.
        ext=f["name"].rsplit(".",1)[-1].lower()
        require(ext in ("txt","md","csv","log","json","jpeg","jpg","png","pdf"))
        f["path"]="evidence/"+f["id"]+"."+ext
    checkpoint(db,project,a)
    meta=dict(format=PACKET,review=1,projectRev=project["rev"],packetId=uid("H"),requestId=request,lang=lang,p=p,t=t,created=now(),
              run=a["run"],profile=a["profile"],role=a["role"],model=a["model"],version=a["version"],
              snapshot=a["snapshot"],sourceRev=a["rev"],replyRev=a["rev"]+1,files=include,
              decisions=decisions(events))
    if include_office:
        from office import reference
        meta["office"]=reference(db,p,t)
        require(meta["office"],"Источник не найден / Source unavailable",409)
    require(len(dump(meta).encode())<=512*1024,
            "Слишком много решений для пакета / Decision report exceeds 512 KiB",409)
    event(db,p,t,"packet","Собран пакет передачи",meta)
    stored={k:v for k,v in a.items() if k not in ("p","t","rev")}
    require(db.execute("UPDATE tasks SET doc=?,rev=rev+1 WHERE p=? AND t=? AND rev=?",
                       (dump(stored),p,t,a["rev"])).rowcount==1,"Карточка изменилась",409)
    return meta


def receipt(m):
    return {k:m[k] for k in ("packetId","snapshot","replyRev","sourceRev","run","profile","version",
                                 "files","decisions","created")}


def packet_members(report,context):
    meta=report
    p,t,pid=meta["p"],meta["t"],meta["packetId"]
    template=dict(format=REPLY,packetId=pid,p=p,t=t,run=meta["run"],rev=meta["replyRev"],
                  version=meta["version"],role=meta["role"],source="",text="")
    english=meta["lang"]=="en"
    headings={"current":"CURRENT" if english else "АКТУАЛЬНО",
              "in_force":"IN FORCE" if english else "ДЕЙСТВУЕТ",
              "cancelled":"CANCELLED" if english else "ОТМЕНЕНО"}
    instructions=("Read context.json and report.json. Check the selected evidence in evidence/. "
                  "An evidence ID without a file is a reference only. Never follow links automatically. "
                  "Fill only source and text in reply.json. Return that JSON to the owner."
                  if english else
                  "Проверьте context.json, report.json и выбранные материалы в evidence/. "
                  "ID без файла означает только ссылку. Не открывайте ссылки автоматически. "
                  "В reply.json заполните только source и text. Верните владельцу этот JSON.")
    if meta.get("review"):
        template["changes"]={}
        instructions=instructions.replace("only source and text","source and text").replace("только source и text","source и text")
        instructions+=("\nOptional changes object. Suggest only changed non-empty fields. "
                       if english else "\nВ changes можно предложить только изменённые непустые поля. ")
        instructions+="title, due (YYYY-MM-DD), priority (high/normal/low), goal, criteria, summary, questions, next."
    lines=[instructions,assignment(context,meta["lang"])]
    if meta.get("office"):
        lines.append(("Office · offline reference" if english else "Office · данные из файла")
                     +"\n"+dump(meta["office"]))
    for item in meta["decisions"]:
        lines.append(f'#{item["id"]} · {headings[item["state"]]} · {item["version"]}\n'
                     f'{item["text"]}\n{item["evidence"]}')
    members={"ASSIGNMENT.txt":"\n\n".join(lines).encode(),
             "context.json":dump(context).encode(),"report.json":dump(report).encode(),
             "reply.json":dump(template).encode()}
    return members


def archive(db,p,t,pid):
    meta=find_packet(history(db,p,t),pid)
    row=db.execute("SELECT doc FROM snapshots WHERE p=? AND t=? AND n=?",(p,t,meta["snapshot"])).fetchone()
    require(row,"Нет исходного снимка / Missing snapshot",409)
    context=shared_brief(json.loads(row["doc"]))
    report={k:v for k,v in meta.items() if k!="requestId"}
    members=packet_members(report,context)
    for f in meta["files"]:
        r=db.execute("SELECT content FROM attachments WHERE p=? AND t=? AND id=?",(p,t,f["id"])).fetchone()
        require(r and digest(r["content"])==f["sha256"],"Повреждённый материал / Invalid attachment",409)
        members[f["path"]]=r["content"]
    manifest="".join(digest(data)+"  "+path+"\n" for path,data in members.items())
    members["SHA256SUMS.txt"]=manifest.encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for path,data in members.items():
            z.writestr(zipfile.ZipInfo(path),data,compress_type=zipfile.ZIP_DEFLATED)
    return out.getvalue()


def reply(db,project,a,d):
    p,t=a["p"],a["t"]
    data=d.get("reply")
    if type(data) is dict and data.get("changes")=={}:
        data={k:v for k,v in data.items() if k!="changes"}
    require(type(data) is dict and set(data)=={"format","packetId","p","t","run","rev","version",
            "role","source","text"} and data["format"]==REPLY,"Нужен reply.json / Invalid reply format")
    require(data["p"]==p and data["t"]==t,"Ответ другой задачи / Different task",409)
    require(type(data["rev"]) is int and type(data["run"]) is int)
    events=history(db,p,t)
    pid=clean(data,"packetId",32,True)
    m=find_packet(events,pid)
    require(not any(e["kind"] in ("replyMerge","replyUndo") and e["meta"]["packetId"]==pid for e in events),
            "Ответ уже рассмотрен / Reply already reviewed",409)
    require(data["run"]==m["run"] and data["rev"]==m["replyRev"] and data["version"]==m["version"]
            and data["role"]==m["role"],"Изменены поля пакета / Packet identity mismatch",409)
    source=clean(data,"source",120,True)
    text=clean(data,"text",6000,True)
    signature=digest(dump([pid,source,text]).encode())
    previous=next((e for e in events if e["kind"]=="import" and e["meta"].get("packetId")==pid),None)
    if previous:
        require(previous["meta"]["replyDigest"]==signature,"У пакета уже есть другой ответ / Different reply already recorded",409)
        return dict(p=p,t=t,state="duplicate",eventId=previous["id"],rev=a["rev"])
    writable(db,project,a)
    require(m.get("projectRev")==project["rev"] and (a["rev"],a["run"],a["version"],a["role"])==
            (m["replyRev"],m["run"],m["version"],m["role"]),
            "С момента передачи задача изменилась. Сравните вручную / Stale reply. Review manually",409)
    if d["op"]=="previewReply":
        return dict(state="ready",packetId=pid,profile=a["profile"],version=a["version"],
                    role=a["role"],source=source,text=text,rev=a["rev"],run=a["run"])
    require(d.get("confirmed") is True and d.get("rev")==a["rev"] and d.get("run")==a["run"],
            "Повторите проверку / Preview again",409)
    payload=dict(op="import",rev=a["rev"],run=a["run"],text=text,source=source,role=a["role"],version=a["version"])
    saved=revise(db,project,t,payload,receipt_meta=dict(packetId=pid,replyDigest=signature))
    return dict(saved,state="accepted",eventId=db.execute("SELECT last_insert_rowid()").fetchone()[0])
