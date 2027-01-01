# Qury Atlas 1.4.0 · Развёртывание / Deployment

## Локальный запуск / Local use

**RU** · Из корня релиза запустите первое действие ниже. Нужен Python 3.11+ с SQLite. В Linux используйте `python3`, если команды `python` нет. Выберите отдельный закрытый каталог данных вне исходников через `ATLAS_DATA`. По умолчанию используется `state`. Для работы без автоматического открытия браузера запустите вторую команду и выполните третью из другого терминала с тем же окружением.

**EN** · From the release root, run the first command. Use Python 3.11+ with SQLite and substitute `python3` on Linux if necessary. Point `ATLAS_DATA` at a private directory outside the source tree. The default is `state`. For a headless start, use the second command and run the third in another terminal with the same environment.

```sh
python -B atlas.py --open
```

```sh
python -B atlas.py --serve
```

```sh
python -B atlas.py --issue
```

**RU** · Адрес по умолчанию — `http://127.0.0.1:18861/`. При конфликте задайте свободный `ATLAS_PORT` перед запуском и выдачей ссылки. Держите ссылку для входа в тайне. Используйте доверенную машину и отдельный профиль браузера. Cookie могут передаваться на другие порты того же имени. Остановите процесс клавишами Ctrl+C в его терминале.

**EN** · The default URL is `http://127.0.0.1:18861/`. If busy, set `ATLAS_PORT` to a free port before starting the service and issuing links. Keep sign-in links private. Use a trusted machine and a separate browser profile. Cookies may reach other ports on the same host. Stop the process with Ctrl+C in its terminal.

**RU** · Новая база по умолчанию пуста. Для учебных проектов перед первым запуском задайте `ATLAS_SAMPLE=ru` или `ATLAS_SAMPLE=en`. Переменная `ATLAS_EMPTY=1` отключает примеры. Существующая база от этого не меняется. [Учебные исполнители](RUNS.md) используют отдельные условные единицы. В режиме `--pilot` они отключены.

**EN** · A new database starts empty by default. Set `ATLAS_SAMPLE=ru` or `ATLAS_SAMPLE=en` before the first start for sample projects. Set `ATLAS_EMPTY=1` to skip samples. Existing databases are unaffected. [Test runners](RUNS.md) use separate training units. They are disabled under `--pilot`.

**RU** · Чтобы полностью заблокировать [локальную модель](LOCAL-MODEL.md), задайте `ATLAS_DISABLE_LOCAL=1` в окружении процесса Atlas до запуска. При отсутствии переменной или значении `0` сохраняются проверки лимита и разового разрешения владельца. Лимит нового проекта равен 0. Для контейнера проверьте значение именно внутри окружения службы. В режиме `--pilot` действует безусловный запрет.

**EN** · To block the [local model](LOCAL-MODEL.md) completely, set `ATLAS_DISABLE_LOCAL=1` in the Atlas process environment before startup. With this variable unset or `0`, project limits and one-time owner approval still apply. The initial project limit is zero. For containers, verify the service environment inside the container. The `--pilot` service always blocks the adapter.

**RU** · [Qwen](GENERATION.md) доступна только при отдельном запуске для Windows. В серверном Docker и ручном пилоте Qwen недоступна. Не подключайте к ним сокет Docker или файлы модели. Проверка контракта использует синтетический ответ и в пилоте запрещена.

