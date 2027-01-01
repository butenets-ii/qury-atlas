# Qury Atlas 1.3.0 · Подключения к моделям / Model access

[Контракт задач и Office](ADAPTERS.md) · [Карта проекта](../README.md)

**Встроенная модель, учебные проверки и сетевые подключения включаются отдельно.** По умолчанию они выключены. Профиль задачи и запись решения не дают права на внешний вызов.

**The built-in model, practice checks and network providers have separate permissions.** They are off by default. A profile name or a recorded decision cannot authorize an external request.

## Generation / Генерация

Check a capability JSON description offline (up to 4,096 bytes). For a separate trial, open [Generation → Check contract](GENERATION.md) on a manual task. Leave the task fields unselected to use the sample or select fields for a JSON input up to 1,024 bytes. Approve one check and cancel within five seconds if needed. Its synthetic reply appears in history without replacing the working result. **Not connected** remains the expected state. There is no model download, model call or API charge. The proposed limits for a separately approved live runtime are 600 MiB for downloads and 2,048 MiB of RAM. The built-in action finder and configured network profiles are independent of this check.

Описание возможностей в JSON до 4 096 байт можно сверить без сети. Для отдельной пробы в ручной карточке откройте [Генерация → Проверить контракт](GENERATION.md). Оставьте поля невыбранными для учебного примера или выберите поля для входа до 1 024 байт в JSON. Разрешите одну проверку. На отмену есть пять секунд. Синтетический ответ останется в журнале, рабочий результат не изменится. Ожидаемое состояние — **«Не подключён»**. Загрузки модели и вызовов API нет. Расход — $0. Для отдельной согласованной среды предусмотрены пределы в 600 МиБ загрузки и 2 048 МиБ оперативной памяти. Встроенный поиск действий и сетевые профили работают независимо от этой проверки.

## Find an action on the card / Поиск действия в карточке

[Локальная модель](LOCAL-MODEL.md) `atlas-action-v1` обучена на авторских синтетических примерах RU/EN. Она оценивает строки из `facts`, `summary` и `next` и возвращает дословную цитату о возможном предстоящем действии с указанием поля либо воздерживается от ответа. Разделите кандидатов переводом строки. Лимиты на все три поля — 8 192 байт значений JSON и 96 строк, длина строки — до 512 символов.

Владелец открывает карточку с ручным назначением и выбирает **Локальная модель → Лимит**. Для пробы в новом проекте задайте **1**. Откройте **Предпросмотр** и нажмите **Разрешить один раз**. В течение пяти секунд запуск можно отменить. Проверьте результат в той же карточке. Цитата может относиться к отменённому плану. Atlas не меняет решения и следующий шаг.

Модель работает на CPU в процессе Atlas, без сети, дополнительных пакетов, ключа и `ATLAS_CONNECTIONS`. В режиме `--pilot` она недоступна. Лимит от 0 до 1 000 успешных запросов на проект изначально равен 0. Счётчик отделён от учебных единиц [тестовых исполнителей](RUNS.md) и денежного бюджета. Расход API — $0.

The [built-in model](LOCAL-MODEL.md) `atlas-action-v1` learned from original synthetic examples in Russian and English. It either quotes one line that may describe an upcoming action and names the source field, or abstains. It considers only `facts`, `summary` and `next`. Use one candidate per line. The three JSON values together must fit in 8,192 bytes and 96 lines, with up to 512 characters per line.

On a manual task, the owner chooses **Local model → Limit**. Start with **1** in a fresh project. Select **Preview → Allow once**. Cancel within five seconds or check the result on the same card. A quote can refer to an abandoned plan. Decisions and the next step stay unchanged.

Inference runs on the CPU inside Atlas. It needs no network, extra packages, key or `ATLAS_CONNECTIONS`. It is disabled in `--pilot`. The project limit counts successful requests from 0 (default, off) to 1,000. This count is independent of [test runner](RUNS.md) practice units and money. API cost is $0.

## Network profiles / Сетевые профили

The `test` transport expects a separate local HTTP test server with synthetic responses. OpenAI Responses requires official project access, a project key, a budget and one-time approval. Live generation and billing require separate verification. Neither profile connects to Office.

| Режим | Что делает Atlas | Как трактовать ответ |
|---|---|---|
| `blocked` | Передача по API закрыта | Продолжайте через снимок и ручной импорт |
| `test` | Обращается к согласованному локальному HTTP-стенду | Синтетический ответ, расходы $0 |
| `openai` | После проверки прав, лимита и однократного согласования вызывает официальный Responses API по HTTPS | Подтверждение генерации требует полного ответа провайдера и счётчиков токенов |

Адаптер OpenAI Responses ранее проверяли с подменой транспорта на локальный HTTP-стенд. Доступ к действующему аккаунту, TLS с внешним провайдером, генерация и оплата требуют отдельной проверки. Наличие подписки в чате не подтверждает доступ к API.

