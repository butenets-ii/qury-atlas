"""Owner decisions are journal records. Nothing here dispatches work or grants access."""
import hashlib
import json

from storage import BUSY, STATES, clean, event, job, require


FIELDS = {"question": 300, "arguments": 1200, "action": 500, "scope": 500,
          "consequences": 1000, "evidence": 500, "independent": 400}
TRANSITIONS = {"open": "pending", "revise": "pending", "accept": "accepted",
               "reject": "rejected", "clarify": "clarify", "cancel": "cancelled"}
CONFLICT = "Запрос или карточка изменились. Обновите страницу. / Changed. Refresh before deciding."


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def fingerprint(value):
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


def proposal(data):
    require(isinstance(data, dict) and set(data) <= set(FIELDS) | {"alternatives"},
            "Проверьте поля запроса / Check request fields")
    result = {k: clean(data, k, n, k != "independent") for k, n in FIELDS.items()}
    options = data.get("alternatives")
    require(isinstance(options, list) and 2 <= len(options) <= 5,
            "Нужно 2–5 вариантов / Provide 2–5 options")
    alternatives = [clean({"v": v}, "v", 300, True) for v in options]
    require(all("\n" not in v and "\r" not in v for v in alternatives))
    require(len({v.casefold() for v in alternatives}) == len(alternatives),
            "Варианты должны различаться / Options must be distinct")
    return dict(result, alternatives=alternatives)


class Register:
    """One authorized project and transaction. Replay the journal without overwriting it."""

    def __init__(self, db, project):
        self.project = project
        p = project["p"]
        self.events = {}
        self.index = {}
        for row in db.execute("SELECT id,t,at,meta FROM events WHERE p=? AND kind='ownerRequest' ORDER BY id", (p,)):
            data = json.loads(row["meta"])
            item = dict(data, step=row["id"], at=row["at"])
            item["id"] = item["id"] or item["step"]
            self.events.setdefault(row["t"], []).append(item)
        # A dependency's request/Office change may not bump its task revision.
        for t, rev, doc in db.execute("SELECT t,rev,doc FROM tasks WHERE p=?", (p,)):
            task = json.loads(doc)
            self.index[t] = [rev, task.get("deps", []) + [task.get("parent")], 0, 0,
                             fingerprint(task), ""]
        for t, eid in db.execute("SELECT t,max(id) FROM events WHERE p=? AND kind NOT IN ('ownerRequest','calendar','packet') GROUP BY t", (p,)):
            if t in self.index:
                self.index[t][2] = eid
        for t, steps in self.events.items():
            if t in self.index:
                self.index[t][3] = steps[-1]["step"]
                self.index[t][5] = fingerprint(steps[-1])

    def context(self, a):
        t = a["t"]
        related = {}
        work = list(self.index[t][1])
        while work:
            ref = work.pop()
            if ref and ref != t and ref not in related:
                related[ref] = self.index.get(ref)
                if related[ref]:
                    work.extend(related[ref][1])
        return dict(p=self.project["p"], t=t, rev=a["rev"], run=a["run"],
                    profile=a["profile"], role=a["role"], version=a["version"],
                    projectRev=self.project["rev"], related=fingerprint(related),
                    card=self.index[t][4], request=self.index[t][5],
                    event=self.index[t][2], cursor=self.index[t][3])

    def cards(self, a, details=False):
        rows = self.events.get(a["t"], [])
        if not rows:
            return []
        ctx = self.context(a)
        result = {}
        for change in rows:
            key = change["id"]
            if key not in result:
                result[key] = {"history": []}
            card = result[key]
            if details:
                card["history"].append(change)
            card.update(change)
        for card in result.values():
            original = card["context"]
            card["recorded"] = card["status"]
            if card["status"] in ("accepted", "pending", "clarify") and any(
                    original[k] != v for k, v in ctx.items() if k not in ("cursor", "request")):
                card["status"] = "stale"
        return list(reversed(result.values()))


def preview(db, project, a, d):
    """Untrusted offline form. Never accept an outcome or an issuer from a file."""
    def distinct(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "Повтор поля / Duplicate field")
        return obj

    raw = clean(d, "raw", 32768, True)
    try:
        data = json.loads(raw.lstrip("\ufeff"), object_pairs_hook=distinct)
        # Reject unpaired escaped surrogates and excessive nesting.
        json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf8")
    except (ValueError, RecursionError, UnicodeError):
        require(False, "Проверьте JSON / Invalid JSON")
    require(isinstance(data, dict) and set(data) == {"format", "context", "proposal"}
            and data["format"] == "atlas-owner-request/1", "Неверный бланк / Wrong request format")
    context = Register(db, project).context(a)
    require(canonical(data["context"]) == canonical(context), CONFLICT, 409)
    return dict(context=context, proposal=proposal(data["proposal"]))


def change(db, project, a, d):
    """Caller holds BEGIN IMMEDIATE and has already verified owner and project access."""
    p, t = project["p"], a["t"]
    register = Register(db, project)
    context = register.context(a)
    require(canonical(d.get("context")) == canonical(context), CONFLICT, 409)
    require(not (project["archived"] or a["archived"] or a["status"] == STATES[-1]), CONFLICT, 409)
    current = job(db, p, t, a["run"])
    require(not current or current["state"] not in BUSY, CONFLICT, 409)
    action = clean(d, "action", 16, True)
    require(action in TRANSITIONS)
    allowed = {"p", "t", "op", "action", "context", "comment"}
    cards = register.cards(a)
    last = cards[0] if cards else None
    if action == "open":
        require(not last or last["status"] in ("cancelled", "rejected"), CONFLICT, 409)
        key = 0
    else:
        allowed.update(("id", "step"))
        require(last and all(type(d.get(k)) is int and d[k] == last[k] for k in ("id", "step")),
                CONFLICT, 409)
        key = last["id"]
        states = {"revise": ("stale", "clarify"), "cancel": ("pending", "clarify", "accepted", "stale")}
        require(last["status"] in states.get(action, ("pending",)), CONFLICT, 409)
    if action in ("open", "revise"):
        allowed.update(("proposal", "source"))
        source = d.get("source")
        require(source in ("manual", "file"))
        fields = proposal(d.get("proposal"))
        original = context
    else:
        source = last["source"]
        fields = {k: last[k] for k in (*FIELDS, "alternatives")}
        original = last["context"]
    choice = -1
    if action == "accept":
        allowed.add("choice")
        choice = d.get("choice")
        require(type(choice) is int and 0 <= choice < len(fields["alternatives"]),
                "Выберите один вариант / Choose one option")
    comment = clean(d, "comment", 1000, action in ("reject", "clarify", "revise"))
    require(set(d) <= allowed, "Лишние поля / Unexpected fields")
    meta = dict(fields, id=key, transition=action, status=TRANSITIONS[action],
                context=original, source=source, choice=choice, comment=comment,
                previous=context["cursor"])
    # The event id is both a CAS step and the stable request id on creation.
    event(db, p, t, "ownerRequest", fields["question"], meta)
    step = db.execute("SELECT last_insert_rowid()").fetchone()[0]
    return dict(p=p, t=t, id=key or step, step=step, status=meta["status"])
