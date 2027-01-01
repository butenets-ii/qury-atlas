# Decision log

| ID | Choice | Consequence |
| --- | --- | --- |
| 01 | Maintain the original Python and SQLite codebase | Existing schema 1 databases migrate in place after a verified copy |
| 02 | Separate task identity from assignment and job | A manual transfer keeps its history and cannot reopen an old execution |
| 03 | Archive instead of delete | Project history and file references survive cleanup |
| 04 | Keep bounded evidence files in SQLite | One backup covers both metadata and bytes, with 1 MiB per file and 32 MiB per project |
| 05 | Default to manual use | First launch requires no model credentials and cannot create a charge |
| 06 | Separate connection settings from source and user input | A reviewed adapter controls the destination and auth for a project |
| 07 | Persist a reservation before submission | Uncertain outcomes must be reconciled, including interruption at restart |
| 08 | Release a reviewed allowlist in a clean repository | Working history, databases and private service addresses stay outside public sources |

[Source review](THIRD_PARTY_NOTICES.md) · [Design](ARCHITECTURE.md)

## 0.3.0 · frozen packets

Keep decisions append-only. Explicit supersession makes cancellation traceable. Save a scoped packet event with a snapshot instead of copying file contents into each event. Reject a stale reply before it changes the card. Source labels remain user-supplied. The pilot refuses provider configuration and runs under a separate OS identity. No schema migration or new runtime dependency.

## 0.4.0 · operations and Office

Keep the maintenance ledger local to the installation. Publish backup filenames only after a validated SQLite copy and never prune by default. Restore pilot data with a separately approved origin marker and start it paused. Bind a single authorized Office scope per project. Keep each new observation in the event stream, preserve owner edits and include technical metadata in handoff only by opt-in. Separate cost planning from credentials and network dispatch. Leave TLS, ACLs and service activation in operator hands.

## 0.5.0 · dates and selective review

| Choice | Consequence |
| --- | --- |
| Store a calendar date on the card | The device determines today. A different server time zone cannot shift a deadline. |
| Show version drift as a warning | The owner can inspect the decision and its history before superseding it. |
| Separate raw Office input from accepted values | Local edits, deadlines and missing cards survive review. The source digest covers the original bytes. |
| Record explicit rejections and keep preview read-only | A first refusal claims no scope. Replaying the same decision makes no new entry. |
| Export aggregate counts separately | A conflict also counts as accepted or rejected. The private archive retains the underlying input. |

Схема SQLite 2 сохранена. Срок принадлежит владельцу карточки. Подтверждение выбирает поля внешней сводки, а отказ сохраняет прежние значения.

## 0.6.0 · weekly view and calendar export

| Choice | Consequence |
| --- | --- |
| Use a rolling seven-day window from the device's calendar | The window starts today. A selected day and project grouping share the same task data. |
| Keep priority on the task and retain schedule changes in edit events | Older tasks default to `normal`. A quick edit preserves the assignment and records previous values. |
| Keep blockers, task review status and decision-version warnings separate | An unfinished prerequisite can explain a delay even when the card has a different status. |
| Require a preview and confirmation of 1–100 active dated tasks in one project | The server rechecks revisions and scope. The owner can inspect each exported summary before downloading. |
| Use neutral labels by default | Titles, project names, profiles and priority can expose private information when enabled. |
| Store a UUID and sequence in task events | Repeated exports retain identity. The receiving client decides how to handle the same UID. |

The [ICS export](CALENDAR.md) is a local download. It needs no account, subscription URL or background service. The complete release includes `calendar_export.py` and keeps SQLite schema 2. To return to 0.5.0, restore the pre-upgrade backup into an empty data directory and use the matching old code.

По умолчанию календарь показывает только срок и нейтральный заголовок. В журнале сохраняются UID, номер версии и отметка времени UTC. Перенос срока в Atlas требует новой выгрузки. Результат повторного импорта зависит от календарного приложения.

## 0.7.0 · read markers and today's focus

| Choice | Consequence |
| --- | --- |
| Derive the [changes feed](CHANGES.md) from the existing journal | Reading and filtering require no new event. Tasks retain their full audit history. |
| Show counts across permitted projects and open one project at a time | The feed returns structured changes only for the selection. Attachment names, message bodies and decision text stay in the source records. |
| Require an unfiltered batch before marking it read | The user can review up to 50 oldest unread events. Later arrivals remain unread even if they precede the confirmation click. |
| Store the last acknowledged event per actor and project in schema 3 | The owner and a reader with a grant have independent markers. A restart preserves committed markers and invalidates pending receipts. |
| Show suggestions based on known tasks and dependencies | The owner chooses the next action. Opening today's focus never schedules or sends work. |

`UPGRADE3` adds the `reviews` table. Startup saves a verified copy of schema 1 or 2 before upgrading. Keep the previous release with that copy for rollback.

