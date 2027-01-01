# Qury Atlas 1.4.0 · Копия и восстановление / Backup and restore

## 1.4.0

**RU** · Схема SQLite 3 сохранена. Дождитесь завершения запусков, сохраните комплект 1.3.0 и [проверьте полный резерв](RECOVERY.md). История и снимки карточек входят в базу. Внешние файлы Qwen храните отдельно. Для отката остановите 1.4.0, сохраните новые данные отдельно и восстановите прежний резерв средствами 1.3.0 в пустой каталог. Сверьте историю перед переключением.

**EN** · SQLite schema 3 is unchanged. Finish running jobs, keep 1.3.0 and [verify its full backup](RECOVERY.md). History and card snapshots belong to the database. Keep Qwen assets separately. To roll back, stop 1.4.0, preserve newer data separately and restore the earlier backup with 1.3.0 to an empty directory. Check history before switching.

## 1.3.0

**RU** · Схема SQLite 3 сохранена. До обновления завершите запуски, сохраните комплект 1.2.0 и [проверьте полный резерв](RECOVERY.md) этой версии. Для отката остановите 1.3.0, отдельно сохраните новые данные и восстановите резерв средствами 1.2.0 в новый пустой каталог. Перед переключением сверьте карточки, вложения и журнал. Для [ручного пилота](PILOT.md) сохраните исходную привязку к HTTPS.

**EN** · SQLite schema 3 is unchanged. Finish pending runs and keep the 1.2.0 release with its [verified full backup](RECOVERY.md) before upgrading. To roll back, stop 1.3.0, preserve newer data separately and use 1.2.0 to restore the backup into a new empty directory. Check tasks, attachments and history before switching. Keep the original HTTPS binding for the [manual pilot](PILOT.md).

## 1.2.0

**RU** Схема SQLite 3 сохранена. Остановите новые запуски, дождитесь завершения текущих и сверьте спорные результаты. До обновления сохраните весь комплект 1.1.0 и [проверьте полный резерв](RECOVERY.md), созданный в 1.1.0. Текст и снимок локального результата входят в приватную историю карточки. Защитите новые резервные копии. При переносе отдельного проекта лимит локальной модели не копируется.

Для отката остановите 1.2.0, сохраните новые данные отдельно и восстановите полный резерв до обновления средствами 1.1.0 в новый пустой каталог. Сверьте историю и вложения, затем переключите каталог данных. Для [ручного пилота](PILOT.md) используйте старый комплект с его резервом и маркером origin.

**EN** SQLite schema 3 is unchanged. Block new runs, allow existing ones to finish and reconcile uncertain outcomes. Before upgrading, keep the complete 1.1.0 release and [verify a full backup](RECOVERY.md) made by 1.1.0. Local result text and a snapshot are part of private task history. Protect newer backups. A single-project transfer omits the local model limit.

To roll back, stop 1.2.0, preserve newer data separately and use 1.1.0 to restore the full pre-upgrade backup into a new empty directory. Check history and attachments before switching data directories. For the [manual pilot](PILOT.md), use the old release with its own backup and matching origin marker.

## 1.1.0

**RU** Схема 3 сохранена. Создайте и [проверьте резерв](RECOVERY.md) перед обновлением. В отдельной восстановленной копии выполнение приостановлено, прерванные учебные проверки отменены, допуски не восстанавливаются. Для возврата сохраните новые записи отдельно и восстановите прежнюю копию в пустой каталог средствами версии 1.0.0. Старое приложение не понимает очередь 1.1.0.

**EN** Schema 3 is retained. [Verify a backup](RECOVERY.md) before upgrading. A restored workspace is paused. Pending tests are cancelled and approvals do not survive. To roll back, preserve newer data separately and restore the pre-upgrade backup with 1.0.0 in an empty folder. Earlier versions cannot interpret the new test queue.

## 1.0.0

**RU** Схема 3 сохраняется. Выполните [проверку копии](RECOVERY.md). При возврате к 0.11.0 или 1.0.0-rc.1 используйте именно предыдущую версию и её резерв, сделанный до обновления. После остановки старой версии на Linux дождитесь освобождения порта. Если порт занят работающей службой, выберите другой свободный `ATLAS_PORT`. Не останавливайте чужой процесс.

**EN** Schema 3 is unchanged. [Test the backup](RECOVERY.md). To return to 0.11.0 or 1.0.0-rc.1, use that version with its matching pre-upgrade backup. On Linux, allow closed connections from the older release to expire. If another service is listening, choose a free `ATLAS_PORT`. Leave other processes running.

