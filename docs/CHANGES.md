# Что изменилось / What's changed

[Обзор / Review](../tests/preview-changes.png) · [Узкий экран / Narrow screen](../tests/preview-changes-mobile.png) · [Фокус / Focus](../tests/preview-focus.png)

## Русский

1. Откройте **Что изменилось**. Список показывает число непрочитанных событий по каждому доступному проекту, включая архивные. Откройте проект. До первой отметки доступны значимые события с начала его истории. Переход на страницу не сдвигает отметку.
2. Просмотрите до 50 самых ранних непрочитанных записей, сгруппированных по дню устройства. Поиск и фильтры по категории и источнику работают в текущей порции. Одно событие может менять несколько полей, в счётчике оно учитывается один раз. Название карточки ведёт к соответствующей записи. Общая запись Office ведёт на вкладку Office проекта. Полная история доступна через **Весь журнал**.
3. Снимите фильтры и выберите **Отметить прочитанным** под списком. Это явное подтверждение всей показанной порции, включая строки, до которых вы могли не прокрутить экран. Оставшиеся и поступившие позже события появятся в следующей порции. **Обновить** запрашивает новый список без отметки. После перезапуска откройте список заново.

Лента отражает создание и правку карточек, статусы и блокеры, смену вопросов, зависимостей, назначений, сроков и приоритетов, решения, добавление вложений, итоговые записи запусков и полученные снимки Office. Метки различают отмену с номером заменившего решения, предыдущее решение без отмены, несовпадение версии и актуальное решение. Статус определяется на момент загрузки. В ленту не входят обычные сообщения, служебные снимки контекста, создание календаря и техническое обслуживание. Ручное внесение результата не означает вызов модели.

**Фокус на сегодня** на карте задач рассчитывается по актуальным доступным карточкам с учётом поиска и фильтров. Выберите одну из групп вместо периода. Внимания требуют наступивший срок, блокер, открытый вопрос, результат на проверке, расхождение версии или неясный итог запуска. В группе ожидания указаны ID незавершённых обязательных зависимостей. Задача может входить в обе группы. «Можно продолжать» означает, что нет известных причин для проверки, незакрытых зависимостей и блокировки исполнения. Решение о продолжении остаётся за человеком. Это не разрешение на запуск. Остановка автоматизации по проекту или глобально остаётся в силе.

**Приватность.** Метки видны только соответствующему пользователю. Права проверяются при чтении и подтверждении. В метаданные ленты не входят содержание решений, переписка, имена и содержимое файлов, пути, ключи, частные URL или исходное тело Office. Для переходов интерфейс использует названия из доступной картотеки. Считайте названия проектов и карточек приватными, не помещайте в них секреты. Лента не рассылается. Загрузка разрешённого файла Office остаётся ручной.

**Хранение.** Версия 0.7.0 добавляет таблицу reviews в схему SQLite 3. Резерв БД включает отметки, экспорт проекта не содержит их. Старая резервная копия может снова показать уже прочитанные события. Восстанавливайте совместимым кодом в пустой каталог по [инструкции](BACKUP-RESTORE.md).

## English

1. Select **What's changed** to see unread counts for projects you can access, including archived ones. Open just one. Before the first acknowledgement the eligible history starts at the beginning. Merely viewing a page advances nothing.
2. Review up to 50 oldest unread entries grouped by local device day. Search, type and source filters apply to this batch. An edit can match several categories and counts once. A card link highlights the corresponding entry. Office batch links open that project's Office tab. Choose **Full history** to see the complete activity log.
3. Clear filters and select **Mark as read** below the list. This confirms the entire displayed batch, including any rows you might not have scrolled to. Later arrivals and remaining entries stay unread. **Refresh** loads a new snapshot without acknowledging it. Reopen the list after restarting the service.

The view includes card changes, status and blocker transitions, question edits, dependencies, assignments, deadlines, priorities, decisions, attachments, recorded results and Office snapshot reviews. Decision labels distinguish explicit cancellation with the replacing ID, earlier decisions, version mismatches and current decisions at load time. Ordinary messages, context snapshots, calendar downloads and maintenance events are outside this feed. Manual results do not imply a model run.

**Today's focus** uses current authorized cards and the active project, search and task filters. Select a group instead of a date range. Attention includes due or overdue dates, blockers, open questions, pending reviews, mismatched decision versions and uncertain run outcomes. Waiting lists unfinished required tasks. Both groups can apply. Ready means no known review need, unresolved prerequisite or execution lock. A person chooses whether to proceed. No worker is launched. Global and project execution pauses remain in effect.

**Privacy.** Read markers are per principal and project. The API checks grants during both listing and acknowledgement. Feed metadata omits free text, decisions, correspondence, file names and contents, paths, keys, private URLs and raw Office input. Navigation displays labels from the authorized board. Treat names as private and keep secrets out of them. No notifications are sent. Office files are still imported manually.

**Storage.** SQLite schema 3 adds reviews. Markers are included in database backups and excluded from project exports. Older backups can bring unread entries back. Use the matching version and an empty destination for [recovery](BACKUP-RESTORE.md).

## API

- `changes` with no project returns project counts and review times for the current principal. Provide `p` to receive a batch in `selected.rows` and a process-bound receipt. There is no global acknowledgement endpoint.
- `markChanges` requires that same project, the receipt fields and `confirmed: true`. The receipt is bound to the principal, project, old cursor and the exact last event ID shown. Retrying a completed batch is harmless. A stale or invalid receipt requires refresh. Neither operation rewrites the event log.
- Run `python -B tests/check_changes.py` for the offline check. On Windows with Edge, `python -B tests/check_browser.py --changes` exercises the isolated application through its launcher.

## 0.8.0

**RU** Фильтр «Запросы решений» показывает статус в момент записи. За текущим статусом перейдите к карточке. В ленте нет вопроса, доказательства или комментария. Автор файла не проверен.

**EN** Decision requests show the state at the time of the event. Open the task for the current state. The feed omits question, evidence and comment text. File authors are unverified.

## 0.9.0

**RU** «Сверка ответа» показывает числа принятых, отклонённых и отложенных полей. Нажмите событие для перехода к задаче. Прочтение не применяет ответ. Отмена сохраняется отдельной записью.

**EN** Reply review shows the accepted, kept and deferred counts. Open the event to inspect the task. Marking it read never applies a reply. Undo adds a new event.
