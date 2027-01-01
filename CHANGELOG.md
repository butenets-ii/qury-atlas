# Changes

## 1.4.0 · Optional local Qwen / Локальная Qwen по выбору владельца

- Add a [Windows-only launcher](docs/GENERATION.md#english) for a pinned Qwen model in an offline Docker container. The owner previews a sample or selected fields and authorizes one run per manual assignment. History records the source and text. The working result stays intact.
- Keep the offline contract check and standard startup without Qwen. No assets are bundled or downloaded. Verification scope is synthetic. SQLite schema 3 is unchanged.

Владелец может [включить Qwen](docs/GENERATION.md) в локальной консоли Windows и разрешить один запрос из карточки. Ввод ограничен выбранными полями или учебным примером. В истории остаются источник и ответ. Обычный запуск и проверка контракта обходятся без модели Qwen. Веса и среду выполнения нужно предоставить отдельно. Проверки ограничены синтетическими сценариями. Схема SQLite 3 сохранена.

## 1.3.0 · Generation contract and Office review / Контракт генерации и сверка Office

- Add a [common generation adapter contract](docs/GENERATION.md) and offline capability JSON validation. A one-time check on a manual task allows five seconds to cancel and records a synthetic reply in history. It leaves the working result intact. No model is connected to this check. API cost is $0.
- Import a read-only [Office configuration](docs/OFFICE.md) without addresses or secrets. Filter the change queue and confirm local edits without writing to the source.
- Retain SQLite schema 3. [Roll back](docs/BACKUP-RESTORE.md) using the original 1.2.0 release and full pre-upgrade backup.

В карточке появилась разовая проверка генеративного адаптера без сети. Описание возможностей проверяется в JSON. На отмену есть пять секунд. Синтетический ответ остаётся в журнале и не заменяет рабочий результат. Для запуска модели требуется отдельное согласование. В Office добавлены импорт конфигурации только для чтения, фильтры очереди и подтверждение изменений. Записи в источник нет.

## 1.2.0 · Local action finder / Поиск предстоящего действия

- Add [`atlas-action-v1`](local_model.py), an offline RU/EN model that quotes one candidate line from `facts`, `summary` or `next` with its source field or abstains. It leaves decisions and the next step unchanged.
- Add a separate project limit for successful requests (0–1,000, off by default), one-time approval and a five-second cancellation window. The model runs inside Atlas on CPU. No network, extra packages or API charges. Disabled in `--pilot`.
- Add a synthetic [Office read scenario](tests/check_office_read.py) for two projects, preview, local edits and repeated snapshots.

В карточке появилась локальная модель для русского и английского текста. Она выбирает цитату о предстоящем действии или воздерживается от ответа. Решения и следующий шаг сохраняются. Владелец задаёт лимит успешных запросов на проект и подтверждает каждый запуск. На отмену есть пять секунд. Для двух учебных проектов добавлен сценарий повторной сверки снимков Office без подключения к рабочим системам.

## 1.1.0 · Test runners

- Add two opt-in [in-process checks](docs/RUNS.md), one-use preview approval, a 20-second cancellation window and separate project limits in test units.
- Check the session, assignment, dependencies, policy, price and payload again before use. Existing configured provider runs now require a fresh provider preview. No authorization tickets are exported.
- Keep job and decision history across handoff and transfer. On restart, release interrupted test reservations without replay. Uncertain network calls still require reconciliation.

## 1.0.0 · Standalone

- Promote the local single-owner workflow after a Linux installation, task exchange and detached restore. No schema or provider changes.
- Allow immediate reuse of the same port on Linux after closed HTTP connections. Refuse a live listener. Windows binding behavior is unchanged.
- Document desktop and headless startup, upgrade and rollback. See [First steps](docs/START.md).

## 1.0.0-rc.1

- Start empty by default, save the first project and task in a single transaction and load optional synthetic examples. Existing records and SQLite schema 3 are preserved.
- Review a bounded task ZIP on a separate Atlas, check decisions and evidence, then return a JSON reply for review without duplicating the project.
- Add a [first-run and recovery guide](docs/START.md), visible capacity guidance and a two-instance browser exercise. Private hosting and live integrations require separate validation.

## 0.11.0

- Rehearse managed or detached backups using an isolated offline restore and digest verification. Exercise project records, evidence, decisions and history in the temporary workspace.
- Compare backup and live counts, save an owner-only report and prepare a separate paused rollback after explicit confirmation. A changed workspace invalidates a reviewed result.
- Preserve legacy context snapshots and SQLite schema 3. See [recovery limits](docs/RECOVERY.md) and [version rollback](docs/BACKUP-RESTORE.md).

## 0.10.0

- Move one project between independent installations with a versioned manifest, stable object IDs, preserved evidence and remapped journal references.
- Preview project contents, compare SHA-256 and detect local collisions. An unchanged retry adds nothing.
- Require owner review, a verified full backup and one atomic import. Foreign approvals remain historical. Imports start paused without credentials or grants.
- Keep SQLite schema 3. See the [transfer guide](docs/TRANSFER.md) and [recovery procedure](docs/BACKUP-RESTORE.md).

## 0.9.0

- Added three-way handoff review, optional field proposals, conflict acknowledgements and selective acceptance.
- Added a persistent deferred queue, task map links, activity summary and a guarded undo for the latest review.
- Preserved original result attribution, protected decisions and evidence, and kept earlier packet templates readable.
- Kept schema 3 and a standard-library runtime. Restore the pre-upgrade backup when returning to 0.8.0.

## 0.8.0

- Added a searchable owner queue, in-card versioned decisions, offline JSON forms and read-only previews.
- Added clarification, revision, scoped acceptance, rejection and withdrawal with append-only history. Conflicting answers fail in the same transaction.
- Added owner-only and independent work to the task map. Feed entries omit proposal text.
- Kept SQLite schema 3. Restore the original backup to roll back. No new runtime dependencies.

## 0.7.0

- Added per-user project review, source and category filters, decision labels and exact event links. Confirmation advances only the displayed batch.
- Added local attention, dependency and readiness filters to the task map. No background dispatch or external notifications.
- Added SQLite schema 3 with automatic backups for upgrades from 1 and 2. Use pre-upgrade code and data together for rollback.
- Calendar preview now uses a read transaction.

## 0.6.0

- Seven-day review with active deadlines, blockers, unmet dependencies, project grouping, priorities and assignment history.
- Owner-only preview and private ICS downloads with stable per-task event identity and revision checks. No calendar connection.
- SQLite schema 2 retained. Preserve the matching 0.5.0 code and pre-upgrade backup for rollback.

## 0.5.0

- Added field selection, conflict markers and durable rejection history for Office snapshots. Older imports remain readable. Count-only review receipts are available to the owner.
- Added a cross-project task map with date filters, dependencies, decision version checks and source links. Existing tasks start without a deadline.
- Kept SQLite schema 2. Roll back with the matching earlier code and pre-upgrade backup.

## 0.4.0

- Added offline Office snapshot import, stable bindings, review, conflict detection and optional reference transfer.
- Added owner diagnostics, checked backup creation, maintenance history, offline provider planning and pilot-aware recovery.
- Added first-install Linux preflight, dry run, installer and explicit update and rollback procedures. No model or cloud access is bundled.

## 0.3.0

- Added evidence packets, explicit supersession, frozen reports and idempotent replies with version checks.
- Added a manual-only Linux pilot mode, deployment unit, operator helper and offline contract for two independent Office sources.
- Retained SQLite schema 2 and manual workflows. Keep the original release and pre-update backup as a pair for rollback.

## 0.2.0 · 2027-01-01

First public distribution based on the original 0.1.0 application.

- Added favorites, reversible archives, project policies and budget controls. Included Russian and English interface options with fictional sample projects.
- Added evidence files, references from decisions, versioned snapshots, review of handoff and completion, and project ZIPs.
- Added an opt-in text provider interface, a loopback test adapter and the OpenAI Responses transport. No live provider use or subscription access was verified. Default behavior stays offline.
- Added one submission per assignment, durable cost holds, cancellation, reconciliation and pause controls.
- Added a clean-install workflow, a verified schema migration and backup restore into a separate directory. Localhost remains the default. Docker and private HTTPS deployment are operator-managed.
- Included an MIT license, security guidance, offline tests and release packaging.

## 0.1.0

Local foundation with a durable task thread, manual handoff, context export, and independent project access checks.