## 1.0.0-rc.1

**RU** Для восстановления после потери экземпляра см. [первые шаги](START.md). Для отката версии остановите кандидат, отдельно сохраните новые данные и восстановите в пустой каталог резерв до обновления средствами сохранённой 0.11.0. Более поздние записи останутся в отдельной базе кандидата.

**EN** See [first steps](START.md) for a lost installation. To undo the upgrade, stop the candidate, preserve its newer data separately and restore the pre-upgrade backup with 0.11.0 in an empty directory. Later edits remain in the candidate database.

## 0.11.0 · Проверка резерва / Test restore

**RU** Откройте [пробное восстановление](RECOVERY.md). Для отката данных после проверки подготовьте отдельную копию и сохраните её SHA-256. Следуйте процедуре ниже с закрытым рабочим приложением и пустой целевой папкой. Для отмены обновления сохраните код 0.10.0 и его резерв до установки. Восстановите их вместе в отдельном каталоге. Папки данных разных запусков не должны совпадать.

**EN** Start with a [test restore](RECOVERY.md). To roll back data, prepare a separate copy and keep its digest. Use the procedure below with the application stopped and a fresh target directory. To undo the upgrade, restore the 0.10.0 pre-upgrade backup with that release in a separate directory. Never share a working directory between instances.

## 0.10.0 · Возврат после переноса / Recovery after transfer

**RU** Перед обновлением сохраните код 0.9.0 и сделайте его средствами резерв. Для отката версии используйте эту пару в отдельном пустом каталоге. Для отмены [переноса проекта](TRANSFER.md) в 0.10.0 возьмите резерв из квитанции импорта, сверьте SHA-256 и восстановите его средствами 0.10.0 в пустой каталог. Это вернёт всю базу на момент до записи. Сохраните более поздние изменения отдельно. Настройки доступа и каталоги данных двух установок должны оставаться независимыми.

**EN** Before upgrading keep the 0.9.0 code and its backup. Use that pair in an empty directory for a version rollback. To undo a [project transfer](TRANSFER.md) on 0.10.0, verify the backup digest from the receipt and restore that copy with 0.10.0 in a separate empty directory. The entire workspace returns to the instant before import. Keep later changes separately. Keep access settings and data directories independent across installations.

## 0.9.0 · Возврат к 0.8.0 / Rollback to 0.8.0

**RU** Остановите локальный процесс. Сохраните резерв и код 0.8.0 до обновления. Сверки и отложенные поля записываются в журнал схемы 3. После восстановления 0.9.0 проверьте последнее решение и отложенные ответы. Для отката сохраните базу 0.9.0 отдельно и восстановите копию до обновления средствами 0.8.0 в пустой каталог. Никогда не открывайте изменённую базу старой версией, которая не знает о закрытых пакетах. Повторно проверьте события после даты копии.

**EN** Stop the instance. Keep the 0.8.0 code and a pre-upgrade backup. Reviews and deferred fields live in the schema 3 journal. Verify the last decision and pending fields after restoring 0.9.0. To roll back, retain the newer database separately and restore the old backup into an empty directory with 0.8.0. Never use an older release on the updated database. It cannot recognize consumed packets. Review events since the backup separately.

## 0.8.0 · Решения владельца / Owner decisions

**RU** Перед переходом с 0.7.0 сохраните её исходники и резерв базы. Схема 3 сохраняется. В резерве есть частные вопросы, основания и комментарии. После восстановления проверьте «Запросы», последний ответ и его статус. Восстановление возвращает состояние на момент копии. Сверьте более поздние решения вручную. Для отката используйте 0.7.0 с её резервом в отдельном чистом каталоге.

**EN** Keep the 0.7.0 code and pre-upgrade backup. Schema 3 is unchanged. Backups contain private proposals, evidence and comments. After restoring, inspect Requests and verify the most recent answer and its state. Check for subsequent changes outside the backup before relying on it. Roll back with 0.7.0 and its own backup in an empty directory.

## 0.7.0 · Переход на схему 3 / Upgrade to schema 3

**RU**. Остановите прежний экземпляр и сделайте резерв его средствами. Для первого запуска на базе схемы 1 или 2 нужно место под дополнительную копию в каталоге данных. Запуск проверяет и копирует исходную базу до миграции. Команда restore 0.7.0 преобразует прежнюю копию в схему 3 в отдельном пустом каталоге, не меняя саму копию. База схемы 3 сохраняет личные отметки чтения. Для отката используйте старую версию команды restore и резерв до миграции. Не открывайте базу схемы 3 выпуском 0.6.0.

