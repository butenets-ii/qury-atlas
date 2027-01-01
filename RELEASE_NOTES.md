# Qury Atlas 0.6.0

**Weekly review and private calendar export**

- Open **Task map** to see seven days at a glance. Move through weeks, select a date and filter by project, assignee, priority or status. Inspect overdue work, blockers, dependencies, decisions awaiting review and tasks with no due date.
- Use **Date & history** to change a deadline or priority and review assignments. Existing tasks retain their dates.
- Choose **Export ICS** to preview up to 100 dated, open tasks from one project. Names and profiles are opt-in. All-day events retain their date across time zones. For a given task, moving the date keeps the UID and advances SEQUENCE. Some clients duplicate imported events. No calendar account, automatic sync or external calls are involved.

Use Python 3.11+ and extract **Qury-Atlas-0.6.0.zip** into a new directory. Start with `Start-Atlas.cmd` or `python3 -B atlas.py --open`. Preserve your previous code and database backup before upgrading. See README.md, docs/CALENDAR.md and docs/PILOT.md. SQLite schema 2 is unchanged.

**Недельный обзор и приватный экспорт в календарь**

- На карте задач выбирайте день, проект, исполнителя или приоритет. Отдельно видны просрочки, незавершённые зависимости, блокеры, задачи без сроков и решения для проверки.
- Через «Срок и история» можно изменить дату или приоритет и просмотреть историю назначений.
- В «Экспорт ICS» выберите открытые задачи одного проекта со сроком. Перед скачиванием проверьте состав событий. По умолчанию заголовки нейтральны. Смена даты сохраняет UID и повышает SEQUENCE. Обработка повтора зависит от календаря. Автоматической синхронизации нет.

Перед обновлением сохраните предыдущий код и резерв базы. Распакуйте полный ZIP в новый каталог. Установка и откат описаны в README.ru.md и docs/PILOT.md. Новых зависимостей и подключений к моделям нет.