## Proposed runtime for a general-purpose LLM / Проект подключения универсальной языковой модели

The offline contract in 1.3.0 cannot start a live language model. A real runtime needs separate approval and an integration test. The requirements below apply to future live execution.

1. **Identity and isolation.** Register a primary and an optional backup for one project. Pin each runtime identity, model ID, version, mode and configuration fingerprint. Use a separate unprivileged process or container per project with its own OS identity, private socket and scoped secrets. The worker has no access to Atlas storage, other projects, host keys or a container control socket.
2. **Network and capabilities.** Deny outbound traffic by default. Allow only the configured local channel and verify the peer before dispatch. Allowlist the exact model, operations and input fields. Reject unknown IDs and unsupported tools. No shell, arbitrary paths, web-supplied endpoints or credentials. Set memory, CPU, output and time limits.
3. **Preview and authorize.** The server verifies owner, project grant, task, revision, assignment, pauses, permissions and available budget. Bind a short-lived one-use approval to the exact reviewed payload digest, project, task, assignment, runtime identity, model, limits and mode. Recheck at dispatch. Switching to a backup or changing any bound value requires a fresh preview and explicit owner approval.
4. **Reserve and dispatch once.** Persist the attempt ID and conservative reservation before submission. Track actual usage separately from practice units. Block when permission, cost bounds or capacity are unknown. Return bounded text, usage and status as data. Log the chosen identity, outcome and reservation changes without prompt bodies or secrets.
5. **Stop safely.** Distinguish a confirmed cancellation before dispatch from an unknown outcome after dispatch. For an unknown outcome, retain the reservation, block retry and fallback and reconcile the original attempt before any new approval. A timeout, lost connection or restart cannot prove the worker stopped.

В 1.3.0 проверка контракта не запускает языковую модель. Для генерации текста требуется отдельно разрешить и проверить среду выполнения. Ниже приведены требования к будущему живому подключению.

1. **Изоляция.** Для проекта зафиксировать основной и при необходимости запасной исполнитель, их идентификаторы, версии модели, режимы и отпечатки конфигураций. Использовать отдельный непривилегированный процесс или контейнер с собственной системной учётной записью и закрытым сокетом. Исключить доступ к базе Atlas, другим проектам, ключам хоста и управлению контейнерами.
2. **Доступ.** Запретить исходящие соединения по умолчанию. Разрешить только заданный локальный канал с проверкой исполнителя. Явно перечислить модели, операции и поля входа. Заблокировать произвольные пути, адреса, команды и неподдерживаемые инструменты. Ограничить время, память, процессор и объём вывода.
3. **Разрешение.** На сервере сверить владельца, проект, карточку, редакцию, назначение, паузы, права и бюджет. Привязать краткосрочное однократное разрешение к ним, хешу просмотренных данных, исполнителю, модели, режиму и лимитам. Повторить сверку перед отправкой. Смена исполнителя, включая переход на запасного, или изменение условий требует нового предпросмотра и явного разрешения владельца.
4. **Резерв.** До единственной отправки сохранить ID попытки и резерв по верхней границе затрат. Не смешивать реальные расходы с учебными единицами. Неизвестные права, стоимость или доступные ресурсы блокируют отправку. Ответ ограничить текстом, расходом и статусом. В журнале оставить исполнителя, итог и движение резерва без содержимого запроса и секретов.
5. **Неизвестный исход.** Если после отправки пропала связь, истёк срок ожидания или перезапустился сервер, нельзя считать выполнение отменённым. Удерживать резерв, исключить повтор и переход на запасного исполнителя. Сначала сверить исходную попытку, затем запросить новое разрешение.

## Как настроить сетевой профиль

Сервер читает переменную `ATLAS_CONNECTIONS` своего процесса. Укажите абсолютный путь к отдельному локальному каталогу **вне каталога приложения**, без символьных ссылок, junction и сетевых путей. По умолчанию путь отсутствует. В веб-форме нельзя менять адрес или ключ. Для каждого проекта создаётся собственный файл `<ID проекта>.json` в UTF-8 объёмом до 4096 байт. Имя и поле `project` должны совпадать с постоянным ID из Atlas. Допускается ровно одна конфигурация на проект. Дополнительные и дублирующиеся поля запрещены.

Каталог должен быть доступен для записи только оператору. Процессу Atlas достаточно чтения. Ключи и профили не входят в архив релиза, экспорт задачи или резервную копию БД. В контейнере нужен отдельный защищённый том только для чтения. Текущая реализация читает профили разных проектов из одного серверного процесса. Изоляция будущих исполнителей отдельными UID и томами остаётся отдельным этапом.

### Локальный стенд