**EN**. Stop the old instance and back up with its own tools. Startup on schema 1 or 2 needs space for an additional checked copy in the data directory before migration. The 0.7.0 restore command upgrades the restored database to schema 3 in a separate empty directory. The input backup remains unchanged. Schema 3 preserves personal read cursors. Roll back using the previous restore command with a pre-upgrade backup. Never open a schema 3 database with 0.6.0.

**RU** · Одна копия SQLite охватывает все проекты, права, задачи, журнал, снимки и сами вложения. Файлы за внешними ссылками, служебные сеансы, код приложения и отдельный каталог `ATLAS_CONNECTIONS` в неё не входят. Храните копию, её контрольную сумму и номер релиза отдельно от репозитория. База не шифруется приложением. Краткий ZIP хранит контекст. Пакет передачи включает отмеченные файлы. Полный резерв выполняйте отдельно.

**EN** · One SQLite backup covers every project, permission, task, event, snapshot and uploaded file. External link targets, sign-in sessions, application code and the separate `ATLAS_CONNECTIONS` directory are excluded. Keep the backup, its checksum and the release version outside the repository. Atlas does not encrypt the database. Brief ZIPs omit files. Handoff packets include selected files only. Neither replaces the database backup.

## 1. Копия / Backup

**RU** · В корне совместимого релиза используйте тот же `ATLAS_DATA`, что у работающего экземпляра. По умолчанию это `state`. Выберите новый файл в закрытом каталоге. В примерах ниже путь демонстрационный. В Linux при необходимости замените `python` на `python3`.

**EN** · From the matching release root, use the same `ATLAS_DATA` as the running instance. It defaults to `state`. Choose a new filename in a private directory. Adjust these example paths as needed. On Linux substitute `python3` if required.

**Windows · PowerShell**

```powershell
$copy = Join-Path $HOME 'atlas-backup-01.sqlite3'
python -B storage.py backup "$copy"
if ($LASTEXITCODE -ne 0) { throw 'Backup failed' }
Get-FileHash -LiteralPath $copy -Algorithm SHA256
```

**Linux · sh**

```sh
umask 077
copy="$HOME/atlas-backup-01.sqlite3"
python3 -B storage.py backup "$copy" && sha256sum "$copy"
```

**RU** · Сохраните подтверждённую копию на отдельном защищённом носителе. Сверьте SHA-256 после переноса. При ошибке проверьте место и повторите с новым именем. Не копируйте активную базу по частям и не удаляйте служебные файлы SQLite.

**EN** · Keep a successful backup on separate protected storage. Compare SHA-256 after transfer. On failure, check free space and retry with a new name. Avoid copying a live database by hand or removing SQLite sidecar files.

## 2. Восстановление / Restore

**RU** · Используйте только доверенную совместимую копию. Остановите экземпляр перед переключением. Восстановление требует **нового пустого каталога**. Оно не объединяет истории и не заменяет текущую базу. Выполните пример в том же терминале с переменной `copy` из шага 1. Для теста сохраните настройки исходного экземпляра и не подключайте провайдеры.

**EN** · Restore a trusted, compatible copy only. Stop the instance before switching directories. Restore requires **a new empty directory**. It leaves the existing database alone and does not merge histories. Use the same terminal with `copy` from step 1. For a trial restore, retain the original settings and leave providers disconnected.

**Windows · PowerShell**

```powershell
$trial = Join-Path $HOME 'atlas-restored-01'
New-Item -ItemType Directory -Path $trial -ErrorAction Stop | Out-Null
$env:ATLAS_DATA = $trial
python -B storage.py restore "$copy"
if ($LASTEXITCODE -ne 0) { throw 'Restore failed' }
```

**Linux · sh**

```sh
trial="$HOME/atlas-restored-01"
mkdir -m 700 "$trial" && ATLAS_DATA="$trial" python3 -B storage.py restore "$copy"
```

**RU** · Atlas проверяет схему, целостность SQLite, связи записей и SHA-256 вложений. После восстановления подключения поставлены на общую паузу. Сверьте прерванные задания и расходы до снятия паузы.

**EN** · Atlas checks the schema, SQLite integrity, foreign keys and attachment SHA-256 hashes. Restore pauses provider activity globally. Reconcile interrupted jobs and costs before resuming.