Отметка о прочтении принадлежит пользователю и проекту. Она не меняет решений, не подтверждает выполнение и не удаляет историю. Сводка на сегодня помогает выбрать следующее действие. Запуск остаётся за владельцем.

## 0.8.0 · requests for the owner

| Choice | Consequence |
| --- | --- |
| Keep a request on the assigned card and show it in [one owner queue](REQUESTS.md) | The task keeps its identity and assignment throughout the review. Project access still applies. |
| Support manual entry and an offline form | The owner can record a performer's proposal without a provider connection. The owner must verify the source independently. |
| Bind the proposed action and its scope to the reviewed context | A later edit can invalidate a choice even when the version label is unchanged. Earlier answers remain visible. |
| Recheck the request and record the response in a transaction | A competing answer, retry or restart cannot apply a choice twice. Clarification leaves a trace for the next review. |
| Reuse append-only events in schema 3 | Backups retain the record. Restore the pre-upgrade backup when returning to 0.7.0. |
| Keep choices separate from execution | Reading the feed cannot approve a request. Approval cannot launch an agent, create a charge or grant access. |

Владелец выбирает конкретный вариант в пределах записанного действия. Уточнения, отказ, отзыв запроса и принятый ответ остаются в журнале. Назначение сохраняется. После изменения контекста прежнего согласия недостаточно.

## 0.9.0 · selective packet reply review

| Choice | Consequence |
| --- | --- |
| Compare the [frozen snapshot, reply and current task](MERGE.md) | The owner can identify local edits even when the reply arrives late. |
| Review the result and each proposed field independently | Keeping the current value rejects that suggestion. Deferring it preserves the question for later. Replacing a conflicting value requires explicit consent. |
| Restrict proposals to a small set of fields | The packet cannot revise the version label, assignment, decisions or evidence. Context changes invalidate approvals. |
| Retain review choices in immutable schema 3 events | Deferred reviews survive restart. An exact replay produces no duplicate. Earlier plain replies retain their original protocol. |
| Limit undo to the most recent merge in unchanged context | Undo preserves history, leaves the packet closed and cannot revive approvals. |

Ответ можно сверить по полям и отложить часть предложений. Сохранить текущее значение означает отклонить конкретную правку. Принятие конфликтующей замены требует отдельного согласия. После изменения контекста нужно новое согласование. Отмена последнего применения возможна только при неизменном контексте.

## 0.10.0 · transfer a project

| Choice | Consequence |
| --- | --- |
| Review content before generating a [private portable ZIP](TRANSFER.md) | The owner checks free text and attachments. Links remain references. Credentials, provider settings, grants and sessions stay on the source installation. |
| Validate project scope and identifiers, then preview before writing | A new project can join an existing workspace. Exact repeats create no duplicate and ID conflicts cannot replace current work. |
| Compare SHA-256 with a trusted source | A changed package can be detected. A digest alone does not identify the sender. |
| Back up the destination, then insert the project atomically | The project starts paused. Restore the whole pre-import database separately for rollback. Schema 3 stays in place. |

Перенос добавляет только новый проект. Предпросмотр позволяет сверить состав до записи. При конфликте идентификаторов существующие карточки сохраняются. Для отката нужна копия всей целевой базы до импорта. Сначала восстановите её в отдельном каталоге и проверьте, какие более поздние изменения потребуется сохранить.

## 0.11.0 · rehearse recovery before rollback

| Choice | Consequence |
| --- | --- |
| Offer [Test restore](RECOVERY.md) for backups created in the panel | The owner selects a known backup. A separate trusted file can be checked from the CLI with its expected SHA-256. |
| Check a private temporary copy without a listener or external connections | SQLite and project records can be checked without writing to the live database. |
| Show backup and live counts together | The owner can assess later work that may be missing from the backup. Equal counts alone cannot establish content equality. |
| Separate preparation from the rehearsal | A changed database requires a new rehearsal. Explicit confirmation repeats validation and creates a paused copy without replacing production data. |
| Keep schema 3 | Preserve release 0.10.0 and its pre-upgrade backup for a version rollback. |

Проба позволяет оценить пригодность копии без изменения рабочей базы. При изменении данных нужна новая проба. Отдельное подтверждение создаёт проверенную копию на паузе. Рабочая база остаётся активной. Для возврата к версии 0.10.0 сохраните её код и резерв до обновления.

## 1.0.0-rc.1 · start empty and exchange one assignment

