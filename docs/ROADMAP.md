# Qury Atlas · 1.1.0

## Available in 1.1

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

- **Local model** · Apply the [proposed adapter contract](PROVIDERS.md) in an isolated project environment. Verify runtime identity, deny network egress and test failure without retry. Switching to the backup must require a fresh approval.

- **Multiple models** · With separate authorization, validate two official adapters on one synthetic task. Check context, cost limits and cancellation, then return to the first profile without duplicating work.
- **Office** · Validate one explicitly approved read-only source against a synthetic project. Check stable identifiers, selective import, conflicts, stale input and replay. Preserve the manual file workflow.

## Что доступно в 1.1

Только владелец может разрешить две [локальные проверки](RUNS.md) для ручных назначений. Они используют лимит учебных единиц и выполняются без сетевых запросов. Расход API — $0. Модели и Office не подключали. Адаптер OpenAI из 1.0 в этом выпуске не проверяли.

## Границы предыдущей версии 1.0

[Локальная работа](START.md) с одним основным экземпляром на проект, обмен заданиями и проверка ответов, перенос проекта и [восстановление](RECOVERY.md). Данные Office принимаются через ручную сверку файла. Живые модели, сетевое развёртывание и автоматическая синхронизация в приёмку не входят.

### Что проверено

- **1.0.0-rc.1** · Рабочий стол проверяли в Windows. Опубликованный ZIP независимо проверили в Debian 13 x86_64 с Python 3.13.18 без внешней сети. Вход проверяли через `--serve`, `--issue` и локальный HTTP. Для `--open` одноразовую ссылку получил тестовый обработчик `BROWSER`. Графический браузер в Linux не запускали. При быстром перезапуске выявили ошибку распознавания занятого порта.
- **1.0.0** · В изолированном Debian 13 с Python 3.13.18 после исправления Atlas запустился сразу при 15 соединениях в `TIME_WAIT` и отсутствии слушателя. На занятом порту запуск отклонён. Проверены `--open` с тестовым обработчиком, Host и Origin, одноразовый вход, создание резерва через CLI и отказ перезаписать файл. В пустом каталоге восстановлена копия с прежним ID и приостановленным выполнением.

## Предлагаемые следующие шаги

- **Локальная модель** · Проверить [проект контракта](PROVIDERS.md) в изолированном окружении. Сверить идентификатор исполнителя, запретить исходящие соединения, проверить отказ без повтора и переход на запасного исполнителя только с новым разрешением.

- **Модели** · При отдельном разрешении проверить два официальных адаптера на одной учебной задаче. Сверить переданный контекст, лимиты затрат и отмену. Вернуться к первому исполнителю без повторной работы.
- **Office** · По отдельному разрешению проверить один источник только для чтения с учебным проектом. Сверить постоянные ID, выбор полей, конфликты, запоздалые данные и повтор без дублей. Сохранить обмен файлами.
