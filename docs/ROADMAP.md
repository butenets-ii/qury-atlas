# Roadmap · after 0.9.0

## Proposed 0.10.0 · move one project to an empty workspace

A project archive can contain private history and files. The goal is to transfer one chosen project without bringing along other projects, credentials, grants or runtime settings. Until a verified importer ships, use [database backup and restore](BACKUP-RESTORE.md) for recovery.

### Acceptance criteria

- Preview the inventory before writing anything. Show project identity, task and event counts, attachments, byte totals and unsupported records.
- Check the manifest and file hashes against a trusted digest. Reject invalid paths, duplicate entries, oversized archives and references outside the selected project.
- Require explicit confirmation and an empty, isolated destination. Preserve task identities, dependencies, evidence, decision history and pending [reply reviews](MERGE.md). Leave execution disabled.
- Verify the restored inventory after a restart. A failed check leaves the source untouched and the destination safe to retry. Rollback must affect only the new workspace.

### По-русски

Предлагаемый этап 0.10.0 — перенос одного проекта в пустое изолированное хранилище. До записи владелец увидит состав архива, число задач, событий и файлов, объём данных и несовместимые записи. Проверка должна выявить подмену содержимого по доверенной контрольной сумме, опасные пути и ссылки на чужой проект.

После подтверждения переноса нужно сохранить ID, связи, доказательства, решения и отложенные сверки. Права доступа, настройки запуска и ключи остаются за пределами архива. Внешнее выполнение отключено. После перезапуска состав проекта должен совпасть с проверенным списком. Ошибка и откат затрагивают только новое хранилище. Пока для восстановления используйте [резервную копию базы](BACKUP-RESTORE.md).

## Later

- Validate private HTTPS deployment and recovery on a clean Linux host. Check a physical phone independently from a narrow desktop browser.
- Review provider-specific access, billing and cancellation with a consenting operator before enabling any real calls. Add new official adapters one at a time.
- Improve English diagnostics and paginate long histories.
- Isolate future code workers by operating-system identity and project-specific filesystem, network and credential policies. No arbitrary code execution is available today.

These are proposals. No feature listed here is a prerequisite for offline use.
