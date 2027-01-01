# Решения владельца / Owner decisions · 1.0.0-rc.1

## Как запросить решение

В активной карточке нажмите **Решение требуется**. Заполните вопрос за назначенного исполнителя или нажмите **Бланк JSON**. Исполнитель может заполнить бланк вне Atlas и передать его владельцу. Владелец нажимает **Проверить файл**, сверяет текст, границы, версию и источник и только затем нажимает **Записать запрос**. Просмотр ничего не записывает. При подмене версии или после изменения задачи нужен новый бланк.

В разделе **Запросы** (`#requests`) выберите проект или статус. Поиск учитывает вопрос, действие, границы, версию, роль и идентификаторы. Нажмите на строку для перехода к точному запросу. Владелец может принять ровно один вариант, отклонить вопрос или запросить уточнение. Для отказа, уточнения и повторной подачи нужен комментарий. Для отмены используйте **Отозвать**. Прежние варианты, выбор и комментарии доступны в **Истории запроса**. После отказа или отзыва можно открыть новый вопрос. Одновременно в карточке рассматривается один вопрос.

**Карта задач → Только владелец** показывает вопросы, ждущие ответа. При наличии отдельного шага, который можно делать независимо, задача может также появиться в **Можно продолжать**. Сначала проверьте источник и границы такого шага. Блокировка задачи, активное исполнение или незакрытая зависимость исключают эту подсказку. В ленте **Что изменилось** виден статус на момент события. Текущее состояние проверяйте в карточке. Прочтение ленты не подтверждает запрос.

Согласие касается только выбранного варианта и указанного объёма в этой версии. Изменения карточки, включая заметку или передачу другому профилю, правка проекта, изменение родительской задачи или зависимостей могут сделать его устаревшим. Тогда нажмите **Подать заново**, сверьте все поля, запишите основание повторной подачи и получите новое решение. Смена состояния не меняет назначение или основной текст решения в картотеке. Atlas не запускает модель и не выдаёт внешних разрешений. Ни файл, ни согласие не являются поручением на оплату.

## How to use it

On an open, idle task, choose **Request decision**. Record an assignee's question manually or send a **Blank JSON** form to the assignee. Choose **Review JSON** and verify the source, scope and evidence before **Record request**. Preview is read-only. The file carries no permission. Its author is unverified.

Open **Requests** (`#requests`), search by question, project, action, scope, role, version or ID and filter by status. Open the exact question. Accept one option, reject with a reason, ask for detail or withdraw. Clarification and resubmission require comments. Request history preserves prior proposals, selections and comments. A rejected or withdrawn request allows a new one. Only one question is under review on a card at a time.

**Task map → Owner only** shows requests waiting on the owner. **Ready to continue** can also show an independent step when the card has no active run, known blocker or unfinished dependency. Check the source before acting. The change feed shows status at the time, without proposal text. Read markers have no effect on decisions.

A decision covers only the selected option and recorded scope at the reviewed revision. A task change, note, handoff, project edit or a change to a parent or prerequisite may invalidate it. Choose **Resubmit**, check every field, explain the change and obtain a fresh answer. Approval does not alter the assignment or the card's ordinary decision field. It cannot grant credentials, authorize spending or start external work.

## Бланк / Offline form

Сохраните `format` и `context` без изменений. Меняется только `proposal`. Ниже показан пример содержимого этого поля. Бланк содержит ID, версию, роль и профиль. Передавайте его только доверенному исполнителю.

Keep `format` (`atlas-owner-request/1`) and `context` unchanged. Replace only `proposal`, for example with the object below. Share forms only with a trusted assignee. They include IDs, version, role and profile.

```json
{
  "question": "Which entrance should we use for the rehearsal?",
  "arguments": "East is quieter. West shortens the walk.",
  "alternatives": ["East", "West", "Meet in the lobby"],
  "consequences": "East adds five minutes. The lobby has limited space.",
  "action": "Mark the starting point on the draft route",
  "scope": "One rehearsal only. No change to public signs.",
  "evidence": "Floor plan, demo revision 3",
  "independent": "Proofread the exhibit labels"
}
```

UTF-8 JSON · ≤ 32 KiB · 2–5 distinct single-line options of up to 300 characters. `independent` is optional. Evidence is plain text. No attachment is fetched. Duplicate keys, mismatched contexts and unexpected fields are refused. The file cannot contain an answer. Keep confidential data and secrets out of it.

## Проверка и хранение / Validation and storage

SQLite schema 3. The server checks project membership, owner, task, run, revision, proposal step and related task state in the same write transaction. A successful action appends one `ownerRequest` event. Retry or a competing answer returns HTTP 409. Refresh the task and inspect the outcome. Reopening a prior choice does not replay it. Request details stay out of the feed and standard task briefs. The owner’s full project export (`timeline.json`) and backups contain private history. Protect both.

Запросы хранятся в журнале SQLite, схема 3. Одновременный или повторный ответ возвращает HTTP 409. Обновите карточку и проверьте историю. Полные данные находятся в резерве и в журнале экспорта проекта, их нельзя публиковать. Краткие задания не получают эти запросы автоматически. Для отката на 0.7.0 используйте прежнюю версию и резерв до обновления в отдельной папке.

[Backup and restore](BACKUP-RESTORE.md) · [Architecture](ARCHITECTURE.md) · [Security](../SECURITY.md)
