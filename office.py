"""Offline, owner-reviewed technical snapshots. No external transport or writeback."""
import hashlib
import json
import re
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


def sample(index):
    require(type(index) is int and index in (1, 2))
    suffix = "a" if index == 1 else "b"
    checks = [("Verify backup", "queued"), ("Review deployment", "blocked")] if index == 1 else [
        ("Check export", "review")]
    items = []
    for n, (title, status) in enumerate(checks, 101):
        proof = digest(f"synthetic {suffix} TEST-{n}\n")
        items.append(dict(id=f"TASK-{n}", title=title, status=status, evidence=f"TEST-{n}@{proof}"))
    data = dict(schema=SCHEMA, source="office-" + suffix, scope="demo-scope-" + suffix,
                revision=1, build=f"1.{index}.0", health="degraded" if index == 1 else "ready",
                checkedAt="2026-01-01T12:00:00Z", items=items)
    return json.dumps(data, indent=2)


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
    require(type(items) is list and len(items) <= 64, INVALID)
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


def summary(db, p):
    row = db.execute("""SELECT at,meta FROM events WHERE p=? AND t IS NULL AND kind='officeImport'
                        ORDER BY id DESC LIMIT 1""", (p,)).fetchone()
    return dict(json.loads(row["meta"]), at=row["at"]) if row else None


def reference(db, p, t):
    """The most recent observation that changed this card's technical projection."""
    row = db.execute("""SELECT meta FROM events WHERE p=? AND t=? AND kind='officeStatus'
                        ORDER BY id DESC LIMIT 1""", (p, t)).fetchone()
    return json.loads(row["meta"]) if row else None


def plan(db, project, data, previous):
    p = project["p"]
    old = {}
    if previous:
        require(all(data[k] == previous[k] for k in ("source", "scope")), CONFLICT, 409)
        require(data["revision"] > previous["revision"] and data["checkedAt"] >= previous["checkedAt"],
                "Конфликт версии Office / Office revision conflict", 409)
        old = {i["id"]: i for i in previous["items"]}
        require(old.keys() <= {i["id"] for i in data["items"]},
                "Нужен полный набор ID Office / Missing previously bound IDs", 409)
    else:
        # A scope alias is unique across this installation, even under a different source name.
        for row in db.execute("SELECT meta FROM events WHERE kind='officeBinding' AND t IS NULL"):
            require(json.loads(row["meta"])["scope"] != data["scope"], CONFLICT, 409)

    versions = []
    for item in data["items"]:
        prior = old.get(item["id"])
        if not prior:
            require(project["allowed"], "Разрешите профиль для новых задач / Enable a profile", 409)
            item.update(action="create", t="")
            continue
        card = get_task(db, p, prior["t"])
        versions.append([card["t"], card["rev"]])
        changed = data["build"] != previous["build"] or any(item[k] != prior[k] for k in FIELDS)
        if changed:
            current = job(db, p, card["t"], card["run"])
            require(not current or current["state"] not in BUSY,
                    "Сначала сверьте запуск / Reconcile active job first", 409)
        item.update(action="update" if changed else "unchanged", t=card["t"])
    last = db.execute("SELECT max(id) FROM events WHERE p=?", (p,)).fetchone()[0]
    return digest(json.dumps([SCHEMA, p, project["rev"], last, versions, data["sha256"]]))


def handle(db, project, d):
    """Called after owner + project ACL checks. Apply runs inside BEGIN IMMEDIATE."""
    apply = d.get("op") == "officeApply"
    fields = {"op", "p", "raw", "sha256"}
    if apply:
        fields.update(("confirmed", "preview"))
        require(d.get("confirmed") is True and matches("[0-9a-f]{64}", d.get("preview")), STALE, 409)
        require(db.in_transaction, "Office requires a write transaction", 409)
    p = project["p"]
    require(d.get("op") in ("officePreview", "officeApply") and d.keys() == fields and d["p"] == p, INVALID)
    require(not project["archived"], "Проект в архиве / Archived project", 409)
    data = parse(d["raw"], d["sha256"])
    previous = summary(db, p)
    if previous and data["sha256"] == previous["sha256"]:
        return dict(previous, state="duplicate", items=[dict(i, action="unchanged") for i in previous["items"]])
    preview = plan(db, project, data, previous)
    if not apply:
        return dict(data, state="ready", preview=preview)
    require(d["preview"] == preview, STALE, 409)
    source, scope = data["source"], data["scope"]
    if not previous:
        event(db, p, None, "officeBinding", f"Office · {source} / {scope}",
              dict(schema=SCHEMA, source=source, scope=scope))
    label = f"Office · {source} / {scope} · r{data['revision']}"
    for item in data["items"]:
        if item["action"] == "unchanged":
            continue
        if item["action"] == "create":
            # No provider invocation, evidence, aliases or source IDs in the model-facing brief.
            fields = dict(title=item["title"], profile=project["allowed"][0],
                          role="Review", model="manual", status=STATES[0])
            item["t"] = create_task(db, p, fields)["t"]
        else:
            # Invalidate pending handoff replies without rewriting any owner-managed fields.
            db.execute("UPDATE tasks SET rev=rev+1 WHERE p=? AND t=?", (p, item["t"]))
        ref = {k: data[k] for k in ("source", "scope", "revision", "build")}
        ref.update({k: item[k] for k in sorted(FIELDS)})
        event(db, p, item["t"], "officeStatus", f"{label} · {item['id']} · {item['status']}", ref)
    event(db, p, None, "officeImport", label, dict(data, state="applied", preview=preview))
    return summary(db, p)
