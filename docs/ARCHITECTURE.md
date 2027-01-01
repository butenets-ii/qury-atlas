# Qury Atlas 1.4.0 · architecture / карта

```text
Browser   web/           hash routes, forms, project map, two UI languages
    │     JSON POST      one origin, HttpOnly session
atlas.py                 HTTP, access boundary, CLI, instance lock
    │
storage.py ─── SQLite    projects + grants → tasks → runs, history, snapshots
    │                    attachments (BLOB), jobs, global pause, reviews
    ├── owner_requests.py   scoped requests → owner review → recorded outcome
    ├── project_changes.py   scoped feed from task and Office events
    ├── office.py        review → selected projection + immutable source audit
    ├── project_transfer.py + transfer_validation.py   portable ZIP → preview → paused project
    ├── handoff.py       frozen packet + checked reply
    ├── reply_merge.py   snapshot + reply + current card → field review
    └── calendar_export.py   single-project preview → confirmed ICS file
recovery.py              backup → private test restore → optional paused copy
permits.py               one-use approval → cancellable queue → model_routes.py (local checks)
local_model.py           in-process action selection → source quote or abstention
generation.py            offline capabilities JSON → synthetic contract check → task history
qwen_atlas.py            Windows console only → optional local Qwen via Docker Desktop
execution.py             explicit approval → reservation → one submission
    │
adapters.py              disabled / local test / optional OpenAI Responses
```

## Invariants

1. One owner and one writing server per state directory. Each request resolves its actor from the session. Every project read checks grants. Every task and attachment lookup includes the project. An existing reader grant also permits the reader to mark their own project changes as read. There is no public account creation or permission editor.
2. The server owns IDs and revision numbers. Card edits include both revision and assignment number. A stale writer gets a conflict. Parent and dependency references cannot cross projects or form cycles. Archived cards remain readable. Editing a card requires unarchiving it first.
3. A handoff stores the outgoing snapshot including the new brief, closes the current assignment, creates the next assignment and records the change inside a single SQLite transaction. A partial unique index permits one open assignment per task. Triggers reject edits or deletion of history and snapshots. These are application safeguards. A file administrator could still modify the database.
4. A job is unique by project, task and assignment. Before a provider worker starts, the server checks the model and profile, project and global pauses, dependencies and conservative reservation. Each job needs a fresh explicit approval. A second request cannot resubmit it. Workers do not have shell or file tools. The web server and adapters are trusted code in one process.
5. For provider calls, cancellation interrupts local waiting. An ambiguous charge holds the reservation until the owner reconciles it. On restart, interrupted provider jobs become unknown and execution pauses. A failed persistence attempt never repeats a model call. No new calls are automatically scheduled.
6. Files remain in the scoped database. Brief ZIPs contain an assignment and JSON. The owner-only [packet workflow](HANDOFF.md) in handoff.py freezes a snapshot, decision states, selected attachment references and the expected reply revision in a single transaction. Its separate ZIP includes a reply template and selected file contents. Project ZIPs contain project records, event history and binary artifacts keyed by generated IDs. The mapping to original names and hashes is in each card. Database backups include file contents but exclude connection keys, browser sessions and deployment configuration.
7. New databases start at schema 3. On startup `storage.initialize()` validates an existing schema 1 or 2 database and saves a verified copy in its data directory before migration. Schema 1 first runs `UPGRADE`. Both paths run `UPGRADE3` to add the read markers. Restore checks schema, integrity, foreign keys, attachment hashes and the project of each marker. It requires an empty target and leaves external execution paused. Version 1.4.0 retains schema 3. For rollback, use 1.3.0 with its full pre-upgrade backup and a separate empty data directory.

## First run and one assignment between two instances

A [new installation](START.md) opens an empty workspace by default. **Create project and task** is one form. **Load example** adds the two fictional projects only to an empty database. To preload examples, set `ATLAS_SAMPLE=en`, `ATLAS_SAMPLE=ru` or `ATLAS_EMPTY=0` before creating the database. `ATLAS_EMPTY=1` forces an empty start. These initialization choices leave existing records intact.

Keep one primary Atlas for each project. Instance A creates a [handoff packet](HANDOFF.md) from the original card. **Open assignment** on instance B sends the private ZIP to B for in-memory validation. The limit is 10 MiB. The recipient checks the decisions and files and enters a source and reply text, optionally suggesting a next step and due date. **Download reply** generates JSON for [field review](MERGE.md) in A. The recipient needs no local project, access grant on A or JSON editor. Both files need a trusted channel. Source text alone cannot authenticate a reviewer.