**RU** · Только после успешного восстановления запустите Atlas с `ATLAS_DATA`, указывающим на новый каталог. В PowerShell переменная уже задана в текущем окне, в Linux используйте `ATLAS_DATA="$trial" python3 -B atlas.py --open`. Проверьте ID задачи, журнал и скачанное вложение. Для перехода закрепите выбранный путь в настройках запуска. Для отмены остановите процесс и верните прежний путь и релиз. Прежний каталог сохраните до завершения проверки.

**EN** · Only after success, start Atlas with `ATLAS_DATA` pointing at the new directory. PowerShell already set this for the current window. On Linux use `ATLAS_DATA="$trial" python3 -B atlas.py --open`. Check a task ID, its history and a downloaded file. Persist the selected path in your startup settings. To undo, stop the process and switch back to the original path and release. Retain the original directory through verification.

## Контейнер / Container

**RU** · Для копии используйте `docker compose -f deploy/compose.yaml exec -T atlas python -B storage.py backup /data/copy-01.sqlite3` и перенесите файл на отдельный носитель. Для восстановления используйте тот же образ в одноразовом процессе без сети, исходную копию смонтируйте отдельно только для чтения, а в `/data` подключите пустой каталог с правами для UID/GID 18741. Выполните `python -B storage.py restore /backup/copy-01.sqlite3`. После проверки смените `ATLAS_HOST_DATA` по [инструкции](DEPLOYMENT.md).

**EN** · Use `docker compose -f deploy/compose.yaml exec -T atlas python -B storage.py backup /data/copy-01.sqlite3` and move the resulting file to separate storage. For recovery, use the same image in a one-off process with networking disabled. Mount the backup read-only at `/backup` and a new empty directory writable by UID/GID 18741 at `/data`. Run `python -B storage.py restore /backup/copy-01.sqlite3`. Once verified, switch `ATLAS_HOST_DATA` per the [deployment guide](DEPLOYMENT.md).

## Самопроверка / Self-test

`python -B tests/check_backup.py -v`

**RU** · Проверяет восстановление синтетического вложения во временном каталоге. Свой архив проверьте отдельно.

**EN** · Checks a sample attachment in a temporary directory. Verify your own archive separately.

## Панель и пилот / Dashboard and pilot

**RU** Владелец может проверить SQLite и создать копию через значок сервера. Она появится в `ATLAS_DATA/backups` после проверки SQLite, внешних ключей и хешей вложений. Панель ограничена пятью файлами. Автоматической перезаписи нет. Перенесите проверенную копию на отдельный защищённый носитель. Метка присутствия проверяет размер и путь, а не повторный хеш. Время успеха и ошибки относится к локальному журналу обслуживания в `operations.sqlite3`. Сеансы и журнал не восстанавливаются.

**EN** Use the server icon as owner to check SQLite and save a verified copy under `ATLAS_DATA/backups`. No automatic pruning. At five copies move an independently verified one off the application disk. A present flag checks file location and size only. Backup completion checks SQLite integrity, foreign keys and attachment hashes. The operations ledger and sessions stay on the original host. Use a local filesystem with atomic rename on Windows or hard-link support on Linux. An interrupted copy can leave a hidden partial file. Do not use it for recovery.

**Pilot rehearsal on 0.7.0** · Use the original approved dedicated origin, an empty private destination, no provider configuration and a matching trusted backup. The origin marker is created before publishing the recovered database. Verify the paused state. Follow [the service procedure](PILOT.md) for the actual cutover.

```sh
export ATLAS_DATA="$HOME/atlas-pilot-rehearsal"
export ATLAS_PILOT=1
export ATLAS_ORIGIN="$approved_private_origin"
unset ATLAS_CONNECTIONS
python3 -B storage.py restore "$verified_backup" --pilot-origin "$ATLAS_ORIGIN"
```

**Пилот** · Для пробного восстановления задайте исходный согласованный HTTPS-адрес, путь к проверенной копии и пустую закрытую папку. Команда закрепляет маркер пилота до публикации БД. Проверьте паузу и идентификаторы карточек. Порядок переключения службы приведён отдельно в [инструкции](PILOT.md).

## Calendar identity / Идентификаторы календаря

The event history preserves UIDs and revisions. A backup predating an export lacks that new history. Compare imported calendar entries before exporting again after rollback. See [Calendar](CALENDAR.md).

UID и номера версий хранятся в журнале БД. При возврате к копии до выгрузки последующие события и их номера будут отсутствовать. Перед повторным импортом сверьте состояние календаря.