| Choice | Consequence |
| --- | --- |
| Start [an empty workspace](START.md) by default | One form creates a project and its first task. Examples require an explicit choice and an empty database. |
| Check a private ZIP of up to 10 MiB in memory on the recipient's Atlas | A recipient can read the assignment and produce a reply without importing the project or editing JSON. The recipient must trust the selected Atlas instance. |
| Keep one primary card | The owner reviews the returned JSON before applying changes. A manual exchange grants no access to the primary instance. Project transfer is separate. |
| Count archived tasks toward the 500-task limit per project | Transfer and automated restore rehearsal have a defined capacity. Crossing the limit never deletes an existing task. |
| Keep schema 3 and restrict acceptance to offline use and recovery | Retain the 0.11.0 code and pre-upgrade backup. Live models and network deployment require separate validation. Office remains a manual exchange. |

Новая база открывается пустой. Владелец может создать проект и задачу в одной форме или загрузить примеры. Для ответа на одно задание достаточно доверенного экземпляра Atlas и ZIP из исходной карточки. Владелец сверяет результат в основном экземпляре. Базы не синхронизируются. Для возврата к 0.11.0 сохраняются прежний код и резерв до обновления.

## 1.0.0 · Standalone

Linux builds set SO_REUSEADDR for immediate restart after shutdown. A test of the candidate found 15 TIME_WAIT sockets, no listener and a failed restart on the same port. No SO_REUSEPORT is set. A live listener still blocks startup. Other platforms keep their existing behavior. A one-time wait may be necessary when switching from an older Linux version.

Граница выпуска — локальная работа одного владельца и ручная передача. Модели, публикация сервера и доступ к рабочим Office требуют отдельного допуска. Новый запуск на Linux после закрытия HTTP-соединений использует тот же порт. Если порт занят другим процессом, Atlas прекращает запуск.

## 1.1.0 · One-use approval and local checks

Keep schema 3. Only the owner enables test runners and sets a cumulative limit in a local project property. Model IDs for these pure functions determine their fixed cost. Completed test jobs count as units, never currency. The transfer validator checks both ends of each fixture job. Import omits the local policy and access rights.

Review tickets live only in memory. The server binds them to the authenticated session, project revision, assignment, dependency revisions, exact brief and execution policy. The work queue preserves one job per assignment. Delay only the fixtures to give the owner time to cancel. A fixture has no external side effect, so an interrupted test can safely release its hold. An ambiguous network outcome stays on hold until reconciled.

Никакого автоматического выбора запасного исполнителя. При смене маршрута нужен новый допуск. Локальная модель и источник Office требуют отдельного разрешения.

## 1.2.0 · Select an upcoming action / Поиск предстоящего действия

Use a [specialized local model](LOCAL-MODEL.md) trained on original synthetic RU/EN examples. It selects an existing line from three fields or abstains. Keep result text and a snapshot in task history. Leave decisions and the next step unchanged. Count successful requests per project separately from practice units and money. The limit defaults to zero and stays behind on transfer. An owner approves one request at a time, with five seconds to cancel. The manual pilot and `ATLAS_DISABLE_LOCAL=1` always block the adapter. Keep schema 3 and require a full pre-upgrade backup for rollback.

Локальная модель выбирает строку с указанием поля или воздерживается от ответа. Она работает в процессе Atlas без сетевых вызовов. Текст и снимок сохраняются в истории задачи. Решения и следующий шаг остаются под контролем владельца. Отдельный лимит успешных запросов на проект по умолчанию равен нулю и не переносится. На отмену после однократного подтверждения есть пять секунд. В ручном пилоте и при `ATLAS_DISABLE_LOCAL=1` запуск заблокирован. Схема SQLite 3 сохранена. Для отката нужен полный резерв предыдущего выпуска.

The [Office review exercise](../tests/check_office_read.py) uses two synthetic projects. Check previews, owner edits and replay across revisions. Работа с реальным Office требует отдельного разрешения и проверки.

## 1.3.0 · Keep synthetic replies separate / Проверка без замены результата

The [generation adapter](GENERATION.md) checks capability JSON offline. A one-time check records a synthetic reply only in task history. It costs $0 and leaves the working result unchanged. A live runtime requires separate approval. The [Office queue](OFFICE.md) applies only confirmed changes to local records. An imported configuration supplies no addresses, secrets or write access.

Ответ проверки [генеративного адаптера](GENERATION.md) помечен как синтетический и остаётся в журнале. Рабочий результат сохраняется. Подтверждение проверки не разрешает подключить модель. В [очереди Office](OFFICE.md) владелец выбирает локальные изменения. Запись в источник исключена. Схема SQLite 3 сохранена. Для возврата к 1.2.0 нужен полный резерв прежней версии.

## 1.4.0 · Console opt-in / Включение из консоли

Keep Docker privileges out of the standard app and server deployment. Only the dedicated local Windows launcher can bind [Qwen](GENERATION.md#english). A manual assignment allows one confirmed inference. Its source and reply stay in history for review.

Обычному запуску и серверной службе не нужны права Docker. [Qwen](GENERATION.md) включается отдельно в локальной консоли Windows. Владелец разрешает один запрос на ручное назначение. Ответ и источник остаются в истории для проверки.
