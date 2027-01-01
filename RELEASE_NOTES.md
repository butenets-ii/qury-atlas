# Qury Atlas 1.0.0

## EN

Start with an empty workspace. Create a project and its first task together, or load two fictional projects on request.

Send a **Handoff packet** to another Atlas. The recipient can open it without importing a project, check current and cancelled decisions, download selected evidence and return a structured JSON reply. The original owner reviews changes in the same card. Use **Test restore** to check a backup before you need it.

- Extract the full ZIP. Use Python 3.11+ with SQLite. Run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` on Linux.
- Keep one primary instance. Project transfer and automated test restore support 500 tasks per project, including archived tasks. Changed project packages with an existing ID conflict. No synchronization.
- Keep assignment ZIPs, replies, backups and owner links private. Check file hashes through a trusted channel.
- This stable release covers local, single-owner use. Linux restarts on the same port after shutdown. On a headless host use `python3 -B atlas.py --serve`, then `python3 -B atlas.py --issue` in another terminal with the same settings. Keep the link private. Private hosting, live model providers and live Office connections are outside this acceptance scope. Keep the 0.11.0 release and a pre-upgrade backup for rollback.

## RU

Начните с пустой картотеки. Создайте проект и первую задачу одной формой или загрузите два учебных проекта.

Передайте **Пакет передачи** в другой Atlas. Исполнитель проверит решения, получит выбранные вложения и вернёт JSON без импорта проекта. Владелец рассмотрит изменения в исходной карточке. Проверьте резерв через **Пробное восстановление**.

- Распакуйте архив целиком. Нужен Python 3.11+ с SQLite. В Windows запустите `Start-Atlas.cmd`, в Linux — `python3 -B atlas.py --open`.
- Ведите проект в одном основном экземпляре. Перенос и пробное восстановление поддерживают до 500 задач на проект с учётом архива. Изменённый пакет проекта с прежним ID вызовет конфликт. Синхронизации нет.
- Не публикуйте ZIP заданий, ответы, резервы и ссылки для входа. Сверяйте контрольные суммы отдельно с отправителем.
- Стабильная версия предназначена для локальной работы одного владельца. Исправлен повторный запуск на прежнем порту Linux. Без графической оболочки используйте `python3 -B atlas.py --serve`, затем в другом терминале с теми же настройками `python3 -B atlas.py --issue`. Не пересылайте ссылку. Размещение на частном сервере, реальные модели и живые подключения Office требуют отдельной проверки. Для отката сохраните 0.11.0 и резерв до обновления.
