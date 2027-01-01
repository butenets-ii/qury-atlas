"""Owner-reviewed, single-project iCalendar export. No calendar client or network."""
from datetime import date, datetime, timezone
from hashlib import sha256
import json
import re
from uuid import uuid4

from storage import STATES, Problem, event, get_task, require


FIELDS = ("title", "project", "profile", "priority")
STALE = "Данные изменились. Повторите просмотр. / Data changed. Preview again."
INVALID = "Проверьте выбор задач и полей. / Check tasks and fields."


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def summary(project, task, fields, lang):
    profile = task["profile"]
    priority = task.get("priority", "normal")
    if lang == "en":
        profile = {"Локальная модель": "Local model", "Другой профиль": "Other profile"}.get(profile, profile)
        levels = {"high": "High priority", "normal": "Normal priority", "low": "Low priority"}
    else:
        levels = {"high": "Высокий приоритет", "normal": "Обычный приоритет", "low": "Низкий приоритет"}
    values = dict(title=task["title"], project=project["name"], profile=profile, priority=levels[priority])
    parts = [] if "title" in fields else ["Task due" if lang == "en" else "Срок задачи"]
    parts.extend(values[k] for k in FIELDS if k in fields)
    text = " · ".join(parts).replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"[\x00-\x09\x0b-\x1f\x7f]", " ", text)


def escape(text):
    return text.replace("\\", "\\\\").replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,")


def fold(line):
    # RFC 5545 §3.1. A continuation space occupies one of the 75 octets.
    part = ""
    size = 0
    for char in line:
        width = len(char.encode("utf-8"))
        if size + width > 75:
            yield part
            part, size = " ", 1
        part += char
        size += width
    yield part


def previous(db, p, t):
    row = db.execute("""SELECT meta FROM events WHERE p=? AND t=? AND kind='calendar'
                        ORDER BY id DESC LIMIT 1""", (p, t)).fetchone()
    if not row:
        return None
    old = json.loads(row["meta"])
    # Only server-generated identifiers and stamps may enter the raw property lines.
    require(isinstance(old, dict) and type(old.get("sequence")) is int
            and 0 <= old["sequence"] <= 2147483647
            and re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", str(old.get("uid")))
            and re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", str(old.get("stamp")))
            and re.fullmatch(r"[0-9a-f]{64}", str(old.get("fingerprint"))), STALE, 409)
    return old


def calendar_request(db, project, d):
    """Called after owner + project checks, inside the Atlas request transaction."""
    p = project["p"]
    export = d.get("op") == "calendarExport"
    keys = {"op", "p", "items", "fields", "lang"}
    if export:
        keys.update(("preview", "confirmed"))
    require(d.get("op") in ("calendarPreview", "calendarExport") and set(d) == keys
            and d["p"] == p and d["lang"] in ("ru", "en"), INVALID)
    items, fields = d["items"], d["fields"]
    require(isinstance(items, list) and 1 <= len(items) <= 100 and isinstance(fields, list)
            and all(k in FIELDS for k in fields) and len(set(fields)) == len(fields), INVALID)
    require(not project["archived"], STALE, 409)
    events, pending, seen = [], [], set()
    for item in items:
        require(isinstance(item, dict) and set(item) == {"t", "rev"}
                and type(item["rev"]) is int and isinstance(item["t"], str)
                and re.fullmatch(r"T-[A-Z0-9-]{1,30}", item["t"]) and item["t"] not in seen, INVALID)
        t = item["t"]
        seen.add(t)
        task = get_task(db, p, t)
        require(item["rev"] == task["rev"] and not task["archived"]
                and task["status"] in STATES[:-1], STALE, 409)
        due = task["due"]
        try:
            require(date.fromisoformat(due).isoformat() == due, INVALID)
        except (TypeError, ValueError):
            raise Problem("Нет корректного срока / A valid due date is required") from None
        text = summary(project, task, fields, d["lang"])
        fp = digest([due, text])
        old = previous(db, p, t)
        seq = old["sequence"] + int(old["fingerprint"] != fp) if old else 0
        require(seq <= 2147483647, STALE, 409)
        events.append(dict(t=t, summary=text, due=due, sequence=seq))
        pending.append((old, fp))

    # Bind the exact review, including item order and revisions. An unchanged retry
    # computes the same sequence even after its first successful commit.
    preview = digest([p, project["rev"], items, fields, d["lang"], events])
    if not export:
        return dict(preview=preview, events=events)
    require(d["confirmed"] is True and d["preview"] == preview, STALE, 409)

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Qury Atlas//Task calendar//EN",
             "CALSCALE:GREGORIAN"]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for entry, (old, fp) in zip(events, pending):
        meta = old
        if not old or old["fingerprint"] != fp:
            meta = dict(uid=old["uid"] if old else str(uuid4()), stamp=stamp, sequence=entry["sequence"],
                        fingerprint=fp, fields=fields, due=entry["due"])
            event(db, p, entry["t"], "calendar", "Календарь · ICS", meta)
        # DATE without DTEND or DURATION spans one calendar day (RFC 5545 §3.6.1).
        lines.extend(["BEGIN:VEVENT", "UID:" + meta["uid"], "DTSTAMP:" + meta["stamp"],
                      "SEQUENCE:" + str(meta["sequence"]), "DTSTART;VALUE=DATE:" + entry["due"].replace("-", ""),
                      "CLASS:PRIVATE", "TRANSP:TRANSPARENT", "SUMMARY:" + escape(entry["summary"]), "END:VEVENT"])
    lines.append("END:VCALENDAR")
    return dict(ics="".join(part + "\r\n" for line in lines for part in fold(line)), count=len(events))