**EN** · [Qwen](GENERATION.md#english) requires the separate Windows launcher. Neither the Docker server nor the manual pilot supports it. Never mount a Docker socket or model assets into these services. The contract check uses a synthetic reply and is disabled in the pilot.

## Закрытый контейнер / Private container

**RU** · Вариант для одного владельца в закрытой сети. Не публикуйте встроенный HTTP-сервер в интернете. Нужны обновлённый Docker Engine 28+ на Linux, Compose, свободный локальный порт и отдельное имя за доверенным HTTPS-прокси. Ограничьте доступ на прокси, сохраните исходные Host и Origin, задайте тайм-ауты и лимиты запросов. На хосте подготовьте отдельный локальный каталог с правами 0700 и владельцем, соответствующим UID/GID контейнера с учётом преобразования идентификаторов. Не используйте папку исходников. Проверьте, что имя проекта Compose свободно.

**EN** · This example is for one owner on a private network. Keep the built-in HTTP server off the public internet. Use a patched Docker Engine 28+ on Linux, Compose, a free loopback port and a dedicated hostname behind a trusted HTTPS proxy. Restrict proxy access, preserve the original Host and Origin, and apply timeouts and request limits. Prepare a dedicated local data directory outside the source tree with mode 0700. Match its owner to the container UID/GID, accounting for any user namespace mapping. Check for an existing Compose project with the same name first.

| Параметр / Setting | Значение / Value |
|---|---|
| `ATLAS_ORIGIN` | Точный внешний HTTPS-адрес без пути и завершающего `/` / Exact browser HTTPS origin, no path or trailing slash |
| `ATLAS_HOST_DATA` | Абсолютный путь существующего каталога / Absolute path to the prepared host directory |
| `ATLAS_DATA` | `/data` в контейнере / inside the container |
| Прокси / Proxy upstream | `http://127.0.0.1:18861` → `8080` в контейнере / inside the container |
| UID/GID | `18741:18741` |
| Лимиты / Limits | 0.5 CPU · 256 MiB RAM · 64 PID · 16 MiB tmpfs |
| `ATLAS_RESTART` | `no` по умолчанию / by default. `unless-stopped` после проверки / after validation |

**RU** · Замените оба примера ниже. Сборка может загрузить базовый образ. Прокси и сертификат настраиваются отдельно. Переменные нужны для всех последующих команд Compose.

**EN** · Replace both placeholders below. Building may fetch the base image. Configure the proxy and its certificate separately. Keep these variables set for subsequent Compose commands.

```sh
export ATLAS_HOST_DATA='/absolute/path/to/private-state'
export ATLAS_ORIGIN='https://atlas.example.invalid'
docker compose -f deploy/compose.yaml config --quiet
docker compose -f deploy/compose.yaml build atlas
docker compose -f deploy/compose.yaml up -d --no-build --pull never atlas
docker compose -f deploy/compose.yaml ps atlas
docker compose -f deploy/compose.yaml port atlas 8080
```

**RU** · Проверьте публикацию только на `127.0.0.1` и отказ в доступе с посторонних устройств. `/healthz` показывает доступность процесса. Получите одноразовую ссылку в своей закрытой консоли, войдите через HTTPS и проверьте сохранение тестовой задачи после перезапуска. Конфигурация провайдеров `ATLAS_CONNECTIONS` хранится отдельно от данных и исходников. Она не включена в образ и не подключена этим Compose. Сеть bridge сама по себе не блокирует исходящие подключения.

**EN** · Confirm a loopback-only binding and denied access from unauthorized devices. `/healthz` checks process availability. Issue a one-time link in a private console, sign in over HTTPS and verify a test task survives a restart. Keep `ATLAS_CONNECTIONS` separate from data and source code. This image and Compose configuration omit provider settings. Bridge networking alone does not block outbound connections.

```sh
docker compose -f deploy/compose.yaml exec -T atlas python -B atlas.py --issue
```

## Обновление с 1.3.0 / Upgrading from 1.3.0

**RU** · Перед сменой версии дождитесь завершения запусков и сверьте неопределённые результаты. Сохраните проверенную резервную копию и исходный комплект 1.3.0. Распакуйте `Qury-Atlas-1.4.0.zip` в отдельный каталог. Проверьте SHA-256 архива и его манифест до запуска. Остановите только прежний Atlas. Используйте прежний путь к данным с новым комплектом. Для Docker проверьте имя проекта Compose и образ `qury-atlas:1.4.0`. Примените команды сборки и запуска выше, сохранив тот же проект. Сверьте версию, ID задач, назначения и историю. Службу systemd обновляйте по [отдельной инструкции](PILOT.md).

**EN** · Before switching versions, let runs finish and reconcile uncertain outcomes. Retain the verified backup and full 1.3.0 distribution. Extract `Qury-Atlas-1.4.0.zip` to a separate directory. Verify the archive SHA-256 and manifest before starting. Stop only the old Atlas instance. Reuse its data path with the new release. For Docker, check the Compose project name and `qury-atlas:1.4.0` image. Run the build and start commands above under the same project. Check the version, task IDs, assignments and history. Follow the [separate systemd instructions](PILOT.md) for that deployment.

## Остановка и откат / Stop and rollback

```sh
docker compose -f deploy/compose.yaml stop atlas
```

**RU** · До обновления сохраните комплект 1.3.0, ID образа, настройки и [полный проверенный резерв](BACKUP-RESTORE.md). Обе версии используют схему SQLite 3. Для отката остановите 1.4.0, сохраните её данные отдельно и восстановите резерв до обновления средствами 1.3.0 в новый пустой каталог. Укажите этот каталог в `ATLAS_HOST_DATA`, проверьте права и запустите прежний комплект с сохранённым образом. Сверьте ID задач, историю и вложения.

**EN** · Before upgrading, retain the 1.3.0 release, image ID, configuration and [verified full backup](BACKUP-RESTORE.md). Both releases use SQLite schema 3. To roll back, stop 1.4.0, preserve newer data separately and restore the pre-upgrade backup with 1.3.0 in a new empty directory. Set `ATLAS_HOST_DATA` to that directory, verify permissions and run the previous release with its saved image. Check task IDs, history and attachments.

[Изолированный ручной пилот на Linux / Manual-only systemd pilot](PILOT.md)
