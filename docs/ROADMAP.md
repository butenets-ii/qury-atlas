# Qury Atlas · 1.4.0

## 1.4 · Optional local Qwen

[Windows launch procedure](GENERATION.md#english). Synthetic checks cover the release path. A separate live acceptance would require owner approval, verified assets, a real reply and source in history, intact working result and no replay after cancellation or restart.

## 1.3 · Review a contract and incoming changes

[Generation](GENERATION.md) validates capability JSON offline. Check that the synthetic reply is visible in history and the working result survives. [Office](OFFICE.md) accepts read-only configuration without addresses or secrets. Filter the queue and check that only confirmed changes affect Atlas. Live generation and access to an actual Office source require separate approval.

## 1.2 · Find an action in existing text

The [built-in model](../local_model.py) looks for an upcoming action in three fields of a manual task. It quotes a line and its field or abstains. The owner sets a separate project limit, previews the input and approves one run. The result stays on the original task. The model uses CPU only, with no network or API cost. It is unavailable in `--pilot`.

**Acceptance criteria** · Compare the quote with the input or check the no-match result. Exercise cancellation and check the limit, decisions and next step. Use the [synthetic Office scenario](../tests/check_office_read.py) for two projects. Preview A r1 → r2 → r3 and B r1 → r2. Manual edits should survive and a replay should add no duplicate records. These checks cover local data only.

## 1.1 · Test runners

Owners can try two [test runners](RUNS.md) on manual assignments. Each requires project permission, a permitted task profile, practice units and a one-time approval. Results stay on the original card. The checks use server memory without networking or model inference. API cost is $0. No live models or Office services were connected. The OpenAI adapter from 1.0 was outside this exercise.

## Earlier 1.0 scope

[Local use](START.md) with one primary instance per project, manual [assignment exchange](HANDOFF.md), reviewed replies, project transfer and [recovery](RECOVERY.md). Office data enters through a manual file review. Live provider calls, a network deployment and automatic synchronization are outside this acceptance scope.

### Verification by build

| Build | Environment | Evidence |
| --- | --- | --- |
| 1.0.0-rc.1 | Windows | Desktop workflow checked on the candidate. |
| Published 1.0.0-rc.1 ZIP | Debian 13 x86_64, Python 3.13.18, no external network | Independent headless acceptance through `--serve`, `--issue` and local HTTP. A test `BROWSER` handler received the one-time link from `--open`. There was no graphical browser. A rapid restart exposed a port check that treated lingering TCP connections as a live listener. |
| 1.0.0 | Isolated Debian 13, Python 3.13.18 | Immediate restart succeeded with 15 connections in `TIME_WAIT` and no listener. Startup refused an occupied port. Checks covered `--open` with a test handler, Host and Origin validation, one-time sign-in and CLI backup with overwrite refusal. An empty-directory restore retained the original ID and left execution paused. |

## Proposed next steps

- **General-purpose local LLM** · With explicit authorization, apply the [proposed runtime requirements](PROVIDERS.md) to an isolated runtime. Verify its identity, deny outbound traffic and test failure without retry. Switching to a backup must require a fresh approval.

- **Multiple models** · With separate authorization, validate two official adapters on one synthetic task. Check context, cost limits and cancellation, then return to the first profile without duplicating work.
- **Office** · Validate one explicitly approved read-only source against a synthetic project. Check stable identifiers, selective import, conflicts, stale input and replay. Preserve the manual file workflow.

## 1.4 · Локальная Qwen по выбору владельца

[Порядок запуска в Windows](GENERATION.md). Проверки выпуска ограничены синтетическими сценариями. Для отдельной приёмки с реальной моделью нужны разрешение владельца, сверенные файлы, ответ с источником в истории, неизменный рабочий результат и отсутствие повторов после отмены или перезапуска.

## 1.3 · Проверка контракта и очередь изменений

[Генерация](GENERATION.md) проверяет JSON без сети. Проверьте сохранность рабочего результата и появление синтетического ответа в журнале. [Office](OFFICE.md) принимает конфигурацию только для чтения без адресов и секретов. Сверьте очередь после фильтрации и подтверждения. Изменения затрагивают только Atlas. Живая генерация и доступ к рабочему Office требуют отдельного согласования.

## 1.2 · Поиск действия в тексте карточки

[Встроенная модель](../local_model.py) ищет предстоящее действие в трёх полях карточки с ручным назначением. Она указывает поле и цитирует строку или воздерживается от ответа. Владелец задаёт отдельный лимит проекта, сверяет текст и одобряет один запуск. Результат остаётся в исходной задаче. Для вычислений достаточно CPU. Сеть и платные API не нужны. В режиме `--pilot` функция закрыта.

**Критерии приёмки** · Сверить цитату с полем или проверить ответ без выбранной строки. Проверить отмену, лимит и неизменность решений и следующего шага. Для двух проектов пройти [учебный сценарий Office](../tests/check_office_read.py) с предпросмотром версий А r1 → r2 → r3 и Б r1 → r2. Правки владельца должны сохраниться, повторный снимок не должен создавать дублей. В сценарии используются только локальные данные.

## 1.1 · Тестовые исполнители

Владелец может разрешить две [учебные проверки](RUNS.md) для ручных назначений. Они используют лимит учебных единиц и выполняются без сетевых запросов. Расход API — $0. В рамках 1.1 модели и Office не подключали. Адаптер OpenAI из 1.0 в выпуске 1.1 не проверяли.

## Границы предыдущей версии 1.0

[Локальная работа](START.md) с одним основным экземпляром на проект, обмен заданиями и проверка ответов, перенос проекта и [восстановление](RECOVERY.md). Данные Office принимаются через ручную сверку файла. Живые модели, сетевое развёртывание и автоматическая синхронизация в приёмку не входят.

### Что проверено

- **1.0.0-rc.1** · Рабочий стол проверяли в Windows. Опубликованный ZIP независимо проверили в Debian 13 x86_64 с Python 3.13.18 без внешней сети. Вход проверяли через `--serve`, `--issue` и локальный HTTP. Для `--open` одноразовую ссылку получил тестовый обработчик `BROWSER`. Графический браузер в Linux не запускали. При быстром перезапуске выявили ошибку распознавания занятого порта.
- **1.0.0** · В изолированном Debian 13 с Python 3.13.18 после исправления Atlas запустился сразу при 15 соединениях в `TIME_WAIT` и отсутствии слушателя. На занятом порту запуск отклонён. Проверены `--open` с тестовым обработчиком, Host и Origin, одноразовый вход, создание резерва через CLI и отказ перезаписать файл. В пустом каталоге восстановлена копия с прежним ID и приостановленным выполнением.

## Предлагаемые следующие шаги

- **Универсальная локальная языковая модель** · По отдельному разрешению проверить [проект контракта](PROVIDERS.md) в изолированной среде. Сверить идентификатор исполнителя, запретить исходящие соединения, проверить отказ без повтора и переход на запасного исполнителя только с новым разрешением.

- **Модели** · При отдельном разрешении проверить два официальных адаптера на одной учебной задаче. Сверить переданный контекст, лимиты затрат и отмену. Вернуться к первому исполнителю без повторной работы.
- **Office** · По отдельному разрешению проверить один источник только для чтения с учебным проектом. Сверить постоянные ID, выбор полей, конфликты, запоздалые данные и повтор без дублей. Сохранить обмен файлами.
