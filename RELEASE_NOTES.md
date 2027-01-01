# Qury Atlas 1.3.0

## RU · Проверка генерации и очередь Office

В карточке с ручным назначением откройте **Генерация → Проверить контракт**. Оставьте поля задачи невыбранными для учебного примера, проверьте текст и разрешите один запуск. На отмену есть **5 секунд**. В журнале появится явно помеченный синтетический ответ. Рабочий результат останется прежним.

**«Не подключён»** — ожидаемое состояние. Описание возможностей адаптера в JSON можно сверить отдельно. Обе проверки идут без сети и модели, расход API — $0. Для генерации текста нужно отдельно согласовать среду выполнения с пределами до 600 МиБ загрузки и 2 048 МиБ оперативной памяти. Встроенная модель `atlas-action-v1` продолжает искать действия независимо.

**Office** принимает конфигурацию только для чтения без адресов и секретов. Отфильтруйте очередь, сверьте предложенные изменения и подтвердите выбор. Atlas не записывает данные в источник.

Распакуйте ZIP целиком. Нужен Python 3.11+ с SQLite. Запустите `Start-Atlas.cmd` в Windows или `python3 -B atlas.py --open` в Linux. Схема SQLite 3 сохранена. Для отката используйте комплект 1.2.0 и полный резерв до обновления.

[Руководство](README.ru.md) · [Контракт](docs/GENERATION.md) · [Office](docs/OFFICE.md) · [Откат](docs/BACKUP-RESTORE.md)

## EN · Generation check and Office queue

On a manual task, choose **Generation → Check contract**. Leave all task fields unselected to use the sample, review the input and approve once. You have **5 seconds** to cancel. A clearly marked synthetic reply appears in the journal. The working result stays intact.

**Not connected** is expected. You can also validate capability JSON separately. Both checks run offline without a model. API cost is $0. Live generation needs separate runtime approval, with limits of 600 MiB for downloads and 2,048 MiB of RAM. The built-in `atlas-action-v1` action finder operates independently.

**Office** accepts a read-only configuration without addresses or secrets. Filter the queue, review proposed changes and confirm your selection. Atlas does not write to the source.

Extract the full ZIP. Use Python 3.11+ with SQLite. Run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` on Linux. SQLite schema 3 is unchanged. To roll back, use the 1.2.0 release with its full pre-upgrade backup.

[Guide](README.md) · [Contract](docs/GENERATION.md) · [Office](docs/OFFICE.md) · [Rollback](docs/BACKUP-RESTORE.md) · [History](CHANGELOG.md)
