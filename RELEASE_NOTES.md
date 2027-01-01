# Qury Atlas 1.2.0

## RU · Какое действие ещё предстоит?

Когда сводка смешивает сделанное и запланированное, [локальная модель](docs/LOCAL-MODEL.md) `atlas-action-v1` ищет одну строку о предстоящей работе. Она возвращает дословную цитату и поле источника или воздерживается от ответа. Сверяйте цитату с текущим планом. Решения и следующий шаг по-прежнему меняет владелец.

1. В новой карточке с ручным назначением поместите каждое действие на отдельную строку. Для анализа доступны только `facts`, `summary` и `next`.
2. Выберите **Локальная модель → Лимит** и задайте **1**. Лимит успешных запросов на проект по умолчанию равен 0, максимум — 1 000.
3. Нажмите **Предпросмотр**, проверьте текст и выберите **Разрешить один раз**. На отмену есть 5 секунд. Результат появится в исходной карточке.

Модель обучена на авторских синтетических примерах RU/EN. Она работает в процессе Atlas на CPU без сети и дополнительных пакетов. Расход API — $0. В режиме `--pilot` функция закрыта. Генерация текста универсальной языковой моделью потребует отдельной разрешённой среды и проверки.

[Сценарий чтения Office](tests/check_office_read.py) охватывает вымышленные снимки А r1 → r2 → r3 и Б r1 → r2. Цель — сверить предпросмотр, сохранность ручных изменений и повтор без дублей в двух отдельных проектах. Рабочие Office не подключаются.

Распакуйте ZIP целиком. Нужен Python 3.11+ с SQLite. Для Windows запустите `Start-Atlas.cmd`, для Linux — `python3 -B atlas.py --open`. До перехода сохраните комплект и резервную копию 1.1.0. [Установка и откат](README.ru.md) · [История версий](CHANGELOG.md)

## EN · Which action is still ahead?

When a summary mixes completed work with plans, the built-in [local model](docs/LOCAL-MODEL.md) `atlas-action-v1` looks for one line describing an upcoming action. It returns a verbatim quote and its source field or abstains. Check the quote against the current plan. Atlas leaves decisions and the next step unchanged.

1. On a new manual task, put each action on a separate line. The model reads only `facts`, `summary` and `next`.
2. Choose **Local model → Limit** and enter **1**. The limit counts successful requests per project. It defaults to 0 and goes up to 1,000.
3. Select **Preview**, check the text and choose **Allow once**. You have 5 seconds to cancel. The result appears on the original card.

Trained on original synthetic examples in English and Russian, the model runs on the CPU inside Atlas with no network or extra packages. API cost is $0. It is disabled in `--pilot`. Generating text with a general-purpose language model requires a separately authorized and tested runtime.

The [Office read scenario](tests/check_office_read.py) covers fictional snapshots A r1 → r2 → r3 and B r1 → r2 in separate projects. Use it to check previews, preservation of manual edits and replay without duplicates. No live Office connection is involved.

Extract the full ZIP. Use Python 3.11+ with SQLite. Run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` on Linux. Keep the previous 1.1.0 release and its backup before upgrading. [Setup and rollback](README.md) · [Version history](CHANGELOG.md)
