# Qury Atlas 0.11.0

## Проверка восстановления

В «Состоянии Atlas» выберите **Пробное восстановление**. Atlas сверит SHA-256, восстановит резерв во временном экземпляре и проверит проекты, зависимости, журнал, решения и вложения. Рядом видны показатели копии и текущей базы. Отчёт можно сохранить.

Кнопка **Подготовить откат** после проверки создаёт отдельную базу на паузе. Рабочий экземпляр продолжает использовать прежний файл. После новых правок проверку нужно повторить. Для независимой доверенной копии есть команда `python -B recovery.py check FILE --sha256 HEX`.

## Test restore

Select **Test restore** in **Atlas status**. Atlas verifies SHA-256, starts a temporary offline instance and checks projects, dependencies, history, decisions and attachment bytes. Compare backup and live counts and save a report.

**Prepare rollback** rechecks the source and stages a separate paused copy. The working database stays in place. Test again after edits. For a trusted detached backup, run `python -B recovery.py check FILE --sha256 HEX`.

## Установка / Installation

Распакуйте **Qury-Atlas-0.11.0.zip** в отдельную папку. Нужен Python 3.11+ с SQLite. Сохраните код и резерв 0.10.0 до обновления. Схема 3 сохраняется. Возврат к 0.10.0 выполняйте её средствами с прежней копией в пустом каталоге.

Extract **Qury-Atlas-0.11.0.zip** into a fresh directory. Use Python 3.11+ with SQLite. Preserve the 0.10.0 code and its pre-upgrade backup. SQLite schema 3 is unchanged. Roll back with the old release and matching backup in an empty directory.

- Windows · `Start-Atlas.cmd`
- Linux · `python3 -B atlas.py --open`
- Ограничения и активация / Limits and activation · `docs/RECOVERY.md` · `docs/BACKUP-RESTORE.md`
