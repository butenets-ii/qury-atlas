# Office metadata v1 · предложение / proposal

Два независимых будущих источника получают условные имена `office-a` и `office-b`. Для каждого нужны отдельный список разрешённых проектов, собственные права чтения, локальная привязка к проекту и отдельная конфигурация. Обе интеграции выключены. Этот документ не создаёт маршрутов и не подключает сервисы.

Each Office remains the authority for its business records. Atlas owns assignments, evidence, decisions and handoffs. The first proposed interface is a read-only health summary for one authorized project per request. It cannot create, edit or enumerate business records. Future record binding is a separate [approval process](ADAPTERS.md).

```json
{
  "schema": "atlas-office-meta/1",
  "source": "office-a",
  "scope": "demo-scope-a",
  "revision": 17,
  "build": "1.2.3",
  "health": "ready",
  "checkedAt": "2026-01-01T12:00:00Z"
}
```

- `source` is exactly `office-a` or `office-b`. A server-side mapping selects one source and one opaque, local alias per authorized project. Never accept a destination URL or target identity from a form. Reject mismatched aliases and sources.
- `scope` matches `[a-z0-9-]{8,48}`. `revision` is a nonnegative integer that increases on change. `build` has three decimal parts of at most six digits. `health` is `ready`, `degraded` or `unavailable`. `checkedAt` is a UTC timestamp in the shown format. Reject extra or duplicate fields, invalid UTF-8 and payloads over 1 KiB.
- Use one approved HTTPS endpoint per source, distinct project-scoped read permissions, no redirects, a 3 s timeout and explicit refresh. Reject older revisions or different payloads at the same revision. On failure retain the last verified observation and mark stale. Log only scope, timestamp, revision and status. No retries, uploads or writeback.
- Exclude names, URLs, addresses, personal identifiers, record counts, clinical or financial fields, free text, secrets, error bodies and file contents. Do not include this metadata in prompts, handoff packets or public fixtures.

Приёмка на синтетике требует отказа при подмене источника или области, неизвестном поле, устаревшей ревизии и повторе с несовпадающими данными. При тайм-ауте видно время последней успешной сверки. Права на реальные подключения и запись согласуются отдельно.
