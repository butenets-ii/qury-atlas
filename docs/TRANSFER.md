# Перенос одного проекта / Transfer one project · 1.2.0

**RU** Выберите один основной экземпляр. Перенос не синхронизирует проекты. Изменённый пакет с уже существующим ID вызывает конфликт. Для обмена одной задачей используйте [пакет передачи](HANDOFF.md). Предел в 500 задач включает архив.

**EN** Keep a single primary instance. A changed package with an existing ID conflicts. There is no sync. Use a [handoff packet](HANDOFF.md) to exchange a single assignment. Archived tasks count toward the 500-task limit.

[Русский](#ru) · [English](#en)

## RU

**Задача** — добавить один проект в другой Atlas, сохранив его историю и оставив исходный экземпляр на месте. Используйте две установки 1.2.0 в разных каталогах данных. Для пробы подойдёт новый пустой получатель с `ATLAS_EMPTY=1` и другим свободным портом. Войдите как владелец. Для двух локальных установок используйте разные профили браузера, поскольку cookie одного хоста могут быть общими для разных портов.

До экспорта проверьте текст результата [локальной модели](LOCAL-MODEL.md) и снимок в истории. Лимит успешных запросов на проект не переносится. На принимающей стороне он начинается с нуля.

1. Завершите или сверьте запуски. В проекте выберите **Перенести проект**. Сверьте ID, редакцию, число задач, решений и список вложений. Внешние пути и URL останутся текстом. Если файл нужен в копии, загрузите его в карточку до экспорта. «Отчёт ZIP» предназначен для чтения. ZIP одной задачи, резерв SQLite и снимок Office для импорта проекта не подходят.
2. Проверьте всю историю и вложения. Архив содержит их открытым текстом и исходными байтами. Проверка блокирует некоторые известные ключи и контакты, но не распознаёт все имена, адреса и содержимое PDF или изображений. Если есть сомнения, отмените экспорт. Явно подтвердите состав и нажмите **Скачать частный ZIP**. Не выкладывайте архив на GitHub.
3. Перенесите файл по закрытому каналу. Получите SHA-256 всего ZIP отдельно от файла у доверенного отправителя. На главной странице получателя нажмите **Импорт проекта**. Выберите неизменённый ZIP, вставьте полученную сумму и нажмите **Проверить пакет**. Проверка читает файл на выбранном экземпляре Atlas без записи проекта. Сверьте сведения с отправителем.
4. Для нового проекта подтвердите состав и выберите **Создать резерв и перенести**. Запишите имя и SHA-256 резерва. Проверьте историю срока, действующее и отменённое решения, скачайте одно вложение и сравните байты. Проект добавляется на паузе с нулевым бюджетом, в ручном режиме, с доступом только владельцу. Прежние одобрения остаются историей. Новое действие требует нового согласования.

![Сверка на принимающей стороне](transfer.png)

| Предпросмотр | Действие |
| --- | --- |
| Новый проект | Добавление после резерва и подтверждения. |
| Уже есть в Atlas | Совпадение с содержимым или квитанцией. Повтор ничего не меняет. |
| Конфликт | Другая версия проекта, занятый идентификатор или привязка Office. Автоматической замены нет. Для сверки используйте отдельный пустой экземпляр. |
| Настроены подключения | Выберите изолированный получатель без `ATLAS_CONNECTIONS`. Не меняйте настройки рабочих провайдеров ради импорта. |
| Проверка не пройдена | Сверьте версию, источник, лимиты и целостность. Запросите новый исходный ZIP. Не перепаковывайте его. |

**Откат.** Перед первой записью Atlas создаёт проверенную копию всей целевой базы в подкаталоге `backups` каталога данных. Если нет места или уже есть пять управляемых копий, перенос прервётся. Перенесите проверенные резервы в защищённое хранилище. Сбой записи отменяет всю транзакцию. Резерв и журнал операций могут остаться. После обрыва заново проверьте пакет. Для возврата к состоянию до импорта [восстановите копию](BACKUP-RESTORE.md) в пустой каталог. Это возврат всех проектов на момент копии. Сохраните более позднюю базу отдельно.

## EN

**Goal** — add a single project to a second Atlas without removing the original. Use two 1.2.0 instances with independent data directories. For a trial, initialize the destination with `ATLAS_EMPTY=1` and a different free port. Sign in as owner. Use distinct browser profiles on the same host because ports can share cookies.

Before exporting, review the [local model](LOCAL-MODEL.md) result text and snapshot in the history. The project limit for successful requests does not transfer. It starts at zero on the destination.

1. Finish or reconcile runs. Choose **Transfer project**. Check the ID, revision, task counts, decisions and attachment list. Paths and links remain text. Upload required files to cards before export. Report ZIPs, handoff packets, SQLite backups and Office snapshots serve different purposes.
2. Review all history and files. This unencrypted ZIP contains full text and uploaded bytes. Filtering covers some credential patterns and contact details. Names, addresses and information inside PDFs or images can escape detection. Cancel if in doubt. Confirm the review, choose **Download private ZIP** and keep the archive out of public repositories.
3. Use private storage and obtain the whole ZIP SHA-256 from the trusted sender separately. On the destination home page choose **Import project**. Select the original ZIP, enter the expected digest and select **Check archive**. The receiving instance reads the file for preview without creating a project. Compare the summary with the source.
4. Only a **New project** can be added. Confirm, choose **Back up and import**, then record the backup filename and digest. Check due date history and past decisions. Download an attachment and compare its bytes. The project starts paused, manual, owner-only and with a zero budget. Prior approvals remain historical. Request fresh approval before proceeding.

**Already in Atlas** means a match or an unchanged receipt. Repeating the operation is a no-op. **Conflict** blocks overwrites of local edits, IDs or Office bindings. To compare versions, use another empty workspace without `ATLAS_CONNECTIONS`. Keep existing provider settings intact. If validation fails, check the source and limits and request a fresh original export.

<img src="transfer-mobile.png" width="320" alt="Import preview with the same synthetic project on a narrow screen">

**Recovery.** Before writing, Atlas backs up the entire destination database under its data directory in `backups`. Low space or five existing managed backups block import. Keep verified backups in protected storage. A failed transaction rolls back project writes. The backup and operations record may remain. After an interruption, preview again. To undo a committed import [restore](BACKUP-RESTORE.md) into an empty directory. This restores every project to the backup time. Preserve the newer database separately.

## Формат и лимиты / Format and limits

- `qury-atlas/project-1` · Canonical uncompressed ZIP. UTF-8 `manifest.json` records project ID, byte size and SHA-256 of `project.json` and every `files/F-XXXXXXXXXX.bin`. Names contain ten uppercase hex digits. The importer checks exact members, JSON, references, attachment hashes and canonical bytes in memory. It never extracts input paths. SHA-256 detects changes. Authenticate the sender independently.
- Проект, карточки, вложения и пакеты сохраняют ID. События получают номера принимающей базы. Квитанция хранит соответствие изменённых номеров. Ссылки на решения обновляются. Сеансы, полномочия, отметки прочтения, ключи, настройки провайдеров и URL подключения Office остаются в исходной системе.
- Project, task, attachment and packet IDs survive. Journal numbers are local to each database. The receipt records remapped numbers, and decision references follow them. Sessions, grants, read cursors, credentials, provider settings and the configured Office URL stay behind. Technical source references and history travel with the project.
- ZIP ≤ 37 MiB · JSON ≤ 4 MiB · 256 вложений / attachments ≤ 1 MiB each, ≤ 32 MiB total · 500 задач / tasks · 2,000 снимков / snapshots · 3,000 назначений / runs · 3,000 jobs · 10,000 событий / events. Оставьте место для квитанции и перенумерации. Allow room for the receipt and remapped references.
- Проверка / Check · `python -B tests/check_transfer.py` · Windows + Edge · `python -B tests/check_browser.py --transfer`.
