# Qury Atlas 0.9.0

## Сверка запоздалого ответа

Откройте **Ответ по пакету** в исходной задаче. Сравните снимок, ответ исполнителя и текущую карточку. Для каждого предложения можно принять правку, оставить своё значение или отложить выбор. При конфликте нужно явно подтвердить замену. Отложенные поля доступны в карточке, на карте задач и в «Запросах».

Результат связан с исходным назначением и версией. Решения, доказательства и права нельзя заменить файлом. Ответы не запускают внешние действия. Автор файла остаётся непроверенным.

## Late reply review

Choose **Packet reply** on the original task. Compare the frozen snapshot, assignee reply and current card. Accept, keep or defer each proposal. Replacing a conflicting edit needs explicit confirmation. Resume in the task, task map or Requests. Undo the latest applied review while its context is unchanged.

Results keep their original assignment and version. An unverified file cannot restore a cancelled decision, grant permission or run a model. See `docs/MERGE.md` for the optional `changes` object and rollback rules.

## Установка / Installation

Распакуйте **Qury-Atlas-0.9.0.zip** в новую папку. Нужен Python 3.11+ с SQLite. Используйте `Start-Atlas.cmd` в Windows или `python3 -B atlas.py --open` в Linux. До обновления сохраните резерв. Для отката используйте 0.8.0 с её копией данных.

Extract **Qury-Atlas-0.9.0.zip** in a fresh folder. With Python 3.11+ and SQLite, run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` on Linux. Back up first. SQLite schema 3 remains unchanged. Use the original 0.8.0 release and its pre-upgrade backup for rollback.
