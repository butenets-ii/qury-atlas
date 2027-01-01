# Проверка резерва / Test restore · 1.2.0

[Русский](#ru) · [English](#en) · [Лимиты / Limits](#limits)

**1.2.0** · После восстановления и запуска отдельной копии проверьте текст результата и снимок в истории карточки. Для отката на 1.1.0 используйте [полный резерв до обновления](BACKUP-RESTORE.md) и соответствующий комплект 1.1.0. Схема SQLite 3 сохранена.

After starting a separate restored copy, check the result text and snapshot in task history. To roll back to 1.1.0 use the [full pre-upgrade backup](BACKUP-RESTORE.md) with the matching 1.1.0 release. SQLite schema 3 is unchanged.

## RU

**Результат пробы** — Atlas открыл отдельный экземпляр базы и прочитал проекты. Рабочая база остаётся на месте. Успешная проба не подтверждает, что копия содержит последние изменения. Сверьте время и показатели в двух столбцах.

1. Войдите через штатный запуск владельца. Откройте **Состояние Atlas** кнопкой с изображением сервера. Если резервов нет, нажмите **Создать копию**. Файл в той же папке данных не спасёт при потере диска. Сохраните независимую копию и её SHA-256 в защищённом месте.
2. Откройте **Пробное восстановление**. В списке доступны только созданные из панели файлы с успешной записью в журнале. Сверьте время и хеш. Нажмите **Проверить**. Файлы нельзя загружать на сервер через эту форму.
3. Сверьте отчёт. На примере ниже в копии четыре карточки, а в рабочей базе уже пять. Пятая карточка останется только в рабочей базе. Даже если числа равны, тексты могут отличаться. **Скачать отчёт** сохраняет частную JSON-сводку без текстов карточек, содержимого вложений, сеансов и кода подтверждения.
4. Если достаточно проверки, закройте окно. Временная база удаляется. Журнал обслуживания хранит результат отдельно от истории проектов. В случае ошибки остановитесь, сохраните оригинал и проверьте другую копию. При потере связи сначала перечитайте состояние и журнал.

![Сравнение учебного резерва с рабочим экземпляром](recovery.png)

### Когда нужен откат

- **Подготовить откат** — отдельное подтверждение. Atlas повторно проверяет исходный резерв и состояние рабочей базы. После любой записи или перезапуска нужна новая проба. Если имеются незавершённые или неопределённые запуски в рабочем экземпляре, сначала сверьте их.
- Готовый файл всех проектов находится в `rollback-ready/atlas.sqlite3` внутри каталога данных. Сохраните контрольную сумму из отчёта. Сумма подготовленного файла отличается от исходной из-за паузы и служебных событий. В папке есть квитанция `RECOVERY.json`. Она помогает проверить неизменность, но сама нуждается в защите. Atlas сохраняет одну папку и не перезаписывает её. Перед следующей подготовкой оператору нужно сохранить её отдельно.
- Приложение продолжает использовать рабочую базу. Для реального переключения запланируйте остановку, сделайте новый резерв более поздних правок и сохраните старый код. Проверьте подготовленный файл по сохранённому хешу. Выполните [штатное восстановление](BACKUP-RESTORE.md) в **новый пустой каталог** без подключений, выбрав подготовленный файл как источник. Не заменяйте открытые файлы SQLite. Пилоту нужна прежняя привязка `--pilot-origin` по [инструкции](PILOT.md). Отдельная подготовленная папка не содержит маркера пилота.
- В новом экземпляре проверьте роли, активные и отменённые решения, историю срока и скачайте одно известное вложение. Сверьте возможные расходы до снятия паузы. Для возврата к версии 0.10.0 используйте её собственный код и резерв, созданный до обновления. Сохраните более позднюю базу отдельно.

### Копия на другом носителе

Для **своей доверенной** резервной копии SQLite используйте команду ниже. Вместо FILE укажите путь в кавычках, вместо HEX — заранее сохранённую сумму из 64 шестнадцатеричных символов. Команда не требует запущенного Atlas и не подготавливает переключение. Код возврата 0 означает успешную проверку. Не используйте базу работающего приложения или файл с сопутствующим журналом SQLite.

```sh
python -B recovery.py check FILE --sha256 HEX
```

## EN

**What success means** — Atlas started an isolated database instance and read the restored projects. The current workspace stays active. Check the date and compare the two columns before making a recovery decision.

1. Open **Atlas status** using the server button while signed in as owner. Choose **Create backup** if needed. Keep a second copy and its digest on protected independent storage.
2. Select **Test restore**, verify the timestamp and checksum, then press **Test**. Only successful managed backups in this installation's operations ledger can be selected. The dashboard accepts no database uploads or custom paths.
3. Review the backup and live counts. The sample backup has four tasks. The fifth was created later and exists only in the working database. Equal counts can hide edits. **Save report** downloads a private JSON summary without card text, attachment bytes, sessions or the confirmation seal.
4. For a check only, close the dialog. The temporary instance is removed. A separate operations ledger records the outcome. On failure keep the original and inspect another backup. If disconnected, check the ledger and prepared folder before retrying.

<img src="recovery-mobile.png" width="320" alt="English test restore summary with later changes highlighted">

### Preparing a rollback

**Prepare rollback** is the separate confirmation. Atlas rechecks the input, repeats the restore and compares the live database to the reviewed state. After writes or a restart, test again. Reconcile active or uncertain jobs before preparing a rollback.

The paused output for all projects is `rollback-ready/atlas.sqlite3` under the data directory. Preserve its SHA-256 separately. Pausing and recording recovery events change the output checksum. Protect the accompanying `RECOVERY.json` receipt. Atlas refuses an occupied destination. The operator should preserve that directory separately before preparing another copy.

Activation remains an operator action. Arrange a stop, preserve a fresh backup of the current work, verify the prepared file and [restore it](BACKUP-RESTORE.md) into a **new empty directory** without provider configuration. Never replace an open SQLite file. For a [private pilot](PILOT.md) pin the original approved origin using `--pilot-origin`. Prepared directories carry no pilot marker. Check permissions, decision history, deadlines and a known attachment. Reconcile possible costs before resuming. To return to 0.10.0, pair its code with its own pre-upgrade backup.

For a trusted independent SQLite backup run `python -B recovery.py check FILE --sha256 HEX` from the release directory. Use a quoted filename and the 64-digit digest saved at backup time. The offline command needs no running server and leaves no prepared database. Exit status 0 indicates success. Never point it at an active SQLite file or a database with sidecar journals.

## Limits

| Проверка / Check | Условия / Conditions |
| --- | --- |
| Вход / Input | Standalone SQLite · schema 1, 2 or 3 · ≤ 256 MiB · no WAL, SHM or journal files |
| Место / Space | At least 3 × source size + 64 MiB free in the temporary workspace |
| База / Workspace | 250 projects · 2,500 tasks · 50,000 original events |
| Проект / Per project | 500 tasks · 10,000 original events · 2,000 snapshots · 3,000 assignments · 3,000 jobs · 256 files, 1 MiB each and 32 MiB total · 8,388,608 characters across task and snapshot documents and event text and metadata |
| Процесс / Worker | 45 s · no listener · isolated Python · stock SQLite restore · no provider configuration · one managed operation at a time |

**RU** Копия открывается только после сверки SHA-256. Проверяются схема SQLite, внешние ключи, ссылки между задачами одного проекта, назначения, цепочки решений и контрольные суммы вложений. Исходные записи сравниваются с восстановленными до выдачи отчёта. Служебные события восстановления в колонку исходной копии не входят. Прерванные запуски переходят на ручную сверку. Превышение лимита означает, что автоматическая проверка не завершена. После аварийного завершения процесса могут остаться закрытые каталоги `.restore-check-*`. Не публикуйте их. SHA-256 не подтверждает автора. Используйте только доверенные резервы. Проба не проверяет сетевой вход, внешние файлы и настройки провайдеров.

**EN** Atlas checks SHA-256 before opening a snapshot. It validates the SQLite schema and foreign keys, project-local links, assignments, decision chains and attachment hashes. Existing records are compared with the restored rows. Maintenance events are excluded from the original counts. Interrupted jobs require manual reconciliation. Exceeding a limit leaves the rehearsal unverified. A hard crash can leave private `.restore-check-*` directories. Keep them protected. SHA-256 cannot authenticate the author. Use trusted backups only. A rehearsal does not verify network access, linked external files or provider settings.
