"""Three-way review of a single offline handoff response. Owner-only, no dispatch."""
import json
import re

from handoff import digest, find_packet, REPLY, writable
from owner_requests import Register, canonical, fingerprint
from storage import clean, dump, event, history, require, task_fields

EDITABLE = ("title", "due", "priority", "summary", "goal", "criteria", "questions", "next")
PROTECTED = {"decision", "decisions", "evidence", "attachments", "files", "facts", "links",
             "version", "limits", "status", "role", "profile", "run", "deps", "parent",
             "approval", "requests", "notes", "result", "model", "project", "p", "t"}
IDENTITY = ("p", "t", "run", "version", "role")
REVIEW = ("replyMerge", "replyUndo")
CHANGED = "Карточка или ответ изменились. Повторите сверку. / Changed. Review again."
INVALID = "Проверьте формат reply.json / Check reply.json"


def decode(raw):
    def distinct(pairs):
        obj = dict(pairs)
        require(len(pairs) == len(obj), "Повтор поля / Duplicate key")
        return obj
    try:
        require(isinstance(raw, str) and len(raw.encode()) <= 65536, INVALID)
        obj = json.loads(raw.lstrip("\ufeff"), object_pairs_hook=distinct)
        json.dumps(obj, ensure_ascii=False, allow_nan=False).encode()
        return obj
    except (ValueError, UnicodeError, RecursionError):
        require(False, INVALID)


def validate(data, packet):
    keys = {"format", "packetId", "rev", *IDENTITY, "source", "text"}
    require(set(data) in (keys, keys | {"changes"}) and data["format"] == REPLY, INVALID)
    require(type(data["rev"]) is int and type(data["run"]) is int
            and data["rev"] == packet["replyRev"]
            and all(data[k] == packet[k] for k in IDENTITY), CHANGED, 409)
    changes = data.get("changes", {})
    require(isinstance(changes, dict) and len(changes) <= 24, INVALID)
    require("result" not in changes, "Результат укажите только в text / Use text for the result")
    for key, value in changes.items():
        require(isinstance(key, str) and re.fullmatch(r"[\w.-]{1,64}", key), INVALID)
        if key in EDITABLE:
            # No implicit deletion or silent normalization of the proposed field.
            require(clean(changes, key, 140 if key == "title" else 2000, True) == value,
                    "Проверьте пустые поля и пробелы / Check empty fields and whitespace")
    return dict(data, source=clean(data, "source", 120, True),
                text=clean(data, "text", 6000, True), changes=changes)


def review_index(db, p):
    """Never expose reply text, private evidence or owner comments on the board."""
    index = {}
    for t, eid, at, raw in db.execute(
            "SELECT t,id,at,meta FROM events WHERE p=? AND kind IN ('replyMerge','replyUndo') ORDER BY id", (p,)):
        m = json.loads(raw)
        index.setdefault(t, {})[m["packetId"]] = dict(
            packetId=m["packetId"], eventId=eid, at=at, state=m["state"],
            count=len(m["pending"]), conflicts=m["conflicts"], version=m["version"],
            profile=m["profile"], run=m["run"], snapshot=m["snapshot"])
    return {t: [x for x in values.values() if x["count"]] for t, values in index.items()}


def compare(base, a, data, remaining):
    proposed = {k: v for k, v in data["changes"].items() if k in EDITABLE}
    proposed["result"] = data["text"]
    task_fields(dict(a, **proposed))  # same date, priority and title checks as a manual edit
    rows = []
    for key in (*EDITABLE, "result"):
        before = base.get(key, "normal" if key == "priority" else "")
        current = a.get(key, "")
        incoming = proposed.get(key)
        if remaining is not None and key not in remaining:
            continue
        if incoming is None and before == current:
            continue
        if incoming is None or (incoming == before and before != current):
            kind = "owner"
        elif incoming == current:
            kind = "same"
        else:
            kind = "conflict" if current != before else "incoming"
        rows.append(dict(key=key, kind=kind, base=before, current=current, incoming=incoming))
    if "decision" not in data["changes"] and base.get("decision") != a.get("decision"):
        rows.append(dict(key="decision", kind="protected", base=base.get("decision"),
                         current=a.get("decision"), incoming=None))
    for key, value in data["changes"].items():
        if key not in EDITABLE:
            shown = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
            rows.append(dict(key=key, kind="protected" if key in PROTECTED else "unknown",
                             base=base.get(key) if key in ("decision", "version") else None,
                             current=a.get(key) if key in ("decision", "version") else None, incoming=shown))
    return rows


