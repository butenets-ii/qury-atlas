# Roadmap · after 0.10.0

## Proposed 0.11.0 · check data and rehearse recovery

Give the owner a guided way to verify a backup without risking the active workspace. The existing [backup and restore procedure](BACKUP-RESTORE.md) remains available for manual recovery. A [project transfer](TRANSFER.md) covers a single project.

### Acceptance criteria

- Explain the checks and expected disk space before starting. Verify SQLite integrity, references, project boundaries and attachment hashes. Distinguish failures from skipped checks.
- Restore a verified copy into a separate empty location. Keep the original data and backup unchanged. Leave external execution disabled and send no data outside the installation.
- Compare the restored inventory with the backup, including tasks, decisions, attachments and deferred reviews. Demonstrate that a damaged copy fails safely.
- Present a private local report with counts, times and corrective steps. Omit task text, filenames, private paths and credentials. Never switch the live database automatically.

### По-русски

Предлагаемый этап 0.11.0 — пошаговая проверка целостности и пробное восстановление. Владелец заранее увидит, сколько места нужно и что именно будет проверено. Проверка охватит базу SQLite, связи, границы проектов и хеши вложений. Восстановление пройдёт в отдельном пустом каталоге. Рабочая база и исходный резерв останутся без изменений.

Критерий готовности — состав восстановленной копии совпадает с резервом, а повреждённая копия останавливает проверку без потери данных. Закрытый локальный отчёт покажет результаты, пропущенные проверки и дальнейшие действия без текстов задач, имён файлов, путей и ключей. Никакой отправки данных и автоматической замены рабочей базы.

## Later

- Validate private HTTPS deployment and recovery on a clean Linux host. Check a physical phone independently from a narrow desktop browser.
- Review provider-specific access, billing and cancellation with a consenting operator before enabling any real calls. Add new official adapters one at a time.
- Improve English diagnostics and paginate long histories.
- Isolate future code workers by operating-system identity and project-specific filesystem, network and credential policies. No arbitrary code execution is available today.

These are proposals. No feature listed here is a prerequisite for offline use.
