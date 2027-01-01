"""Offline, owner-reviewed technical snapshots. No external transport or writeback."""
import hashlib
import json
import re
import secrets
from datetime import datetime

from storage import BUSY, STATES, Problem, create_task, event, get_task, job, require

SCHEMA = "atlas-office-meta/2"
HEAD = {"schema", "source", "scope", "revision", "build", "health", "checkedAt", "items"}
FIELDS = {"id", "title", "status", "evidence"}
TITLE = (r"(?:Check|Verify|Review|Test) (?:backup|restore|deployment|export|import|migration|"
         r"health|isolation|build|permissions|rollback|storage|startup|shutdown|release)"
         r"|Проверить (?:резервную копию|восстановление|развёртывание|экспорт|импорт|миграцию|"
         r"состояние|изоляцию|сборку|права|откат|хранилище|запуск|остановку|выпуск)")
INVALID = "Проверьте поля пакета Office / Invalid Office fields"
CONFLICT = "Конфликт привязки Office / Office binding conflict"
STALE = "Повторите предпросмотр Office / Preview Office again"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# Stable identifiers of the existing officeSample operation. The first three
# fixture bytes must stay identical for saved digests and replay detection.
SAMPLE_READS = {1: ("a", 1), 2: ("b", 1), 3: ("a", 2), 4: ("b", 2), 5: ("a", 3)}


def sample(index):
    require(type(index) is int and index in SAMPLE_READS)
    suffix, revision = SAMPLE_READS[index]
    return json.dumps(_read_fixture(suffix, revision), indent=2)


def _read_fixture(suffix, revision):
    """Return a fresh local observation. No clock, network or writable cursor."""
    def check(number, title, state, proof_id):
        evidence = proof_id + "@" + digest(f"synthetic {suffix} {proof_id}\n")
        return dict(id=f"TASK-{number}", title=title, status=state, evidence=evidence)

    if suffix == "a":
        checks = [check(101, "Verify backup", "queued", "TEST-101"),
                  check(102, "Review deployment", "blocked", "TEST-102")]
        if revision == 2:
            checks[0] = check(101, "Verify restore", "queued", "CHECK-201")
            checks[1]["status"] = "review"
        if revision == 3:
            # Closing an external task must not close its card. TASK-102 is
            # deliberately absent to demonstrate retention, not deletion.
            checks = [check(101, "Verify restore", "done", "CHECK-301"),
                      check(103, "Test migration", "active", "BUILD-303")]
    else:
        checks = [check(101, "Check export", "review", "TEST-101")]
        if revision == 2:
            checks = [check(101, "Verify export", "done", "CHECK-201")]
    minor = 1 if suffix == "a" else 2
    return dict(schema=SCHEMA, source="office-" + suffix, scope="demo-scope-" + suffix,
                revision=revision, build=f"1.{minor}.{revision - 1}",
                health="degraded" if suffix == "a" and revision == 1 else "ready",
                checkedAt=f"2026-01-{revision:02d}T12:00:00Z", items=checks)


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "Повтор ключа Office / Duplicate Office key")
    return data


def matches(pattern, value):
    return type(value) is str and re.fullmatch(pattern, value)


