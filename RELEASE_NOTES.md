# Qury Atlas 0.7.0

**Personal change review and today's focus**

- See unread changes by project, filter by source or category and follow an event to its card. Decisions show cancellations and version mismatches. Attachment entries omit filenames and contents.
- Mark just the displayed batch as read. Later arrivals, other projects and other users keep their own state across restarts.
- Use Task map to compare work needing attention, open dependencies and cards with no known blockers. No notifications, worker launches or remote connections.

Extract **Qury-Atlas-0.7.0.zip** in a new directory. Use Python 3.11+ and `Start-Atlas.cmd` or `python3 -B atlas.py --open`. Back up before upgrading. SQLite schemas 1 and 2 migrate to 3 with an additional checked copy. Roll back with the previous code and pre-upgrade database. See README.md and docs/CHANGES.md.

**Личный обзор изменений и фокус на сегодня**

- В «Что изменилось» видны непрочитанные события доступных проектов. Отфильтруйте их по типу или источнику, откройте запись в карточке и проверьте актуальность решения.
- Подтверждение относится только к показанной порции событий текущего проекта. Поступившие позже события останутся непрочитанными. Отметка сохраняется после перезапуска.
- Карта показывает задачи, требующие внимания, незавершённые зависимости и работу без известных препятствий. Рассылок и автоматических запусков нет.

Распакуйте полный архив в новую папку. Перед переходом на SQLite 3 сохраните старый код и резерв. Для отката восстановите копию до миграции средствами прежней версии. Подробности в README.ru.md и docs/CHANGES.md.