def source(db, project, a, d, events):
    require(sum(k in d for k in ("reply", "raw", "packetId")) == 1, INVALID)
    if "packetId" in d:
        pid = clean(d, "packetId", 32, True)
        data = None
    else:
        data = decode(d["raw"]) if "raw" in d else d["reply"]
        require(isinstance(data, dict), INVALID)
        pid = clean(data, "packetId", 32, True)
        require(pid == data["packetId"] and data.get("p") == a["p"] and data.get("t") == a["t"],
                "Другая карточка / Different card", 409)
    packet = find_packet(events, pid)
    records = [e for e in events if e["kind"] in (*REVIEW, "import") and e["meta"].get("packetId") == pid]
    last = records[-1] if records else None
    if data is None:
        require(last and "reply" in last["meta"], "Нет такого ответа / No stored reply", 404)
        data = last["meta"]["reply"]
    data = validate(data, packet)
    if last:
        meta = last["meta"]
        if last["kind"] == "import":
            require(not data["changes"] and meta["replyDigest"] == digest(
                dump([pid, data["source"], data["text"]]).encode()), CHANGED, 409)
        else:
            require(fingerprint(data) == meta["digest"],
                    "Для пакета сохранён другой ответ / Different reply already recorded", 409)
        if not meta.get("pending"):
            return dict(state="duplicate", eventId=last["id"], packetId=pid)
        require(d.get("seal") != meta.get("seal") or d["op"] == "previewMerge", CHANGED, 409)
    writable(db, project, a)
    row = db.execute("SELECT doc FROM snapshots WHERE p=? AND t=? AND n=?",
                     (a["p"], a["t"], packet["snapshot"])).fetchone()
    require(row, "Нет снимка / Missing snapshot", 409)
    base = json.loads(row["doc"])
    require(all(base[k] == packet[k] for k in IDENTITY) and base["rev"] == packet["sourceRev"], CHANGED, 409)
    remaining = last["meta"]["pending"] if last else None
    rows = compare(base, a, data, remaining)
    ctx = Register(db, project).context(a)
    seal = fingerprint([ctx, packet["packetId"], base, data, last["id"] if last else 0])
    return dict(state="review", packetId=pid, snapshot=packet["snapshot"],
                profile=packet["profile"], version=packet["version"], run=packet["run"],
                sourceRev=packet["sourceRev"], currentTitle=a["title"], currentRev=a["rev"], currentVersion=a["version"],
                currentProfile=a["profile"], currentRun=a["run"], source=data["source"],
                resumed=bool(last), comment=last["meta"]["comment"] if last else "",
                stale=packet["replyRev"] != a["rev"] or packet["projectRev"] != project["rev"],
                rows=rows, seal=seal, reply=data, context=ctx)

def write(db, a, changes, remove=()):
    updated = {k: v for k, v in a.items() if k not in ("p", "t", "rev", *remove)}
    updated.update(changes)
    task_fields(updated)
    count = db.execute("UPDATE tasks SET doc=?,rev=rev+1 WHERE p=? AND t=? AND rev=?",
                       (dump(updated), a["p"], a["t"], a["rev"])).rowcount
    require(count == 1, CHANGED, 409)


