# Qury Atlas 0.10.0

## Перенос проекта

В исходном Atlas откройте «Перенести проект», затем на главной странице второго экземпляра выберите «Импорт проекта». До записи видны состав, SHA-256 и возможный конфликт. Повтор не создаёт дубликат. Новая версия сохраняет карточки, даты, историю решений, источники и загруженные файлы. Внешние ссылки остаются ссылками.

Получатель создаёт полный резерв и добавляет проект одной транзакцией. Доступ получает только владелец. Запуски стоят на паузе, бюджет равен нулю. Настройки провайдеров и сеансы не переносятся. Частный ZIP проекта не зашифрован. Проверьте тексты и файлы до отправки, контрольную сумму получите отдельно.

## Project transfer

Choose **Transfer project** on the source and **Import project** on a second instance. Preview contents, SHA-256 and conflicts before writing. Repeats create no duplicates. Task IDs, dates, decisions, source history and uploaded files travel together. External files remain references.

Atlas backs up the whole destination, then adds one project atomically. Access is owner-only, execution paused and budget zero. Sessions and provider settings stay behind. Treat the unencrypted project archive as private. Check text and attachments and verify the digest independently.

## Установка / Installation

Распакуйте **Qury-Atlas-0.10.0.zip** в новую папку. Нужен Python 3.11+ с SQLite. Перед обновлением сохраните 0.9.0 и резерв её базы. Схема 3 сохраняется. Для отката восстановите прежнюю копию в пустой каталог средствами 0.9.0.

Extract **Qury-Atlas-0.10.0.zip** into a fresh folder. Use Python 3.11+ with SQLite. Preserve 0.9.0 and its database backup before upgrading. Schema 3 is unchanged. Roll back with the previous release and its own backup in an empty directory.

- Windows · `Start-Atlas.cmd`
- Linux · `python3 -B atlas.py --open`
- Руководство / Guide · `docs/TRANSFER.md` · `docs/BACKUP-RESTORE.md`
