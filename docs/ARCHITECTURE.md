# Qury Atlas 0.4.0 · architecture / карта

```text
Browser   web/           hash routes, forms, project map, two UI languages
    │     JSON POST      one origin, HttpOnly session
atlas.py                 HTTP, access boundary, CLI, instance lock
    │
storage.py ─── SQLite    projects + grants → tasks → runs, history, snapshots
    │                    attachments (BLOB), jobs, global pause
execution.py             explicit approval → reservation → one submission
    │
adapters.py              disabled / local test / optional OpenAI Responses
```

## Invariants

1. One owner and one writing server per state directory. Each request resolves its actor from the session. Every project read checks grants. Every task and attachment lookup includes the project. A test-only restricted reader demonstrates isolation. There is no public account creation or permission editor.
2. The server owns IDs and revision numbers. A mutation includes both revision and assignment number. A stale writer gets a conflict. Parent and dependency references cannot cross projects or form cycles. Archived work remains readable. Changes are blocked until unarchived.
3. A handoff stores the outgoing snapshot including the new brief, closes the current assignment, creates the next assignment and records the change inside a single SQLite transaction. A partial unique index permits one open assignment per task. Triggers reject edits or deletion of history and snapshots. These are application safeguards. A file administrator could still modify the database.
4. A job is unique by project, task and assignment. Before the worker starts, the server checks the model and profile, project and global pauses, dependencies and conservative reservation. Each job needs a fresh explicit approval. A second request cannot resubmit it. Workers do not have shell or file tools. The web server and adapters are trusted code in one process.
5. Cancellations interrupt local waiting. An ambiguous charge holds the reservation until the owner reconciles it. On restart, interrupted jobs become unknown and execution pauses. A failed persistence attempt never repeats a model call. No new calls are automatically scheduled.
6. Files remain in the scoped database. Brief ZIPs contain an assignment and JSON. The owner-only [packet workflow](HANDOFF.md) in handoff.py freezes a snapshot, decision states, selected attachment references and the expected reply revision in a single transaction. Its separate ZIP includes a reply template and selected file contents. Project ZIPs contain project records, event history and binary artifacts keyed by generated IDs. The mapping to original names and hashes is in each card. Database backups include file contents but exclude connection keys, browser sessions and deployment configuration.
7. Schema 1 receives a validated backup before migration to schema 2. Restoring a trusted backup requires an empty directory. SQLite schema, integrity, foreign keys and attachment hashes are checked. External execution is paused after restore.

## Deployment boundary

The [manual pilot](PILOT.md) uses the same code with loopback binding, an origin marker and a separate service identity. No privileged container interface or Office connection is needed. [Office metadata](OFFICE.md) enters through a bounded, owner-approved JSON import. Project bindings and projections use immutable events. An import never calls the source or dispatches an agent. The private operations.sqlite3 sidecar tracks maintenance without putting storage paths or host diagnostics into project history. It is disposable and excluded from database backups.

## Почему такое устройство

Python и SQLite позволяют начать с одного процесса без установки пакетов. Транзакция связывает смену исполнителя, контрольный снимок и журнал. Браузер можно закрыть после записи. Привязка задачи к проекту проверяется сервером. Каждому проекту соответствует своя политика подключения и свой ключ. Физически это одна база доверенного владельца. Для недоверенных пользователей и кодовых исполнителей нужна отдельная изоляция.

Приложение не читает файлы по ссылкам. Материал добавляется явной загрузкой и выдаётся как данные. Система хранит поля решений и последнее заключение. Старые сведения остаются в истории. При смене провайдера переносится только проверенная сводка.

[Contract](ADAPTERS.md) · [Operations](DEPLOYMENT.md) · [Recovery](BACKUP-RESTORE.md) · [Security boundary](../SECURITY.md)
