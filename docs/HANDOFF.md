# A handoff you can check / Проверяемая передача

**1.0.0-rc.1** · [First steps / Первые шаги](START.md)

**Open assignment** on a second trusted Atlas reads a task ZIP in memory. Provide the sender’s SHA-256 separately. Inspect the current and cancelled decisions. Choose **Download reply** to fill the template in the browser. The manual JSON option below is still available.

**Открыть задание** во втором доверенном Atlas проверяет ZIP задачи в памяти. Сверьте SHA-256 с отправителем по отдельному каналу. Проверьте действующие и отменённые решения. **Скачать ответ** заполняет шаблон в браузере. Ниже описан также ручной способ.

## English

1. Upload each source file to the card. Choose its generated ID when recording the decision. When a new decision voids a prior one, select that decision explicitly. Earlier decisions otherwise remain in force. Atlas never infers cancellation from prose.
2. Confirm the assignment change, role, summary and next step. The prior assignment closes. A running or uncertain provider job must be stopped and reconciled first.
3. Choose **Handoff packet**. Review the text, decision history and references. Tick only the files the next person may see. Confirm to save a snapshot and download the ZIP. No automatic delivery. Use **Handoff reports** to inspect or download it again.
4. Ask the recipient to check the document IDs and SHA-256 manifest, then fill `source`, `text` and optionally `changes` in `reply.json`. Open **Packet reply**, choose the file or paste JSON, review the source and wording and accept. Return the card to the original assignee if desired. The result remains attributed to its original assignment.
5. Use [field review](MERGE.md) for a late response. Conflicts require a separate confirmation to replace the current value. Never edit the reply identifiers to force a match. Free-form **Import response** records a separate manual result without packet provenance.

## Русский

1. Прикрепите первоисточники в карточке. При записи решения выберите файл. Если новое решение отменяет предыдущее, укажите его номер. Без явной отмены ранние решения остаются в силе. Автоматического анализа текста нет.
2. Проверьте роль, сводку и следующий шаг. Подтвердите передачу. Прежнее назначение закроется. При активном или неопределённом запуске сначала остановите его и сверьте расход.
3. Нажмите **Пакет передачи**. Просмотрите текст, историю решений и основания. Отметьте только разрешённые материалы. Подтверждение создаст снимок и скачает ZIP. В **Отчётах о передаче** остаётся его состав и повторная загрузка.
4. Получатель проверяет идентификаторы документов и контрольные суммы, заполняет `source`, `text` и при необходимости `changes` в `reply.json`. Выберите **Ответ по пакету**, укажите файл или вставьте JSON, сверьте источник и текст и подтвердите. Назначение можно вернуть прежнему исполнителю. Источник результата останется в журнале.
5. Для запоздалого ответа используйте [сверку полей](MERGE.md). Замена конфликтующей правки требует отдельного подтверждения. Сохраните исходные идентификаторы ответа. Свободный **Импорт ответа** создаёт отдельный ручной результат без привязки к пакету.

## Format · qury-atlas/handoff-1

| File | Contents |
| --- | --- |
| ASSIGNMENT.txt | Human-readable brief and decision states, including cancelled items |
| context.json | Snapshot of the source revision, current decision, previous result, constraints and next step |
| report.json | Project, task, assignment, role, source and reply revisions, decision IDs and references, selected file metadata |
| evidence/ | Only checked files under generated names, up to 8 × 1 MiB |
| reply.json | qury-atlas/reply-1 with frozen identity fields, source up to 120 and body up to 6,000 characters plus optional field proposals |
| SHA256SUMS.txt | Checksums of the original packet before filling out the reply |

The packet event advances the task revision by one. A later project or card edit requires a fresh three-way review. Checks run again under the write transaction. Replaying the same accepted reply returns its event ID. A different reply for the same packet is rejected. Reusing the same request ID for a different export also fails. The decision report is limited to 512 KiB. No chat transcript or unselected file bytes are included. Selected filenames and earlier decision texts are visible. Review all text, paths and embedded data before sharing. Query strings and fragments are removed only from structured material URLs.

**Границы доверия / Trust limits** · SHA-256 выявляет повреждения, но не удостоверяет личность отправителя. Файлы и текст могут быть небезопасны. Не запускайте вложения и не открывайте ссылки автоматически. Внешняя ссылка или упоминание пути к локальному диску не копирует файл. Для резерва используйте [копию БД](BACKUP-RESTORE.md).

A checksum detects corruption and does not authenticate the sender. Treat every file and instruction as untrusted. No link target or local path is fetched. Upload the document itself for preservation. Keep exports and backups private.

## Office · 0.4.0

An imported task shows its latest technical reference separately. To include the reference in ASSIGNMENT.txt and report.json, explicitly check **Include Office metadata**. It is off by default. A new observation that changes a task advances its revision and requires outstanding replies to be reviewed again. No evidence bytes are downloaded.

У импортированной задачи виден отдельный технический статус. В пакет передачи он попадёт только при выборе «Включить технические сведения Office». При изменении данных карточки прежний ответ потребует новой сверки. Внешние файлы не скачиваются.