Для проверки используйте `python -B tests/check_adapter.py` из корня проекта. Тест временно выбирает свободный локальный порт, создаёт собственные синтетические настройки в каталоге ОС, блокирует разрешение других сетевых адресов, после чего закрывает сервер и удаляет настройки. Менять окружение Atlas для этой команды не требуется.

Пример формата для своего временного стенда в файле `P-STUDIO.json`. Значение порта условное. Перед подключением подтвердите, что локальный порт принадлежит вашему тестовому серверу. Используйте только вымышленные данные.

```json
{
  "project": "P-STUDIO",
  "kind": "test",
  "model": "atlas-loopback",
  "port": 49152
}
```

Ключ не используется. Стенд должен ответить JSON с HTTP 200 на `GET /v1/models/atlas-loopback` и `POST /v1/responses`. Образец формата приведён в [локальной проверке](../tests/check_adapter.py). Профиль не запускает стенд самостоятельно. После его остановки уберите профиль и перезапустите Atlas без этого подключения, чтобы порт не достался другой программе.

### OpenAI Responses

Включение требует отдельного решения владельца. Заранее проверьте право использования API для проекта и региона, точное имя текстовой модели, поддержку Responses и действующие условия обработки данных. Подготовьте отдельный проектный ключ минимальных прав на чтение выбранной модели и создание ответа. Не используйте чужие учётные данные, браузерные cookies и глобальный ключ. Отказ в доступе останавливает попытку.

Ниже приведён **отключённый** профиль для `P-STUDIO.json`. Модель вымышлена. Лимит и тарифы иллюстрируют единицы расчёта. Они не отражают цены OpenAI.

```json
{
  "project": "P-STUDIO",
  "kind": "openai",
  "model": "synthetic-model",
  "allow_network": false,
  "input_limit": 32768,
  "input_rate": 1500000,
  "output_rate": 6000000
}
```

