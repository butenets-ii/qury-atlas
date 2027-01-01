"""Read-only projection. The caller checks the grant for p in the same transaction."""
from datetime import date
import json
import re


KINDS = ("create", "edit", "handoff", "confirm", "reopen", "archive", "import",
         "jobResult", "jobUnknown", "attachment", "decision", "officeImport",
         "officeRejected", "officeStatus", "ownerRequest", "replyMerge", "replyUndo")
PRIORITIES = ("high", "normal", "low")
OFFICE_STATES = ("queued", "active", "blocked", "review", "done")


def origin(kind, author, meta):
    if kind.startswith("office"):
        return "office"
    if kind == "import":  # A user-supplied author is never evidence of a provider run.
        return "manual"
    if kind == "jobResult":
        if meta.get("kind") == "openai" and author == "OpenAI API":
            return "agent"
        return "demo" if meta.get("kind") == "test" else "system"
    if kind == "jobUnknown" or author == "Atlas":
        return "system"
    return "demo" if author == "Atlas · demo" else "owner"


def valid_day(value):
    try:
        return value == "" or date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        return False


def track(item, meta, state):
    """Reconstruct before/after values even for older edits without previous metadata."""
    from storage import PROFILES, STATES

    kind = item["kind"]
    groups = item["categories"]
    if kind == "create":
        patch = meta
    elif kind in ("edit","replyMerge","replyUndo"):
        patch = meta.get("changes", {})
    elif kind == "handoff":
        patch = {"profile": meta.get("to")}
        if meta.get("role") != meta.get("newRole"):
            item["roleChanged"] = True
        if meta.get("model") != meta.get("newModel"):
            item["modelChanged"] = True
    else:
        patch = {"status": STATES[-1] if kind == "confirm" else STATES[0]}

    for key, group, allowed in (("profile", "assignment", PROFILES), ("status", "status", STATES),
                                ("priority", "priority", PRIORITIES), ("due", "due", None)):
        if key not in patch:
            continue
        value = patch[key]
        if not (value in allowed if allowed else valid_day(value)):
            continue
        old = state.get(key)
        state[key] = value
        if kind == "create" and (value == "" or (key == "priority" and value == "normal")):
            continue
        groups.append(group)
        item[key] = value
        if kind != "create" and old is not None:
            item["previous" + key.capitalize()] = old

    if "deps" in patch or ("parent" in patch and (kind == "edit" or patch["parent"])):
        if kind != "create" or patch.get("deps") or patch.get("parent"):
            groups.append("dependency")
            if isinstance(patch.get("deps"), list):
                item["dependencyCount"] = len(patch["deps"])

    blocked = STATES[2]
    was_blocked = item.get("previousStatus", state.get("status")) == blocked and kind != "create"
    is_blocked = state.get("status") == blocked
    if kind == "edit" and "questions" in patch:
        item["questionsChanged"] = True
    if was_blocked != is_blocked:
        item["blockerState"] = "opened" if is_blocked else "resolved"
    elif is_blocked and ("questions" in patch or "dependency" in groups):
        item["blockerState"] = "changed"
    if "blockerState" in item or item.get("questionsChanged"):
        groups.append("blocker")


def office(item, meta):
    item["categories"].append("office")
    revision = meta.get("revision")
    if type(revision) is int and 0 <= revision < 2**31:
        item["revision"] = revision
    if meta.get("status") in OFFICE_STATES:
        item["officeStatus"] = meta["status"]
    audit = meta.get("audit", {})
    for key in ("accepted", "rejected", "conflicts"):
        if isinstance(audit.get(key), list):
            item[key] = len(audit[key])


def unread_count(db, p, after):
    """Do not fetch event payloads of projects that were not opened."""
    return db.execute(
        "SELECT count(*) FROM events WHERE p=? AND id>? AND kind IN ("
        + ",".join("?" for _ in KINDS) + ")", (p, after, *KINDS)).fetchone()[0]


def feed(db, p, after=0):
    """One entry per relevant journal row, oldest first. Never emit free-form fields."""
    from storage import require

    require(type(after) is int and after >= 0)
    versions = {t: json.loads(doc).get("version", "") for t, doc in db.execute(
        "SELECT t,doc FROM tasks WHERE p=?", (p,))}
    rows = db.execute(
        "SELECT id,at,t,kind,author,meta FROM events WHERE p=? AND kind IN ("
        + ",".join("?" for _ in KINDS) + ") ORDER BY id", (p, *KINDS))
    records = []
    states, decisions, created = {}, {}, {}
    for eid, at, t, kind, author, raw in rows:
        if t is not None and (t not in versions or not re.fullmatch(r"T-[A-Z0-9-]{1,30}", t)):
            continue
        meta = json.loads(raw)
        groups = []
        item = dict(id=eid, at=at, t=t, kind=kind, categories=groups, source=origin(kind, author, meta))
        if kind in ("create", "edit", "handoff", "confirm", "reopen"):
            state = states.setdefault(t, {"due": "", "priority": "normal"})
            if kind == "create":
                created[t] = item
                groups.append("task")
            track(item, meta, state)
        elif kind in ("replyMerge","replyUndo"):
            groups.append("merge")
            item["deferred"] = len(meta.get("pending", []))
            item["applied"] = sum(v == "accept" for v in meta.get("choices", {}).values())
            item["kept"] = sum(v == "keep" for v in meta.get("choices", {}).values())
            track(item, meta, states.setdefault(t, {"due": "", "priority": "normal"}))
        elif kind == "ownerRequest":
            groups.append("request")
            if meta.get("status") in ("pending","clarify","accepted","rejected","cancelled"):
                item["requestState"] = meta["status"]
            if meta.get("transition") in ("open","revise"):
                item["source"] = "manual"
        elif kind == "decision" and t is not None:
            groups.append("decision")
            chain = decisions.setdefault(t, {})
            target = meta.get("supersedes")
            if type(target) is int and target in chain and "cancelledBy" not in chain[target]:
                chain[target].update(decisionState="cancelled", cancelledBy=eid)
                item["supersedes"] = target
            if chain:
                previous = chain[next(reversed(chain))]
                if previous["decisionState"] == "current":
                    previous["decisionState"] = "earlier"
            stale = meta.get("version") and meta["version"] != versions[t]
            item["decisionState"] = "stale" if stale else "current"
            chain[eid] = item
        elif kind.startswith("office"):
            office(item, meta)
            if kind == "officeStatus" and t in created:
                created.pop(t)["source"] = "office"
        elif kind == "attachment":
            groups.append("attachment")
        elif kind == "archive":
            item["archived"] = meta.get("archived") is True
        if not groups:
            groups.append("task")
        if eid > after:
            records.append(item)
    return records