The two instances exchange files manually. Transferring an entire project is a separate operation. Neither path synchronizes edits. Project transfer and automated restore rehearsal each support up to **500 tasks per project including archived tasks**. Exceeding that limit cannot cause Atlas to remove an existing task.

## Generation adapter contract

[Generation](GENERATION.md#english) keeps offline JSON inspection and the synthetic contract check separate from optional Qwen inference. Only the owner's Windows console launcher connects to a local Docker Desktop engine. A browser cannot configure the runtime. On a manual assignment the owner reviews the exact input and approves once within 90 seconds. The queue waits five seconds before dispatch. Source and response stay in history. The working result stays unchanged. The pilot and `ATLAS_DISABLE_LOCAL=1` block runs. The action finder has its own policy.

## Local action finder

The [local model](LOCAL-MODEL.md) `atlas-action-v1` runs on the CPU inside the Atlas process. It scores lines from `facts`, `summary` and `next` without network access, returning a verbatim quote with a field reference or abstaining. The owner reviews one request on a manual task. The project limit counts successful requests, from 0 by default to 1,000. After approval the owner has five seconds to cancel.

The task and its history retain text and a snapshot. No decision or next step is overwritten. A project transfer omits the limit. `ATLAS_DISABLE_LOCAL=1` disables the adapter. An unset variable or `0` permits it subject to the usual checks. The `--pilot` service always blocks execution.

## Local test runners

For a manual assignment, `permits.py` handles owner approval and the queue. `model_routes.py` supplies the two local functions. Both are off by default and unavailable under `--pilot`. The task profile and selected check must be allowed for the project. A [preview](RUNS.md) shows the exact content for up to 90 seconds. A single approval places the run in a 20-second cancellation window. No network calls, model inference or autonomous retries occur.

The two checks share the project's 0–10,000 practice-unit limit. `fixture-a` uses 1 unit and `fixture-b` uses 2. Cancellation or interruption before completion releases the reservation but keeps the run number and used assignment. A new session cannot reuse it. A fresh handoff and approval are required. Transfers retain the job history used for accounting and reset permissions. Restored execution stays paused.

An [additional external runtime](PROVIDERS.md) requires isolation, peer verification, a separate resource budget and fresh authorization to change runtimes. An uncertain external submission retains its reservation until reconciliation. Live Office sources and external models require a separate connection and validation.

## Local startup

On a desktop, `--open` passes a single-use owner link to the browser. On [headless Linux](START.md), keep `--serve` running and use `--issue` in another terminal on the same machine with the same settings. Both workflows use loopback by default. The Linux restart fix allows a fresh bind after the previous listener stops even while TCP connections remain in `TIME_WAIT`. An occupied port still blocks startup.

## Test restore and prepare rollback

From **Atlas status**, the owner selects a panel-created backup for [Test restore](RECOVERY.md). `recovery.py` uses a private temporary copy without starting a listener or connecting to external services. The exercise leaves the production database and selected backup untouched. Separate trusted files can be checked locally with `python -B recovery.py check FILE --sha256 HEX` using an independently recorded digest.

The report covers SHA-256, SQLite integrity, tasks, relationships, assignments, history, decisions and attachments. Counts for the live database and backup help estimate the effect of a rollback. They cannot establish that the content is identical.

**Prepare rollback** requires separate confirmation. If the live database has changed, the owner must repeat the rehearsal. Preparation repeats validation and produces a paused copy under `ATLAS_DATA/rollback-ready/atlas.sqlite3`. Atlas never replaces the active database during this procedure. Returning to an older software version requires its matching code and pre-upgrade backup.

## Transfer one project

The owner reviews the project contents and explicitly confirms [a portable ZIP](TRANSFER.md). `project_transfer.py` and `transfer_validation.py` handle the transfer and validate project scope, identifiers and integrity. Uploaded file bytes travel with the project. A link remains a reference. Provider configuration, credentials, access grants and browser sessions stay outside the transfer. A user may still have put sensitive material into a field or file. Keep the archive private.

Import starts with a preview. Compare the SHA-256 with the value from a trusted source. The digest identifies content but cannot authenticate the sender. Atlas accepts a new project only. An exact replay adds no copy. Different data under the same project ID or conflicting identifiers block the import. No existing project is merged or replaced.

Before insertion, Atlas backs up the destination database. One SQLite transaction adds the project in a paused state. The database stays at schema 3. For rollback, [restore the backup](BACKUP-RESTORE.md) into an empty, separate data directory and check it before switching over. The backup covers the entire destination workspace. Later edits in other projects remain only in the newer database.

## Review a packet reply

[Reply review](MERGE.md) starts from the recorded snapshot of the selected project, task and packet. `reply_merge.py` compares it with the returned proposal and the owner's current card. The reply's `text` is the result row. New templates also allow an optional `changes` object. Only `title`, `due`, `priority`, `goal`, `criteria`, `summary`, `questions` and `next` are eligible for that object. Unknown fields and protected data cannot be written. Older plain replies retain their original protocol.

The owner can keep the current value, accept a proposal or defer each row separately. Overwriting a conflict requires explicit consent. Version, assignment, decisions and evidence stay under their existing controls. A context change invalidates previous approvals. A reply cannot authorize execution.

Append-only events in schema 3 preserve review choices and deferred work across restarts. Replaying the exact same review creates no duplicate. The task, task map, requests queue and changes feed provide routes back to a deferred review. The owner can undo the last merge while its context remains unchanged. Undo leaves the packet closed and cannot restore an old approval.

## Owner decisions

The [owner queue](REQUESTS.md) at `#requests` brings requests from the owner's task cards into one searchable view. The active profile identifies the assignment. The owner enters the request manually or imports an offline form. Both are human-mediated. The form provides no login, verified authorship or additional project grant.

`owner_requests.py` tracks the proposal and its answers through append-only task events in schema 3. Each request binds the question, options, reasoning, consequences, evidence and scope to the original task context, including version, revision and assignment. The server checks the context and latest state inside the write transaction. A second answer cannot apply a choice again. Clarification, revision and withdrawal remain in history. A changed context requires a fresh review even if the displayed version string stays the same.

The map separates work requiring the owner from steps that can proceed independently. The [changes feed](CHANGES.md) lets the user track request activity. A read marker has no effect on a request. An accepted choice records a decision in Atlas. It grants no access to external systems and cannot authorize a job, reserve funds or change the assignment.

## Project changes and read markers

1. The `changes` operation uses the session identity and its project grants. It returns project-level counts and the last read time. Only the selected project includes event rows. The browser shows them in [What's changed](CHANGES.md) at `#changes`.
2. `project_changes.feed()` walks relevant events by increasing ID. Earlier rows supply context for previous dates, assignments and priorities. A decision may be current, earlier, superseded or out of date for the task version. The feed includes structured fields and attachment or Office activity. Message bodies, decision text, file names and raw Office input stay out of the feed.
3. The response contains at most the first 50 unread rows and a receipt for their range. Opening the view does not write to SQLite. Filtering is local. The interface requires the full unfiltered batch for **Mark as read**.
4. `markChanges` rechecks the project grant and the confirmation. The receipt binds the session actor, project, previous marker and last event displayed. The server checks the receipt against a process-local key and verifies the event belongs to that project. It advances the marker in a write transaction. A repeat of an already applied receipt within the same process returns `duplicate`. A stale starting position requires a refresh. Entries above the displayed range remain unread.
5. SQLite stores one `reviews(actor, p, through, at)` row per user and project after the first acknowledgement. A foreign key ties it to the grant. Removing that grant removes its marker. The task, event log and other users' markers are unchanged. Committed markers survive restarts and database backups. After a restart, reopen unfinished batches for a fresh receipt.

## Weekly view and scheduling

The browser builds [the weekly view](../tests/preview-week.png) at `#plan` from authorized, unarchived projects and tasks. A deadline is a calendar date (`YYYY-MM-DD`) on the task. The initial seven-day window uses today on the device plus six days. Moving the window, selecting a day and filtering change the displayed set. Results are grouped by project. Today's focus highlights decisions, deadlines, tasks without known blockers and dependencies that prevent progress. A task due today and an unfinished dependency can appear in both attention and waiting groups. These local suggestions create no scheduled jobs.

Blocked work includes tasks with unfinished prerequisites. A parent controls hierarchy. An **Under review** status belongs to a task. The **For review** filter includes active tasks in that state as well as active tasks flagged for a version check. The ordinary decision warning compares the latest decision's nonempty version with the current card version. That warning alone cannot supersede a decision. Owner requests have an additional context check.

Quick edits submit the date and priority (`high`, `normal`, `low`) under the same write checks as full card edits. An edit event stores previous and changed schedule values. Existing assignment records retain the profile and role for each run. Cards from previous releases default to normal priority.

## Local calendar file

`calendar_export.py` accepts a selection of 1–100 distinct active, dated tasks from one authorized project. The UI offers tasks in the filtered results. The server checks project access, task membership, dates and revisions. Preview binds the project revision, ordered task selection, language, fields and rendered events. A confirmed export repeats validation before creating the file. A stale preview requires a new review.

| Property | Stored or derived value |
| --- | --- |
| `DTSTART` | An all-day `DATE` on the deadline. No time zone conversion. |
| `SUMMARY` | A neutral label by default. Task title, project name, profile and priority are opt-in. |
| `UID` | A random UUID generated for the task's first confirmed export and retained in the project's task events. |
| `SEQUENCE` | Starts at zero. A changed exported date or rendered summary increments it. |
| `DTSTAMP` | UTC stamp for that exported revision. An unchanged repeat reuses the previous stamp and sequence. |

The append-only `calendar` event holds export state in the SQLite journal. It follows the database through backup and restore. A rollback also rewinds this state. An imported calendar remains outside Atlas. Clients handle repeated imports differently. See [calendar details](CALENDAR.md).

## Office review

The [read-only configuration](OFFICE.md) contains no addresses or secrets. The queue lets the owner filter proposed changes and confirm a selection. No write is sent to the source.

`office.py` compares validated input with the last accepted project summary. Apply rechecks the preview fingerprint and selected keys in a write transaction. The first accepted row binds the scope. A rejected first offer keeps it free. The exact input and selection remain in private history. Accepted values update only the Office projection. A missing item preserves its card. Changed technical references advance linked task revisions so an old reply cannot overwrite newer work.

The owner can download an `atlas-office-receipt/1` JSON summary. Only the format, number of reviews and counts of accepted, rejected and conflicting rows leave this route. The full project archive and backups retain raw inputs.

## Deployment boundary

The [manual pilot](PILOT.md) uses the same code with loopback binding, an origin marker and a separate service identity. No privileged container interface or Office connection is needed. [Office metadata](OFFICE.md) enters through a bounded, owner-approved JSON import. Project bindings and projections use immutable events. An import never calls the source or dispatches an agent. The private operations.sqlite3 sidecar tracks maintenance without putting storage paths or host diagnostics into project history. It is disposable and excluded from database backups.

## Почему такое устройство

Python и SQLite позволяют начать с одного процесса без установки пакетов. Транзакция связывает смену исполнителя, контрольный снимок и журнал. Браузер можно закрыть после записи. Привязка задачи к проекту проверяется сервером. Каждому проекту соответствует своя политика подключения и свой ключ. Физически это одна база доверенного владельца. Для недоверенных пользователей и кодовых исполнителей нужна отдельная изоляция.

Приложение не читает файлы по ссылкам. Материал добавляется явной загрузкой и выдаётся как данные. Система хранит поля решений и последнее заключение. Старые сведения остаются в истории. При смене провайдера переносится только проверенная сводка.

[Генерация](GENERATION.md) разделяет проверку контракта с синтетическим ответом и дополнительный запуск Qwen через Docker Desktop. Подключить Qwen можно только в локальной консоли Windows. Для каждого запроса владелец подтверждает точный ввод в ручной карточке. Источник и ответ остаются в истории, рабочий результат сохраняется. Конфигурация [Office](OFFICE.md) не содержит адресов и секретов. После фильтрации и подтверждения изменения применяются в Atlas без записи в источник.

С версии 1.2.0 [локальная модель](LOCAL-MODEL.md) `atlas-action-v1` оценивает строки из полей `facts`, `summary` и `next` на процессоре в том же процессе без сети. Она возвращает цитату и поле источника или воздерживается от ответа. Владелец задаёт отдельный лимит до 1 000 успешных запросов на проект (по умолчанию 0), сверяет текст и разрешает один запуск. На отмену есть 5 секунд. Текст и снимок сохраняются в истории карточки. Решения и следующий шаг не меняются. Перенос проекта не копирует лимит. При `ATLAS_DISABLE_LOCAL=1` адаптер заблокирован. При отсутствии переменной или значении `0` остаются проверки разрешений и лимита. В `--pilot` запуск всегда заблокирован.

С версии 1.1.0 [тестовые исполнители](RUNS.md) доступны только владельцу при ручном назначении. Проверки выполняются в памяти сервера без подключения к моделям. Передача проекта сохраняет историю расходов учебных единиц и сбрасывает разрешения. Новое назначение и смена исполнителя требуют повторного согласования.

Версия 1.4.0 рассчитана на автономную работу. В Linux [без графической среды](START.md) запустите `--serve` и выполните `--issue` в другом терминале той же машины с теми же настройками. Завершённые соединения в `TIME_WAIT` не мешают перезапуску при свободном порту. Действующий слушатель блокирует запуск.

[Первый запуск](START.md) по умолчанию открывает пустую базу. Проект и первую задачу можно создать в одной форме. Примеры добавляются только в пустую базу. В основном Atlas владелец готовит «Пакет передачи». Получатель открывает ZIP до 10 МиБ в доверенном экземпляре Atlas, где данные проверяются в памяти. Форма создаёт файл ответа без добавления проекта. Владелец вручную сверяет JSON в исходной карточке. Права на исходный проект не передаются.

Для проекта выберите один основной экземпляр. Перенос проекта и обмен заданиями не синхронизируют базы. Перенос и автоматическая проба восстановления поддерживают до 500 задач на проект с учётом архива. Превышение предела не приводит к удалению задач.

[Пробное восстановление](RECOVERY.md) доступно владельцу в панели «Состояние Atlas». Проверка временной копии не открывает порт, не подключается к внешним службам и не меняет рабочую базу. Отчёт показывает результаты проверок и счётчики обеих баз. При изменении рабочей базы пробу нужно повторить. После отдельного подтверждения «Подготовить откат» Atlas снова проверяет данные и создаёт копию на паузе в `ATLAS_DATA/rollback-ready/atlas.sqlite3`. Переключения на неё не происходит.

[Перенос проекта](TRANSFER.md) начинается с проверки состава и согласия владельца. В архив входят тексты и загруженные файлы. Права, подключения и сеансы не переносятся. При импорте сначала видна сводка. Сверьте SHA-256 с доверенным источником. Повтор не создаёт дубликата, конфликт ID блокирует запись. После резервирования базы Atlas одной транзакцией добавляет новый проект на паузе. Для отката восстановите прежнюю базу отдельно. Восстановление охватывает все проекты на момент резервирования.

[Сверка ответа](MERGE.md) показывает исходный снимок, предложение исполнителя и текущую карточку. Владелец отдельно выбирает, какие поля сохранить, принять или отложить. Для замены конфликтующего значения нужно явное согласие. Версия, назначение, решения и доказательства защищены от записи из ответа. Журнал хранит выбор и отложенные поля. Пока контекст не изменился, можно отменить последнее применение правок. Отмена не открывает пакет повторно и не возвращает прежних разрешений.

[Запрос решения](REQUESTS.md) связывает варианты, обоснование, последствия и границы действия с конкретной версией, редакцией карточки и назначением. Владелец сам вносит запрос или импортирует файл исполнителя. Авторство файла проверяют отдельно. В одной транзакции сервер сверяет контекст и состояние запроса, затем записывает ответ в историю. Повторный ответ не применяет выбор второй раз. После изменения контекста требуется новое согласование. Запись ответа не запускает исполнителя и не меняет его права.

Во вкладке «Что изменилось» видны счётчики доступных проектов и события выбранного проекта. Для каждого пользователя и проекта схема 3 хранит отдельную отметку. Чтение её не меняет. Явное подтверждение охватывает не более 50 показанных событий. Новые события остаются непрочитанными, а история сохраняется.

В недельном обзоре срок сравнивается с календарной датой устройства. Для ICS сервер повторно сверяет выбранные задачи одного проекта. Постоянный UID и номер версии события сохраняются в журнале, автоматического обмена с календарём нет. Несовпадение версий решения и карточки требует проверки владельцем. Выборочная сверка Office сохраняет исходный пакет в закрытом журнале. Скачать для обзора можно отдельный отчёт с одними счётчиками.

[Contract](ADAPTERS.md) · [Operations](DEPLOYMENT.md) · [Recovery](BACKUP-RESTORE.md) · [Security boundary](../SECURITY.md)