def undoable(latest, ctx):
    if not latest or latest["kind"] != "replyMerge":
        return False
    m = latest["meta"]
    original = m["context"]
    return (bool(m["changes"]) and ctx["event"] == latest["id"]
            and ctx["rev"] == original["rev"] + 1
            and all(ctx[k] == original[k] for k in ("projectRev", "cursor", "related", "run")))


def undo(db, project, a, d, events):
    writable(db, project, a)
    ctx = Register(db, project).context(a)
    latest = next((e for e in reversed(events) if e["kind"] in REVIEW), None)
    require(undoable(latest, ctx) and type(d.get("eventId")) is int and d["eventId"] == latest["id"]
            and type(d.get("rev")) is int and d["rev"] == a["rev"] and d.get("confirmed") is True,
            CHANGED, 409)
    m = latest["meta"]
    write(db, a, m["previous"], m["absent"])
    # A rollback is a new revision. It never reopens a consumed packet.
    record = {k: m[k] for k in ("profile", "run", "version", "packetId", "snapshot", "digest", "reply")}
    record.update(state="undone", pending=[], conflicts=0, target=latest["id"],
                  changes=m["previous"], previous=m["changes"])
    event(db, a["p"], a["t"], "replyUndo", "Изменения ответа отменены", record)
    return dict(state="undone", rev=a["rev"] + 1, eventId=db.execute("SELECT last_insert_rowid()").fetchone()[0])


def handle(db, project, a, d):
    events = history(db, a["p"], a["t"])
    if d["op"] == "undoMerge":
        return undo(db, project, a, d, events)
    review = source(db, project, a, d, events)
    if d["op"] == "previewMerge" or review["state"] == "duplicate":
        return review
    require(d["op"] == "mergeReply" and d.get("confirmed") is True and d.get("seal") == review["seal"],
            CHANGED, 409)
    choices = d.get("choices")
    override = d.get("override", [])
    comment = clean(d, "comment", 1000)
    actions = {r["key"]: r for r in review["rows"] if r["kind"] in ("conflict", "incoming")}
    require(isinstance(choices, dict) and set(choices) == set(actions)
            and all(v in ("accept", "keep", "defer") for v in choices.values()),
            "Выберите действие для каждой правки / Choose an action for every change")
    conflicts = [k for k in actions if actions[k]["kind"] == "conflict"]
    explicit = [k for k in conflicts if choices[k] == "accept"]
    require(isinstance(override, list) and all(type(k) is str for k in override)
            and sorted(override) == sorted(explicit),
            "Подтвердите замену конфликтующих полей / Confirm conflict overrides", 409)
    pending = [k for k in actions if choices[k] == "defer"]
    require(not (review["resumed"] and pending and len(pending) == len(actions)
                 and comment == review["comment"]), "Нет нового решения / Nothing changed", 409)
    changes = {k: r["incoming"] for k, r in actions.items() if choices[k] == "accept"}
    if "result" in changes:
        data = review["reply"]
        label = " · ".join((data["source"], data["role"], data["version"] or "—",
                            "№" + str(data["run"]), review["packetId"]))
        changes.update(result_run=data["run"], result_version=data["version"], result_source=label)
    previous = {k: a[k] for k in changes if k in a}
    absent = [k for k in changes if k not in a]
    if changes:
        write(db, a, changes)
    state = "deferred" if pending else "merged"
    record = {k: review[k] for k in ("profile", "run", "version", "packetId", "snapshot", "sourceRev",
                                      "context", "seal", "reply", "rows")}
    record.update(state=state, comment=comment, digest=fingerprint(review["reply"]),
                  choices=choices, pending=pending, override=explicit,
                  conflicts=sum(k in conflicts for k in pending), changes=changes,
                  previous=previous, absent=absent)
    event(db, a["p"], a["t"], "replyMerge", "Сверка ответа", record)
    return dict(state=state, rev=a["rev"] + int(bool(changes)), packetId=review["packetId"],
                eventId=db.execute("SELECT last_insert_rowid()").fetchone()[0])
