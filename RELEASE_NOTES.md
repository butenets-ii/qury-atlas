# Qury Atlas 0.8.0

## Решения владельца

Откройте задачу и нажмите **Решение требуется**. Внесите вопрос вручную или проверьте заполненный исполнителем бланк JSON. В **Запросах** доступны поиск и фильтры. Сверьте варианты, доказательства, действие и его границы. Выберите один вариант, попросите уточнение, отклоните или отзовите запрос. При изменении контекста требуется новое решение. На карте видны ожидающие ответа задачи и отдельные шаги, доступные исполнителю.

Ответ остаётся в Atlas. Он не запускает модель, не проводит платёж и не даёт внешних прав. Автор файла не проверен. Доступ к полному журналу запросов есть только у владельца.

## Owner decisions

Open a task and choose **Request decision**. Record a question manually or review a JSON form filled out by the assignee. Search **Requests**, review evidence and scope, choose one option, ask for clarification, reject or withdraw. Context changes invalidate prior acceptance. The task map distinguishes work waiting for the owner from independent steps. The activity feed omits proposal text.

Files carry no verified identity. Only the owner can record a decision. A choice cannot start a model, spend money or authorize external work.

## Установка / Installation

Распакуйте **Qury-Atlas-0.8.0.zip** в новую папку. Нужен Python 3.11+ с SQLite. Запустите `Start-Atlas.cmd` в Windows или `python3 -B atlas.py --open` в Linux. Сохраните отдельную копию до обновления. Для возврата используйте 0.7.0 вместе с прежней копией базы.

Extract **Qury-Atlas-0.8.0.zip** into a new folder. Use Python 3.11+ with SQLite. Run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` on Linux. Back up before upgrading. Schema 3 remains unchanged. Roll back with 0.7.0 and its pre-upgrade database. See `docs/REQUESTS.md` for the form and version rules.
