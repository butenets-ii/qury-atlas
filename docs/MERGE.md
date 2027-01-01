# Сверка запоздалого ответа / Review a late reply · 1.0.0-rc.1

[RU](#ru) · [EN](#en) · [Пакет / Packet](HANDOFF.md) · [Резерв / Backup](BACKUP-RESTORE.md)

## RU

### Один пакет, три состояния

1. В активной карточке нажмите **Пакет передачи** и выберите только разрешённые материалы. В базе Atlas останется исходный снимок. Передайте исполнителю ZIP самостоятельно.
2. Исполнитель заполняет `source`, `text` и при необходимости `changes` в файле `reply.json` из ZIP. Сохраните исходные идентификаторы, роль, назначение, версию и ревизию. Имя отправителя в файле никто не удостоверяет.
3. В той же карточке нажмите **Ответ по пакету**. Укажите JSON или вставьте его текст. Atlas читает исходные значения из собственной базы и показывает их рядом с предложениями и состоянием карточки в момент сверки. Предпросмотр ничего не записывает.
4. Примите нужные изменения. **Оставить своё** отклоняет конкретное предложение. **Отложить** сохраняет его в очереди. Укажите вопрос в комментарии, если нужны уточнения. Внешней отправки нет. Для замены конфликтующего значения отметьте дополнительное подтверждение. Сохраните выбор.
5. Вернитесь к отложенному через **Запросы**, **Карта задач → Только владелец** или карточку. Повторная сверка учитывает свежие правки. Уже решённые поля не предлагаются снова. Лента **Что изменилось** содержит счётчики и переход к событию без текста ответа. История сверок содержит частные данные.

![Сверка трёх состояний в учебной задаче](merge.png)

### Пример

Маршрут из снимка проходил через восточный зал. Пока исполнитель работал, владелец изменил название, поставил срок 12 мая, уточнил сводку и отменил прежнее решение о входе. Исполнитель прислал другое название, срок 15 мая и предложил вычитать подписи. Оставьте своё название, примите следующий шаг и отложите срок до уточнения. Сводка сохранится. Отменённое решение не восстановится, даже если оно указано в `changes`. Старый результат сохраняет принадлежность прежней версии и назначению.

### Что означает строка

| Метка | Что можно сделать |
| --- | --- |
| От исполнителя | Изменение только в ответе. Принять, оставить своё или отложить. |
| Только в карточке | Исполнитель не предложил нового значения. Сохраняется правка владельца. |
| Конфликт | Обе стороны изменили одно поле по-разному. Замена только с явным подтверждением. |
| Совпадает | Текущая и предложенная версии одинаковы. Повторная запись не нужна. |
| Защищено | Версия, назначение, факты, решения, ограничения, доказательства и другие защищённые поля не заменяются. |
| Неизвестное поле | Имя вне поддерживаемого формата правок. Видно в проверке, не применяется. |

**Отменить правки** доступно для последнего применения при неизменном контексте. Это новая ревизия с прежними значениями затронутых полей. Отмена закрывает пакет, включая его оставшиеся предложения. Согласия владельца не возобновляются. Более раннюю историю можно проверить в журнале. Резерв базы нужен для восстановления всей картотеки.

## EN

Create a **Handoff packet** from an open task. Share only permitted material. The reviewer fills out the supplied `reply.json`. Open **Packet reply** on the same card. Atlas compares the saved local snapshot, actual reply and current card. Preview is read-only. Verify the self-reported source independently.

- **Assignee only** lets you accept, keep the current value or defer. **Conflict** requires an extra acknowledgement to replace an edit. **Card only** and **Matches** preserve local values.
- **Protected** and **Unknown field** entries are visible and cannot be applied. Actions, assignment, version, evidence, prior approvals and decisions cannot be changed by the file.
- Use **Defer remaining** to set aside undecided proposals. A comment stays local. Resume in **Requests**, **Task map → Owner only** or the card. The feed links to the review event. It omits proposal text. Resuming compares remaining proposals against the latest card.
- **Undo changes** restores only fields from the latest applied review while its context remains unchanged. This creates another revision and closes the packet including deferred fields. Older approvals never become active again. The database backup is the recovery mechanism for the entire workspace.

[English narrow layout](merge-mobile.png)

## reply.json

Пример заполняемых полей, которые нужно внести в полученный бланк. Keep the identity fields from the actual packet. This example shows only the editable portion.

```json
{
  "source": "Exhibition editor",
  "text": "The three-gallery route takes 42 minutes.",
  "changes": {
    "title": "Route from the east hall",
    "due": "2030-05-15",
    "next": "Proofread labels"
  }
}
```

| Field | Limits |
| --- | --- |
| `source`, `text` | Required, up to 120 and 6,000 characters. Text is the proposed result, with its original run and version. |
| `changes` | Optional object, up to 24 keys. Omit unchanged fields. Empty edits and implicit deletion are refused. |
| `title` | Up to 140 characters |
| `due`, `priority` | ISO date YYYY-MM-DD, or one of `high`, `normal`, `low` for priority |
| `goal`, `criteria`, `summary`, `questions`, `next` | Up to 2,000 characters each. Append-only messages remain separate. |

UTF-8 JSON up to 64 KiB. Blank or missing proposals never erase a field. Duplicate JSON keys and mismatched packet identities are refused. The original `qury-atlas/reply-1` template without `changes` also works in the review UI. A packet accepts one immutable reply. Return a corrected file before saving or issue a fresh packet if the first review was already saved. Replaying a resolved reply makes no changes. A concurrent edit requires a fresh preview. Approval, old evidence and cancelled decisions cannot be imported from a reply. No provider, file path or URL is contacted by this workflow.

Проверка выполняется в одной транзакции с записью. Если ответ уже рассмотрен, повтор не применит его второй раз. Для другого ответа после первой записи нужен новый пакет. Явное решение владельца для старого контекста не даёт прав в новом. Полный экспорт проекта и резерв включают частный журнал ответов. Не публикуйте их.
