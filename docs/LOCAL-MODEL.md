# Atlas Action v1 · локальная модель / local model

[Интерфейс](local.png) · [Preview](local-mobile.png) · [MIT](../LICENSE) · [Model and training set](../local_model.py) · [Adapter](../adapters.py)

[Генерация](GENERATION.md) предлагает отдельную проверку контракта и дополнительный запуск Qwen в Windows. Обе функции независимы от `atlas-action-v1`. The [contract check and optional Windows Qwen adapter](GENERATION.md#english) operate independently of this action finder.

## Какой шаг ещё предстоит?

В карточке с ручным назначением добавьте по одному действию на строку. Например, в учебном проекте заполните три поля.

| Поле | Пример |
|---|---|
| Факты | Старая заявка отменена. |
| Сводка | Проверить схему освещения в третьем зале. |
| Следующий шаг | Плакаты уже готовы. |

В разделе **Локальная модель** откройте **Лимит**, укажите **1** для нового проекта и сохраните. Откройте **Предпросмотр**, сверьте текст и нажмите **Разрешить один раз**. На подтверждение даётся 90 секунд. Ещё 5 секунд после подтверждения можно отменить запрос из карточки или очереди.

![Цитата и ссылка на источник в карточке](local.png)

Модель выбирает из сводки фразу «Проверить схему освещения в третьем зале.». В журнале останутся источник, версия модели, назначение и контрольный снимок. Поле результата обновится. Прежний результат сохраняется в снимке. Цитата служит подсказкой, решение и план остаются за владельцем. Чтобы выполнить ещё один запрос, создайте новое назначение через передачу.

### Границы

- Модель оценивает готовые строки. При низкой оценке или неоднозначном выборе она может воздержаться. Короткие фразы, отрицания, отмены другими словами, несколько действий в одной строке и непривычная лексика могут дать неверный результат. Оценка ранжирования не является вероятностью.
- Суммарно допускаются 8 192 байта UTF-8 в значениях полей, до 96 строк, не более 512 символов в строке. Содержимое полей показывается до запуска. Вложения, адреса из поля ссылок, история, названия проектов и отдельные решения не подаются на вход. Владелец отвечает за текст внутри трёх выбранных полей. Снимок **в самом Atlas** шире входа модели. Храните экспорт и резерв в закрытой папке.
- В новом проекте лимит 0. Значения 1–1 000 задают общий предел завершённых запросов, включая воздержание. Очередь удерживает одну единицу, отмена её возвращает. Перенос проекта сохраняет историю использования и сбрасывает разрешение. Чтобы снова включить модель, учитывайте уже выполненные запросы. Учебные единицы и денежный бюджет не расходуются.
- Вход ограничен проектом, ревизией, владельцем, сеансом, назначением и моделью. Смена контекста, остановка, выход из сеанса либо сбой исключают повторную отправку. При перезапуске незавершённое локальное вычисление отменяется. Ввод не используется для дообучения.
- Для полного запрета задайте переменную окружения `ATLAS_DISABLE_LOCAL=1` до старта. Отсутствие переменной или `0` допускает настройку владельцем. В режиме `--pilot` запуск закрыт. При недоступной модели остаётся ручной режим. Переключения на сеть или другой движок нет.

## Which step is still pending?

Start with a manual assignment in a new sample project. In **Facts**, enter “The blue backdrop was removed.” In **Summary**, enter “Confirm the updated lighting plan with the curator.” In **Next step**, enter “Opening postponed until Tuesday.” Put one candidate on each line.

Use **Local model → Limit**, set **1**, then **Preview → Allow once**. Verify the input within 90 seconds. Cancel on the task or queue within five seconds of approval. The expected quote is the line in Summary. Check it against the original evidence before acting. The original snapshot, model ID and result stay in the task. This updates the latest result only. Hand off for a fresh assignment to run again.

The total limit covers completed requests, including abstentions, and starts at zero. Set 0 to disable or 1–1,000 to allow that many lifetime completions. A transfer retains history but drops local permission. A queued request reserves one slot until completion or cancellation. There is one pending local inference per Atlas instance. The model consumes no API money or test units. Traces are private. A card snapshot includes more than the three input fields. Protect backups and exports.

`ATLAS_DISABLE_LOCAL=1` disables the model at startup. Unset or `0` permits owner configuration. The pilot blocks execution. There is no network discovery, tool use, fallback or automatic retry. A changed session, revision, model, project, dependency or approval blocks a stale result. An unfinished local job is cancelled on restart.

## Reproducibility / Воспроизводимость

`atlas-action-v1` is a small supervised linear model trained with integer coordinate descent on 281 original synthetic RU/EN lines. It learns 8,108 feature weights using word, boundary and character n-gram features. The fixed seed is 317. The seven training passes occur in memory on first import. Training never uses task content. The source and training examples ship under MIT. The parameter and corpus SHA-256 is pinned in the adapter.

```text
8728ad37a81564094e499fad8df5e45e9031f5701bb0aa66e79f1c2156bf5d03
```

The model executes inside the Atlas process on CPU using Python's standard library. It receives only three string values, up to 8,192 UTF-8 bytes, 96 lines in total and 512 characters per line. It cannot generate dialogue. Scores are ranking signals. Unusual phrasing, multiple actions on a line, negation or indirect references can lead to wrong selections or missed actions. The adapter checks each returned quote against the reviewed input. This is application-level separation. Use an isolated offline instance for OS-level containment.

Модель работает в процессе Atlas на CPU. Это разделение на уровне приложения. Для системной изоляции запускайте весь экземпляр в отдельном окружении с запретом исходящей сети. Обучение на встроенных примерах воспроизводимо. Для проверки автономного сценария из корня распакованного ZIP подойдут команды ниже. В Windows замените `python3` на `python`.

```sh
python3 -B tests/check_local_model.py
python3 -B tests/check_office_read.py
```

The checks use fresh temporary databases. The model exercise checks the citation, cancellation, authorization, replay protection, limits and transfer. The [Office exercise](OFFICE.md) uses synthetic sources and never writes to Office.