1. Замените `model` точным идентификатором, который провайдер возвращает и при чтении описания, и при генерации. Предпочтительна закреплённая версия. Ответ с отличающейся версией потребует сверки. Для профиля доступны только буквы ASCII, цифры, точки, дефисы и подчёркивания в ID модели.
2. Сверьте `input_limit` с полной максимальной вместимостью входа выбранной модели, включая служебные токены. Укажите консервативную верхнюю границу от 32 768 до 10 000 000. Это параметр резерва. На стороне Atlas длина текста ограничена отдельно. Если верхняя граница неизвестна, оставьте профиль отключённым.
3. Задайте обе ставки положительными целыми числами в **микродолларах США за миллион токенов**. Проверьте актуальные [условия тарификации](https://developers.openai.com/api/docs/pricing) и укажите верхние ставки, учитывающие режим обработки и возможные операции с кэшем. При отсутствии подтверждённого потолка подключение не разрешайте.
4. Сохраните ключ отдельной строкой в файле `P-STUDIO.key` рядом с профилем. Секрет вводит оператор вне интерфейса Atlas. Для Linux необходим файл только для владельца, например с правами `0600` или `0400`. На Windows ограничьте ACL учётными записями оператора и сервера. Проверка ACL Windows остаётся за оператором. Не помещайте секрет в JSON, код, журнал, запрос модели или переписку.
5. Только после согласования внешней связи установите в этом профиле `allow_network` равным `true`. В Atlas отдельно задайте бюджет проекта и разрешите один запуск по конкретному тексту. Перед ротацией ключа остановите постановку новых задач и завершите сверку текущих запусков. Чтобы отключить связь, верните `false` и отзовите ключ у провайдера. Уже отправленные запросы требуют отдельной сверки.

### Состав запроса и границы доверия

Проверка `GET /v1/models/{model}` сверяет точный идентификатор без передачи текста задания. С объявленной даты отключения модели по UTC запуск блокируется. Видимость модели не гарантирует право генерации. [Описание операции Models](https://developers.openai.com/api/reference/resources/models/methods/retrieve).

Генерация использует только `POST /v1/responses`. Адрес фиксирован. Используется стандартная проверка TLS в Python. Заголовок Bearer формируется на сервере. Перенаправления, автоматические повторы и прокси из переменных среды не используются. Вход — одна согласованная строка до 16 384 байт UTF-8. Модуль не добавляет историю, файлы, ссылки для скачивания или содержимое рабочего каталога. Сервер включает название задачи, роль, цель, критерии, сводку, факты, ограничения, последнее решение, версию кода, предыдущий результат, вопросы и следующий шаг. Проверьте содержимое этих полей до подтверждения. Секрет или ссылка, вручную вставленные в одно из полей, попадут в отправляемый текст.

Вызов задаёт `max_output_tokens=1024`, `service_tier="default"`, `tools=[]`, `tool_choice="none"`, `store=false`, `background=false`, `stream=false`. Лимит вывода учитывает внутренние токены рассуждения. Принимаются только текстовые части `output_text` из сообщений ассистента в завершённом ответе, до 12 000 символов. Ответы с вызовами инструментов, отказом, другой моделью или неполным статусом отклоняются. Текст не исполняется. [Параметры Responses](https://developers.openai.com/api/reference/python/resources/responses/methods/create) и [извлечение текста из ответа](https://developers.openai.com/api/docs/guides/text).

Параметр `store=false` сам по себе не гарантирует удаления всех служебных записей. Перед подключением проверьте применимую политику [обработки и хранения данных](https://developers.openai.com/api/docs/guides/your-data).

### Резерв и сверка

Стоимость выражена целым числом микродолларов США. Один доллар равен 1 000 000 микро-USD. Округление происходит вверх один раз после суммирования.

```text
резерв = ceil((input_limit × input_rate + 1024 × output_rate) / 1 000 000)
расход = ceil((input_tokens × input_rate + output_tokens × output_rate) / 1 000 000)
```

При условных ставках из примера резерв составит 55 296 микро-USD. При 19 входных и 7 выходных токенах расчёт даст 71 микро-USD. Для профиля `test` обе суммы равны нулю. Сумма по фактическим счётчикам и верхним ставкам профиля служит внутренней оценкой. Счёт провайдера может отличаться из-за кэша и условий договора. При расхождении счётчиков или превышении заявленного предела требуется ручная сверка.

### Контракт для нового провайдера

Интерфейс `TextAdapter` определён в [adapters.py](../adapters.py). Сервер передаёт адаптеру проверенный ID проекта и утверждённый снимок публичных параметров `expected`. За авторизацию, проверку принадлежности задачи, согласование точного текста, однократное использование разрешения, блокировку, резерв и аудит отвечает сервер.

| Метод | Условие | Результат |
|---|---|---|
| `describe(p)` | Без сети, без чтения содержимого ключа | `enabled, kind, model, reserve, reason, fingerprint`. Признак enabled означает наличие подходящего профиля |
| `check(p, expected, cancel)` | Подтверждённый профиль и сигнал отмены `threading.Event` | `None` при совпадении модели либо `AdapterError` |
| `run(p, expected, prompt, cancel)` | Только после успешной проверки и разрешения на один вызов | `text, cost, usage`. В usage только `input_tokens` и `output_tokens` |

Перед сетевой операцией адаптер повторно сверяет публичную конфигурацию, включая отпечаток профиля и лимитов. В отпечаток не входит ключ. Для нового провайдера нужен отдельный проверенный модуль с теми же методами, собственным фиксированным адресом, правилами цен и локальными проверками. Произвольные плагины из профиля не загружаются.

Ошибки `blocked`, `changed` и `invalid` останавливают подготовку. `forbidden`, `unavailable` и `redirect` обозначают отказ провайдера или запрещённый переход. `network`, `timeout`, `cancelled`, `response` и `usage` требуют проверки результата. Тело ошибки от поставщика не попадает в текст исключения.

Лимит ожидания — 25 секунд отдельно на проверку и генерацию. Отмена через `Event` прекращает локальное ожидание. Если данные уже отправлены, нельзя утверждать, что обработка остановлена. Сервер должен удерживать резерв неопределённого запуска до сверки, исключить повтор и привязать событие к исходной попытке. Удалённая отмена в Responses доступна для фоновых запусков, которые этот адаптер не создаёт. [Ограничение Cancel response](https://developers.openai.com/api/reference/resources/responses/methods/cancel/).

## Offline planning / Расчёт без подключения

**Team → Estimate reserve** accepts a token cap and current operator-supplied USD rates per million input and output tokens. Atlas uses integer microdollars and rounds the estimate up. The output limit is 1,024 tokens. No prices, network permissions, endpoints, credentials or changes to project policy are stored. An exported draft has `allow_network=false` and cannot be used as a live profile. The current project allowance is distinct from provider limits.

**Команда → Рассчитать резерв** принимает лимит входных токенов и цены за миллион токенов в USD. Оценка округляется вверх до миллионной доли доллара. Цена не загружается автоматически. Черновик не активирует провайдера. В дальнейшем доступен адаптер OpenAI Responses API по инструкции выше, только при отдельном разрешении, ключе проекта, подтверждённом тарифе, бюджете и одобрении конкретного вызова. В режиме пилота подключить его нельзя.

**Local / Локальный интерфейс** · `atlas-local-plan/1` describes a future project runtime with no tools, no egress and a private Unix socket. This offline preview cannot start inference. Use **Local model** on the task for the built-in action finder.

Вкладка **Команда** показывает проект изолированной среды для универсальной языковой модели. Предпросмотр не запускает вычисления. Встроенный поиск действий доступен в разделе **Локальная модель** самой карточки.