def parse(raw, expected):
    try:
        require(type(raw) is str and 0 < len(raw.encode("utf-8")) <= 32768,
                "Пакет Office до 32 КиБ / Office package up to 32 KiB")
        require(matches("[0-9a-fA-F]{64}", expected) and digest(raw) == expected.lower(),
                "Не совпадает SHA-256 / SHA-256 mismatch")
        data = json.loads(raw, object_pairs_hook=unique)
        require(type(data) is dict and data.keys() == HEAD and data["schema"] == SCHEMA, INVALID)
        require(matches("office-[a-z][a-z0-9]{0,16}", data["source"])
                and matches("[a-z][a-z0-9-]{7,47}", data["scope"])
                and type(data["revision"]) is int and 0 <= data["revision"] < 2**31
                and matches(r"[0-9]{1,6}(?:\.[0-9]{1,6}){2}", data["build"])
                and data["health"] in ("ready", "degraded", "unavailable")
                and matches("[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", data["checkedAt"]), INVALID)
        datetime.strptime(data["checkedAt"], "%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, RecursionError):
        raise Problem("Некорректный JSON или дата Office / Invalid Office JSON or date") from None
    items = data["items"]
    require(type(items) is list and 1 <= len(items) <= 64, INVALID)
    seen, proofs = set(), set()
    for item in items:
        require(type(item) is dict and item.keys() == FIELDS
                and matches("TASK-[1-9][0-9]{0,8}", item["id"])
                and matches(TITLE, item["title"])
                and item["status"] in ("queued", "active", "blocked", "review", "done")
                and matches("(?:TEST|LOG|BUILD|CHECK)-[1-9][0-9]{0,8}@[0-9a-f]{64}", item["evidence"]), INVALID)
        proof = item["evidence"].split("@")[0]
        require(item["id"] not in seen and proof not in proofs, "Повтор ID Office / Duplicate Office ID")
        seen.add(item["id"])
        proofs.add(proof)
    return dict(data, sha256=expected.lower())


HEADER_FIELDS = ("health", "build")
ITEM_FIELDS = ("title", "status", "evidence")
REVISION = "Конфликт версии Office / Office revision conflict"


def summary(db, p):
    """Only the last accepted projection. The exact submitted bytes stay in audit history."""
    row = db.execute("""SELECT at,meta FROM events WHERE p=? AND t IS NULL AND kind='officeImport'
                        ORDER BY id DESC LIMIT 1""", (p,)).fetchone()
    if row:
        data = json.loads(row["meta"])
        data.pop("audit", None)
        return dict(data, at=row["at"])


def reference(db, p, t):
    """The most recent observation that changed this card's technical projection."""
    row = db.execute("""SELECT meta FROM events WHERE p=? AND t=? AND kind='officeStatus'
                        ORDER BY id DESC LIMIT 1""", (p, t)).fetchone()
    return json.loads(row["meta"]) if row else None


def reports(db, p):
    """Counts only. For 0.4 imports reconstruct full acceptance from consecutive projections."""
    active = channel(db, p)
    if active:
        # Count each field once when closed. Deferred fields are still pending.
        return [dict(accepted=len(h["accepted"]), rejected=len(h["rejected"]),
                     conflicts=len(set(h["conflicts"]) - set(h["deferred"]))) for h in active["history"]]
    results, prior = [], {}
    for row in db.execute("""SELECT kind,meta FROM events WHERE p=? AND t IS NULL
                          AND kind IN ('officeImport','officeRejected') ORDER BY id""", (p,)):
        data = json.loads(row["meta"])
        if "audit" in data:
            results.append({k: len(data["audit"][k]) for k in ("accepted", "rejected", "conflicts")})
        else:
            old = {i["id"]: i for i in prior.get("items", [])}
            count = sum(data[k] != prior.get(k) for k in HEADER_FIELDS)
            for item in data["items"]:
                prev = old.get(item["id"])
                count += sum(item[k] != prev[k] for k in ITEM_FIELDS) if prev else 1
            results.append(dict(accepted=count, rejected=0, conflicts=0))
        if row["kind"] == "officeImport":
            prior = data
    return results


def last_review(db, p, data, previous):
    if previous:
        require(all(data[k] == previous[k] for k in ("source", "scope")), CONFLICT, 409)
    else:
        # A rejection does not claim a scope or block a different source.
        for row in db.execute("SELECT meta FROM events WHERE kind='officeBinding' AND t IS NULL"):
            require(json.loads(row["meta"])["scope"] != data["scope"], CONFLICT, 409)
    for row in db.execute("""SELECT meta FROM events WHERE p=? AND t IS NULL
                          AND kind IN ('officeImport','officeRejected') ORDER BY id DESC""", (p,)):
        prior = json.loads(row["meta"])
        if all(data[k] == prior[k] for k in ("source", "scope")):
            return prior


def plan(db, project, data, previous):
    p = project["p"]
    old = {i["id"]: i for i in previous.get("items", [])}
    cards = {key: get_task(db, p, i["t"]) for key, i in old.items()}
    changes = []

    def add(key, field, before, after, local="", conflict=False):
        token = f"{key}.{field}" if key else field
        changes.append(dict(key=token, id=key, field=field, before=before, after=after,
                            local=local, conflict=conflict, selectable=field != "missing"))

    def details(item):
        return " · ".join(item[k] for k in ITEM_FIELDS)

    for field in HEADER_FIELDS:
        if previous.get(field) != data[field]:
            add("", field, previous.get(field, ""), data[field])
    for item in data["items"]:
        key = item["id"]
        if key not in old:
            add(key, "create", "", details(item))
            item.update(action="create", t="")
            continue
        prior = old[key]
        changed = data["build"] != previous["build"]
        for field in ITEM_FIELDS:
            if item[field] != prior[field]:
                local = cards[key].get(field, "")
                conflict = field == "title" and local not in (prior[field], item[field])
                add(key, field, prior[field], item[field], local, conflict)
                changed = True
        item.update(action="update" if changed else "unchanged", t=prior["t"])
    present = {i["id"] for i in data["items"]}
    for key, prior in old.items():
        if key not in present:
            add(key, "missing", details(prior), "", cards[key]["title"], True)

    require(changes, "Нет изменений Office / No Office changes", 409)
    versions = [(card["t"], card["rev"]) for card in cards.values()]
    last = db.execute("SELECT max(id) FROM events WHERE p=?", (p,)).fetchone()[0]
    preview = digest(json.dumps([SCHEMA, p, project["rev"], last, versions, previous.get("sha256"),
                                 data["sha256"], changes]))
    return dict(data, state="ready", changes=changes, preview=preview)


def project_changes(data, previous, accepted):
    """Merge only reviewed values. An absent record is never a delete operation."""
    projection = {k: data[k] for k in ("schema", "source", "scope", "revision", "checkedAt", "sha256", "preview")}
    for field in HEADER_FIELDS:
        projection[field] = data[field] if field in accepted else previous.get(field, "")
    items = {i["id"]: dict(i, action="unchanged") for i in previous.get("items", [])}
    for incoming in data["items"]:
        key = incoming["id"]
        if key not in items:
            if f"{key}.create" in accepted:
                items[key] = incoming
            continue
        target = items[key]
        if "build" in accepted:
            target["action"] = "update"
        for field in ITEM_FIELDS:
            if f"{key}.{field}" in accepted:
                target[field] = incoming[field]
                target["action"] = "update"
    proofs = {i["evidence"].split("@")[0] for i in items.values()}
    require(len(proofs) == len(items) <= 64,
            "Конфликт доказательств или лимит задач / Evidence conflict or task limit", 409)
    return dict(projection, state="applied", items=list(items.values()))


def save(db, project, data, previous, audit, label, *, bound=False):
    p = project["p"]
    if not previous and not bound:
        event(db, p, None, "officeBinding", f"Office · {data['source']} / {data['scope']}",
              dict(schema=SCHEMA, source=data["source"], scope=data["scope"]))
    for item in data["items"]:
        if item["action"] == "unchanged":
            continue
        if item["action"] == "create":
            require(project["allowed"], "Разрешите профиль для новых задач / Enable a profile", 409)
            fields = dict(title=item["title"], profile=project["allowed"][0],
                          role="Review", model="manual", status=STATES[0])
            item["t"] = create_task(db, p, fields)["t"]
        else:
            card = get_task(db, p, item["t"])
            current = job(db, p, card["t"], card["run"])
            require(not current or current["state"] not in BUSY,
                    "Сначала сверьте запуск / Reconcile active job first", 409)
            # Invalidate pending handoff replies without rewriting any owner-managed fields.
            db.execute("UPDATE tasks SET rev=rev+1 WHERE p=? AND t=?", (p, item["t"]))
        ref = {k: data[k] for k in ("source", "scope", "revision", "build")}
        ref.update({k: item[k] for k in sorted(FIELDS)})
        event(db, p, item["t"], "officeStatus", f"{label} · {item['id']} · {item['status']}", ref)
    event(db, p, None, "officeImport", label, dict(data, audit=audit))
    return summary(db, p)


CHANNEL_SCHEMA = "atlas-office-read/1"
CHANNELS = {"office-a": ("demo-scope-a", (1, 3, 5)), "office-b": ("demo-scope-b", (2, 4))}
CHOICES = ("accepted", "rejected", "deferred")
CHANNEL_SESSION = secrets.token_hex(16)  # A restart requires a fresh preview, not fresh decisions.
BAD_CONFIG = "Нужны настройки примера для этого проекта / Use the sample settings for this project"
QUEUE_ONLY = "Используйте очередь этого проекта / Use this project's review queue"


def check_pair(m):
    require(type(m) is dict and type(m.get("source")) is str and m["source"] in CHANNELS, BAD_CONFIG)
    scope, slots = CHANNELS[m["source"]]
    require(m.get("scope") == scope, BAD_CONFIG)
    return slots


def partition(d):
    choices = {}
    seen = set()
    for key in CHOICES:
        values = d.get(key)
        require(type(values) is list and len(values) <= 12 and all(type(v) is str for v in values), INVALID)
        require(not seen.intersection(values) and len(set(values)) == len(values), INVALID)
        choices[key] = sorted(values)
        seen.update(values)
    require(seen, INVALID)
    return choices, seen


def validate_channel_event(kind, m, p):
    """Strict metadata validation also used for a portable project or restored backup."""
    slots = check_pair(m)
    if kind == "officeConfig":
        require(m == dict(schema=CHANNEL_SCHEMA, mode="read-only", project=p,
                          source=m["source"], scope=m["scope"]), BAD_CONFIG)
        return
    require(kind == "officeQueue" and m.keys() == {"source", "scope", "revision", "sha256",
            "preview", "conflicts", *CHOICES}, INVALID)
    r = m["revision"]
    require(type(r) is int and 1 <= r <= len(slots) and matches("[0-9a-f]{64}", m["preview"]), INVALID)
    raw = sample(slots[r - 1])
    require(m["sha256"] == digest(raw), INVALID)
    _, keys = partition(m)
    valid = set(HEADER_FIELDS)
    for item in json.loads(raw)["items"]:
        valid.update(item["id"] + "." + k for k in (*ITEM_FIELDS, "create"))
    if r == 3:
        valid.add("TASK-102.missing")
    conflicts = m["conflicts"]
    require(keys <= valid and "TASK-102.missing" not in m["accepted"]
            and type(conflicts) is list and all(type(v) is str for v in conflicts)
            and len(conflicts) == len(set(conflicts)) and set(conflicts) <= keys, INVALID)


def channel(db, p):
    """Rebuild the cursor from project events. Each decision closes only its own rows."""
    config, history = None, []
    for row in db.execute("""SELECT kind,at,meta FROM events WHERE p=? AND t IS NULL
                         AND kind IN ('officeConfig','officeQueue') ORDER BY id""", (p,)):
        m = json.loads(row["meta"])
        if row["kind"] == "officeConfig":
            config = m
            continue
        if not history or history[-1]["revision"] != m["revision"]:
            history.append(dict(revision=m["revision"], accepted=[], rejected=[], conflicts=[]))
        group = history[-1]
        group.update(at=row["at"], deferred=m["deferred"])
        for k in ("accepted", "rejected"):
            group[k].extend(m[k])
        group["conflicts"] = sorted(set(group["conflicts"]) | set(m["conflicts"]))
    if config is None:
        return None
    total = len(check_pair(config))
    rev = history[-1]["revision"] if history else 0
    pending = history and history[-1]["deferred"]
    return dict(config=config, history=history, total=total,
                next=rev if pending else rev + 1 if rev < total else None)


def configure(db, project, d, current):
    p, raw = project["p"], d["raw"]
    try:
        require(type(raw) is str and 0 < len(raw.encode("utf8")) <= 2048, BAD_CONFIG)
        config = json.loads(raw, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise Problem(BAD_CONFIG) from None
    validate_channel_event("officeConfig", config, p)
    slots = check_pair(config)
    if current:
        require(current["config"] == config, CONFLICT, 409)
        return dict(state="duplicate")
    require(not db.execute("""SELECT 1 FROM events WHERE p=? AND t IS NULL AND kind IN
            ('officeBinding','officeImport','officeRejected')""", (p,)).fetchone(),
            "Нужен проект без прежних сверок Office / Use a project without earlier Office reviews", 409)
    # Enforce global scope uniqueness without disclosing the owning project's identity.
    last_review(db, p, config, {})
    last = db.execute("SELECT max(id) FROM events WHERE p=?", (p,)).fetchone()[0]
    preview = digest(json.dumps([CHANNEL_SESSION, p, project["rev"], last, raw]))
    if d["op"] == "officeConfigPreview":
        return dict(state="ready", config=config, total=len(slots), sha256=digest(raw), preview=preview)
    require(d["preview"] == preview, STALE, 409)
    label = f"Office · {config['source']} / {config['scope']}"
    event(db, p, None, "officeBinding", label, dict(schema=SCHEMA, source=config["source"], scope=config["scope"]))
    event(db, p, None, "officeConfig", label + " · read-only", config)
    return dict(state="configured")


def review_channel(db, project, d, current):
    """Read a bounded built-in sequence. No raw snapshot or URL is accepted here."""
    p, r = project["p"], d["revision"]
    require(current and type(r) is int and 1 <= r <= current["total"], INVALID)
    config, history = current["config"], current["history"]
    raw = sample(check_pair(config)[r - 1])
    data = parse(raw, digest(raw))
    deciding = d["op"] == "officeDecide"
    if deciding:
        choice, keys = partition(d)
        # Replaying an exact committed request is safe even after a restart.
        for row in db.execute("SELECT meta FROM events WHERE p=? AND t IS NULL AND kind='officeQueue'", (p,)):
            earlier = json.loads(row["meta"])
            if earlier["preview"] == d["preview"]:
                require(earlier["revision"] == r and all(earlier[k] == choice[k] for k in CHOICES), STALE, 409)
                return dict(state="duplicate")
    if any(h["revision"] == r and not h["deferred"] for h in history):
        require(not deciding, STALE, 409)
        return dict(state="duplicate")
    require(r == current["next"], "Сначала завершите текущую сверку / Finish the current review first", 409)
    previous = summary(db, p) or {}
    planned = plan(db, project, data, previous)
    pending = history[-1]["deferred"] if history and history[-1]["revision"] == r else []
    if pending:
        planned["changes"] = [c for c in planned["changes"] if c["key"] in pending]
        require({c["key"] for c in planned["changes"]} == set(pending), STALE, 409)
    planned["preview"] = digest(json.dumps([CHANNEL_SESSION, config, planned["preview"], pending]))
    if not deciding:
        return planned
    require(d["preview"] == planned["preview"], STALE, 409)
    changes = planned["changes"]
    accepted = set(choice["accepted"])
    require(keys == {c["key"] for c in changes}
            and accepted <= {c["key"] for c in changes if c["selectable"]}, INVALID)
    if pending and not accepted and not choice["rejected"]:
        return dict(state="duplicate")  # Deferring the same remaining set changes nothing.
    label = f"Office · {data['source']} / {data['scope']} · r{r}"
    conflicts = [c["key"] for c in changes if c["conflict"]]
    meta = {k: planned[k] for k in ("source", "scope", "revision", "sha256", "preview")}
    meta.update(choice, conflicts=conflicts)
    validate_channel_event("officeQueue", meta, p)
    if accepted:
        audit = dict(raw=raw, initial=False, conflicts=conflicts, **choice)
        projection = project_changes(planned, previous, accepted)
        save(db, project, projection, previous, audit, label, bound=True)
    event(db, p, None, "officeQueue", label, meta)
    return dict(state="deferred" if choice["deferred"] else "applied")


def channel_request(db, project, d, current):
    configuring = d["op"] in ("officeConfigPreview", "officeConfigApply")
    fields = {"op", "p", "raw" if configuring else "revision"}
    if d["op"] in ("officeConfigApply", "officeDecide"):
        fields.update(("confirmed", "preview"))
        require(db.in_transaction and d.get("confirmed") is True
                and matches("[0-9a-f]{64}", d.get("preview")), STALE, 409)
    if d["op"] == "officeDecide":
        fields.update(CHOICES)
    require(d.keys() == fields and d["p"] == project["p"], INVALID)
    return (configure if configuring else review_channel)(db, project, d, current)


def handle(db, project, d):
    """Called after owner + project ACL checks. Apply runs inside BEGIN IMMEDIATE."""
    require(not project["archived"], "Проект в архиве / Archived project", 409)
    current = channel(db, project["p"])
    if d.get("op") in ("officeConfigPreview", "officeConfigApply", "officeRead", "officeDecide"):
        return channel_request(db, project, d, current)
    require(not current, QUEUE_ONLY, 409)
    apply = d.get("op") == "officeApply"
    fields = {"op", "p", "raw", "sha256"}
    selected = None
    if apply:
        fields.update(("confirmed", "preview"))
        require(d.get("confirmed") is True and matches("[0-9a-f]{64}", d.get("preview")), STALE, 409)
        require(db.in_transaction, "Office requires a write transaction", 409)
        if "accepted" in d:
            fields.add("accepted")
            keys = d["accepted"]
            require(type(keys) is list and len(keys) <= 194 and all(type(k) is str for k in keys)
                    and len(keys) == len(set(keys)), INVALID)
            selected = set(keys)
    p = project["p"]
    require(d.get("op") in ("officePreview", "officeApply") and d.keys() == fields and d["p"] == p, INVALID)
    data = parse(d["raw"], d["sha256"])
    previous = summary(db, p) or {}
    prior = last_review(db, p, data, previous)
    if prior and data["sha256"] == prior["sha256"]:
        audit = prior.get("audit")
        if apply:
            require(d["preview"] == prior["preview"], STALE, 409)
            if audit:
                require((selected is None and audit["initial"] and not audit["rejected"])
                        or selected == set(audit["accepted"]), REVISION, 409)
        result = previous if previous.get("sha256") == data["sha256"] else data
        ids = {i["id"]: i["t"] for i in previous.get("items", [])}
        return dict(result, state="duplicate", preview=prior["preview"], changes=[],
                    items=[dict(i, action="unchanged", t=ids.get(i["id"], "")) for i in result["items"]])
    if prior:
        require(data["revision"] > prior["revision"] and data["checkedAt"] >= prior["checkedAt"], REVISION, 409)
    planned = plan(db, project, data, previous)
    if not apply:
        return planned
    require(d["preview"] == planned["preview"], STALE, 409)
    changes = planned["changes"]
    choices = {c["key"] for c in changes if c["selectable"]}
    if selected is None:
        require(not previous and not prior, "Выберите изменения / Select Office changes", 409)
        selected = choices  # Compatibility with a 0.4 client confirming its first snapshot.
    require(selected <= choices, INVALID)
    audit = dict(raw=d["raw"], initial=not previous and not prior, accepted=sorted(selected),
                 rejected=[c["key"] for c in changes if c["key"] not in selected],
                 conflicts=[c["key"] for c in changes if c["conflict"]])
    label = f"Office · {data['source']} / {data['scope']} · r{data['revision']}"
    if not selected:
        meta = {k: planned[k] for k in ("schema", "source", "scope", "revision", "checkedAt", "sha256", "preview")}
        event(db, p, None, "officeRejected", label + " · Отклонено / Rejected", dict(meta, audit=audit))
        return dict(planned, state="rejected")
    projection = project_changes(planned, previous, selected)
    return save(db, project, projection, previous, audit, label)
