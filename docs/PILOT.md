# Atlas 1.3.0 · Закрытый пилот Linux / Private Linux pilot

**RU** Версия для самостоятельной работы. Приватный пилот требует отдельной проверки. Сверяйте полную версию 1.3.0 в имени архива, исходном коде и заголовке сервера. При переходе с 1.2.0 сохраните её код и проверенную исходную копию базы до начала работ. Установщик отклоняет другой номер версии в пакете. Для обновления существующего пилота используйте раздел 4.

**EN** Standalone release. Private hosting requires separate validation. Verify the full 1.3.0 identifier in the archive name, source and server header. Before upgrading from 1.2.0, retain its code and a verified pre-upgrade backup. The installer rejects a different package version. Use section 4 to update an existing pilot.

**RU** Для одного владельца и синтетических проектов. Нужны Python 3.11+ с SQLite, systemd 255+, cgroup v2 и права оператора на отдельную службу. Проверьте, что ядро применяет seccomp и сетевые фильтры systemd. При сомнении остановитесь на проверке. Действующую локальную установку и её данные оставьте отдельно.

**EN** One owner, synthetic projects. Use Python 3.11+ with SQLite, systemd 255+, cgroup v2 and authorization to manage a dedicated unit. Verify kernel enforcement of seccomp and systemd network filters. When uncertain, stop after inspection. Keep local installations and data separate.

**RU** Владелец должен заранее утвердить отдельное DNS-имя для Atlas на закрытой сети, доверенный сертификат HTTPS на 443 и прокси на том же сервере с доступом только для владельца. Нужен отдельный origin без префикса пути. Исключите общий хост приложений, публичный вход, Funnel и заголовки подмены личности. Прокси должен сохранять исходные Host и Origin, ограничивать размер JSON-запроса до 1 450 000 байт, частоту запросов и таймауты. Отключите запись cookie и тела запросов. Скрипт не меняет DNS, VPN, прокси, правила доступа или пользователей.

**EN** Obtain approval for an exclusive private DNS hostname, trusted HTTPS on 443 and an owner-only reverse proxy on the same server. Use a separate origin without a path prefix. No shared application host, public ingress, Funnel or forwarded identity headers. Preserve the original Host and Origin. Limit JSON request bodies to 1,450,000 bytes, enforce rate limits and timeouts and exclude cookies and request bodies from logs. The tool leaves DNS, VPN, proxies, access controls and system accounts alone.

**RU** По умолчанию новая база пуста. Для проверки создайте синтетический проект и задачу вручную. В отдельной локальной установке или Compose можно явно задать `ATLAS_SAMPLE=ru`, `ATLAS_SAMPLE=en` либо `ATLAS_EMPTY=0` до первого запуска. Это не заполняет уже существующую базу. Не меняйте рабочий unit ради примеров.

**EN** A fresh database starts empty. Create a synthetic project and task for acceptance. For a separate local or Compose instance, set `ATLAS_SAMPLE=ru`, `ATLAS_SAMPLE=en` or `ATLAS_EMPTY=0` before first startup to load examples. This does not seed an existing database. Leave the installed service unit unchanged.

**RU** Входящий ZIP через прокси, принимающий только JSON, заблокирован. Чтение отдельного пакета задания требует `POST /api`, `Content-Type: application/zip` и `X-Atlas-Operation: readPacket` с пределом 10 МиБ. Для переноса проекта действует отдельный предел 37 МиБ. Оба сценария требуют проверки источника, прав владельца, обязательных заголовков и размеров отдельно по операциям. Сохраните строгий режим до отдельной проверки совместимости. Не повышайте общий предел JSON и не открывайте прямой доступ к приложению.

**EN** A JSON-only proxy blocks ZIP uploads. Reading a task packet uses `POST /api` with `Content-Type: application/zip` and `X-Atlas-Operation: readPacket`, capped at 10 MiB. Project transfer has a separate 37 MiB limit. Check the origin, owner access, required headers and size cap for each operation. Retain the restrictive profile until compatibility has been reviewed. Keep the general JSON limit and prevent direct access to the application.

## 1. Проверка без прав оператора / Unprivileged inspection

**RU** Работайте в новом закрытом каталоге в Bash. До выполнения кода сверьте SHA-256 ZIP с проверенным значением из независимого источника. Вводите сам хеш без имени файла. Внутренний манифест выявляет повреждения, подлинность источника проверяет оператор. В примерах используется официальный ZIP с манифестом.

**EN** Use Bash in a new private directory. Before running code, verify the ZIP against an independently trusted SHA-256. Enter just the digest. The internal manifest checks integrity. The operator authenticates the source. These steps use the release ZIP containing the manifest.

```bash
umask 077
zip=Qury-Atlas-1.3.0.zip
read -r -p 'Trusted ZIP SHA-256 > ' digest
(
  set -eu
  [[ "$digest" =~ ^[0-9a-f]{64}$ ]]
  printf '%s  %s\n' "$digest" "$zip" | sha256sum --strict -c -
  mkdir review130
  /usr/bin/python3 -I -B -m zipfile -e "$zip" review130
  cd review130/QuryAtlas
  sha256sum --strict -c SHA256SUMS.txt
  sh -n deploy/pilot-admin.sh
  systemd-analyze verify --man=no --generators=no deploy/qury-atlas-pilot.service
  python3 -B deploy/atlasctl.py preflight
)
```

**RU** Проверка не открывает порт, не записывает файлы и не управляет службами. По SSH можно передать скрипт на стандартный ввод команды `python3 -B - preflight`. Тогда `package=not_staged` и проверяется только сервер. Следуйте таблице ниже. При ошибке не выполняйте следующий блок.

**EN** Preflight never binds a socket, writes files or manages services. For a host-only SSH check pipe the script into `python3 -B - preflight` on the remote host. Expect `package=not_staged`. Stop on any error before continuing.

| JSON | RU | EN |
|---|---|---|
| `fresh` | Установку можно рассмотреть после проверки прав и приватного доступа. | Candidate for staging after permission and private access checks. |
| `update` | Распознан пилот. Сверьте `installed_version` и перейдите к разделу 4. Установка поверх заблокирована. | Existing pilot detected. Verify `installed_version` and follow section 4. First install refuses reuse. |
| `listener_identity` | PID может быть скрыт. Оператор должен повторить проверку из раздела 2 и подтвердить `pilot_listener_verified=true` до остановки службы. | The PID may be hidden. Repeat preflight as the operator in section 2 and require `pilot_listener_verified=true` before stopping the service. |
| `blocked` | Разберите `blockers`. Не освобождайте чужой порт, имя службы или каталог. | Resolve `blockers`. Leave other listeners, units and paths alone. |
| `operator=required`, `private_state=operator_check` | Нужен повторный запуск оператором для проверки закрытых путей. | An operator must repeat the check to inspect protected paths. |
| `package=verified` | Хеши файлов установки совпали. Остальной архив проверяет `sha256sum`. | All installation inputs match the manifest. Use `sha256sum` for the full archive. |

**RU** Минимальные ориентиры проверки — 512 МиБ доступной памяти, одно доступное ядро, 32 МиБ на разделе кода, 8 МиБ для конфигурации и 512 МиБ на разделе данных. Рассчитайте место для роста базы и отдельных резервов. Жёсткая квота диска не создаётся. Отдельно проверьте свободный TCP 18861, пользователя и группу, службу, её переопределения и каталоги. Для работающего пилота занятой порт и временная учётная запись возможны, принадлежность порта подтвердите до остановки.

**EN** Screening thresholds are 512 MiB available memory, one available CPU, 32 MiB for code, 8 MiB for configuration and 512 MiB for storage. Budget extra space for database growth and backups. No disk quota is created. Review port 18861, user and group, service, overrides and paths. A running pilot may own the listener and dynamic identity. Verify ownership before stopping it.

## 2. Первая установка / First installation

**RU** Продолжайте в том же терминале. Для пробного запуска введите согласованный HTTPS-origin в нижнем регистре без порта и завершающего слеша. Проверяется синтаксис, сетевые запросы к имени не выполняются. При обновлении пропустите пробный запуск и используйте блок подготовки архива ниже.

**EN** Continue in the same terminal. Enter the approved lowercase HTTPS origin with no port or trailing slash. Dry run checks syntax without contacting the hostname. For an update skip the dry run and proceed to release staging below.

```bash
read -r -p 'Dedicated private HTTPS origin > ' origin
python3 -B review130/QuryAtlas/deploy/atlasctl.py install --origin "$origin" --dry-run
```

**RU** Подготовка архива одинакова для первой установки и обновления. Используйте новый каталог под управлением root. Если имя занято, остановитесь и выберите новый каталог. Сверьте повторно полученные `status`, `operator=root`, `root_owned_release=true`, `package=verified`.

**EN** Both installation paths require a fresh root-controlled staging directory. Stop if it exists and choose a new one. Recheck `status`, `operator=root`, `root_owned_release=true` and `package=verified`.

```bash
work=/root/qury-atlas-130
src="$work/QuryAtlas"
unit=qury-atlas-pilot.service
app=/opt/qury-atlas-pilot
data=/var/lib/qury-atlas-pilot
(
  set -eu
  [[ "$digest" =~ ^[0-9a-f]{64}$ ]]
  sudo mkdir -m 0700 "$work"
  sudo install -m 0600 "$zip" "$work/release.zip"
  printf '%s  %s\n' "$digest" "$work/release.zip" | sudo sha256sum --strict -c -
  sudo /usr/bin/python3 -I -B -m zipfile -e "$work/release.zip" "$work"
  sudo /usr/bin/python3 -I -B "$src/deploy/atlasctl.py" preflight
)
```

**RU** Только для `fresh`. Ключ `--confirm-private` подтверждает проверку релиза, изоляции сервера и выделенного приватного доступа лично оператором. Скрипт создаёт только каталог кода, закрытый каталог конфигурации и новый unit. Успех — `status=staged`. При сбое сохраните частичные файлы для проверки. Повторный запуск при конфликте остановится.

**EN** For `fresh` only. With `--confirm-private` the operator confirms release authenticity, sandbox support and exclusive private access. The installer creates only the application tree, protected configuration directory and unit file. Expect `status=staged`. Review partial files after failure. Conflicts stop a rerun.

```bash
sudo /usr/bin/python3 -I -B "$src/deploy/atlasctl.py" install \
  --origin "$origin" --confirm-private
```

**RU** Установщик не запускает службу и не включает автозапуск. Убедитесь, что у других служб нет ожидающих изменений unit-файлов, поскольку `daemon-reload` перечитывает конфигурацию всего менеджера. Оператор отдельно запускает пилот.

**EN** Installation leaves the unit stopped and disabled. Confirm there are no unrelated pending unit changes because `daemon-reload` reloads manager configuration system-wide. The operator starts the pilot separately.

```bash
sudo systemctl daemon-reload && sudo systemctl start "$unit"
```

## 3. Приёмка / Acceptance

**RU** Служба использует DynamicUser и закрытый StateDirectory `/var/lib/qury-atlas-pilot`. При первом старте он должен быть пустым. Маркер `.atlas-pilot` закрепляет origin и исключает повторное использование в локальном режиме. Служба принимает HTTP только на `127.0.0.1:18861`. Фильтр запрещает исходящие вызовы connect. Проверки моделей и любые запуски, включая [учебных исполнителей](RUNS.md) и [локальную модель](LOCAL-MODEL.md), отключены. При приёмке убедитесь, что доступна только ручная работа. Лимиты составляют 256 МиБ памяти, 50% одного ядра и 64 задачи.

**EN** DynamicUser manages the identity and private StateDirectory `/var/lib/qury-atlas-pilot`. The first start requires empty storage. The `.atlas-pilot` marker pins the origin and prevents local reuse. Only `127.0.0.1:18861` accepts HTTP. The service blocks outbound connect calls, model probes and all runs, including [test runners](RUNS.md) and the [local model](LOCAL-MODEL.md). Confirm manual-only operation during acceptance. Limits are 256 MiB memory, 50% of one CPU and 64 tasks.

**RU** В полный комплект входят `local_model.py` и `generation.py`. В пилоте и при `ATLAS_DISABLE_LOCAL=1` проверочный запуск генерации заблокирован. В режиме `--pilot` адаптер всегда заблокирован, даже если `ATLAS_DISABLE_LOCAL` отсутствует или равен `0`. Обновление сохраняет ручной режим. Оставьте unit и его окружение без изменений.

**EN** The complete release includes `local_model.py` and `generation.py`. The pilot and `ATLAS_DISABLE_LOCAL=1` both block the synthetic generation run. The `--pilot` mode always blocks the adapter, even with `ATLAS_DISABLE_LOCAL` unset or `0`. The upgrade keeps the pilot manual. Leave the unit and its environment unchanged.

```bash
systemctl is-active "$unit"
systemctl show "$unit" -p MainPID -p User -p DynamicUser -p MemoryMax -p TasksMax -p CPUQuotaPerSecUSec
sudo ss -ltnp 'sport = :18861'
curl --noproxy '*' --max-time 4 --fail --silent --show-error -i http://127.0.0.1:18861/healthz
```

**RU** Сопоставьте PID, адрес прослушивания и заголовок `Server: QuryAtlas/1.3.0`. Ответ 200 сам по себе недостаточен. Одноразовую ссылку выпускайте только в закрытом терминале. Не сохраняйте её в журнале, истории команд, отчётах или снимках экрана.

**EN** Match the listener address and PID to the unit and check `Server: QuryAtlas/1.3.0`. HTTP 200 alone is insufficient. Issue the single-use URL in a private terminal. Keep it out of shell history, logs, screenshots and reports.

```bash
sudo /etc/qury-atlas-pilot/pilot-admin.sh issue
```

**RU** Проверьте вход через выделенный HTTPS, отметку «Сервер · пилот», версию, ручной режим, диагностику базы и время последней операции. Создайте тестовый проект и карточку. Начиная с 0.8.0 зарегистрируйте на ней запрос решения. Начиная с 0.9.0 отдельно проверьте на учебной карточке выборочное принятие запоздалого ответа и сохранение локальной правки. Закройте браузер. Выполните `sudo systemctl restart "$unit"`, получите новую ссылку и проверьте тот же ID, историю и, при наличии, состояние запроса. Убедитесь в отказе постороннему устройству. Только после приёмки разрешите автозапуск командой `sudo systemctl enable "$unit"`.

**EN** Sign in over dedicated HTTPS. Check **Server · pilot**, version, manual mode, database diagnostics and last operation time. Save a synthetic project and task. From 0.8.0 onward, record an owner request on it. From 0.9.0 onward, use a separate sample task to verify that a selective merge of a late reply preserves a local edit. Close the browser. Run `sudo systemctl restart "$unit"`, issue a new URL and confirm the same ID, history and request status where applicable. Verify access denial from an unauthorized device. Enable autostart only after acceptance with `sudo systemctl enable "$unit"`.

## 4. Резерв и обновление / Backup and update

**RU** Atlas 1.3.0 использует **схему SQLite 3**. При открытии базы со схемой 1 или 2 и при восстановлении такой копии средствами 1.3.0 Atlas сохраняет резерв перед переходом на схему 3. Оставьте место для этой копии. До первого запуска отдельно сохраните исходную базу через команду резервирования прежней версии, её контрольную сумму и соответствующий код. Для отката потребуется именно эта пара.

**EN** Atlas 1.3.0 uses **SQLite schema 3**. When opening a schema 1 or 2 database or restoring such a backup with 1.3.0, Atlas saves a backup before upgrading to schema 3. Allow space for that copy. Before first startup, separately retain a verified backup made with the previous release, its digest and the matching code. Rollback requires that original pair.

**RU** С 0.6.0 можно перейти прямо на 1.3.0 после проверки восстановления. Исходная база 0.6.0 использует схему 2. Оставьте исходную копию нетронутой. Для пробного восстановления 1.3.0 используйте отдельный пустой каталог. С версий 0.7.0–1.2.0 схема остаётся прежней. Старые версии не учитывают новые события, поэтому и при совпадении схемы возвращайте предыдущий код только с соответствующим исходным резервом. После отката сверяйте изменения, сделанные после резервирования, до любого повторного импорта.

**EN** You can upgrade directly from 0.6.0 to 1.3.0 after a successful restore rehearsal. The original 0.6.0 database uses schema 2. Keep its backup intact. Use a separate empty directory for a 1.3.0 trial restore. Versions 0.7.0–1.2.0 already use schema 3. Older releases do not account for newer events, so always revert code with its matching pre-upgrade backup. After rollback reconcile later changes before any repeat import.

**RU** Проверка восстановления в панели использует JSON по `POST /api`. Если прокси завершил запрос раньше фоновой операции, дождитесь её завершения и проверьте состояние перед повтором. При неопределённом результате остановитесь. Подготовленная копия `ATLAS_DATA/rollback-ready/atlas.sqlite3` не заменяет действующую базу. У неё нет маркера `.atlas-pilot`. Для её использования сначала выполните [штатное восстановление с привязкой HTTPS](BACKUP-RESTORE.md) в новый каталог. Для отката на 0.6.0 подходит только резерв исходной версии.

**EN** Recovery checks in the panel use JSON at `POST /api`. If the proxy times out while the worker is active, wait and verify the operation status before retrying. Stop if the outcome remains uncertain. The prepared `ATLAS_DATA/rollback-ready/atlas.sqlite3` copy stays inactive and lacks the `.atlas-pilot` marker. Before using it, perform an [origin-bound pilot restore](BACKUP-RESTORE.md) into a fresh directory. Rollback to 0.6.0 requires its original backup.

**RU** В панели версий 0.4.0–1.3.0 владелец может создать проверенную копию в `ATLAS_DATA/backups`. Предел — пять копий, автоматической перезаписи нет. Вынесите проверенный файл на отдельный защищённый носитель и сопоставьте SHA-256. Копия содержит данные всех проектов и загруженные вложения. Внешние файлы по ссылкам, сеансы, журнал диагностики и настройки в неё не входят.

**EN** The owner dashboard in versions 0.4.0–1.3.0 can create a verified copy in `ATLAS_DATA/backups`. It allows five copies and never overwrites them automatically. Move a verified copy to separate protected storage and check SHA-256. It covers every project and uploaded attachment. Linked external files, sessions, diagnostics history and configuration are separate.

**RU** Для обновления работающего пилота используйте раздел 1 и подготовку архива из раздела 2. Сверьте установленный код с прежним доверенным релизом. Проверка распознаёт поддерживаемые версии по файлам, версии и unit. При нестандартной конфигурации остановитесь. Блок установки `install` при обновлении запрещён.

**EN** For an existing running pilot use section 1 and the release staging block in section 2. Compare installed code with the trusted previous release. Preflight recognizes supported versions by files, version and unit. Stop for a customized setup. The `install` command rejects updates.

| Исходная версия / Source | Python | Назначение / Target |
|---|---|---|
| 0.3.0 | `atlas storage handoff execution adapters` | 1.3.0 · Добавить / Add `office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits local_model generation` |
| 0.4.0 / 0.5.0 | `atlas storage handoff execution adapters office operations` | 1.3.0 · Добавить / Add `calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits local_model generation` |
| 0.6.0 | `atlas storage handoff execution adapters office operations calendar_export` | 1.3.0 · Добавить / Add `project_changes owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits local_model generation` |
| 0.7.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes` | 1.3.0 · Добавить / Add `owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits local_model generation` |
| 0.8.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests` | 1.3.0 · Добавить / Add `reply_merge project_transfer transfer_validation recovery received model_routes permits local_model generation` |
| 0.9.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge` | 1.3.0 · Добавить / Add `project_transfer transfer_validation recovery received model_routes permits local_model generation` |
| 0.10.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation` | 1.3.0 · Добавить / Add `recovery received model_routes permits local_model generation` |
| 0.11.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery` | 1.3.0 · Добавить / Add `received model_routes permits local_model generation` |
| 1.0.0-rc.1 / 1.0.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery received` | 1.3.0 · Добавить / Add `model_routes permits local_model generation` |
| 1.1.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits` | 1.3.0 · Добавить / Add `local_model generation` |
| 1.2.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits local_model` | 1.3.0 · Добавить / Add `generation` |
| 1.3.0 | `atlas storage handoff execution adapters office operations calendar_export project_changes owner_requests reply_merge project_transfer transfer_validation recovery received model_routes permits local_model generation` | 1.3.0 · Замена полного комплекта / Replace the complete set |

**RU** Для каждой версии собирайте новый каталог из девятнадцати модулей Python и четырёх файлов web. Предыдущий каталог целиком сохраните в `$change/previous` до завершения приёмки и проверки восстановления. Unit, вспомогательный скрипт, origin и данные остаются на месте. Приостановите доступ через выделенный прокси и завершите все записи. Подготовьте отдельный доверенный носитель с ограниченным доступом. Пример использует уникальные имена для одного окна обслуживания. При повторении выберите новые имена для всех связанных файлов.

**EN** For every source version stage all nineteen Python modules and four web files in a new directory. Keep the entire old tree in `$change/previous` until acceptance and restore verification are complete. Keep the unit, helper, origin and data in place. Suspend access through the dedicated proxy and quiesce all writes. Prepare a separate trusted, access-controlled mounted volume. The example uses unique names for one maintenance window. Use new names throughout for another run.

```bash
read -r -p 'Absolute path to protected mount > ' vault
save="$vault/atlas-before130"
change=/opt/qury-atlas-change130
(
  set -eu
  [[ "$vault" = /* ]]
  sudo mountpoint -q -- "$vault"
  sudo mkdir -m 0700 "$save"
  sudo cmp "$src/deploy/$unit" "/etc/systemd/system/$unit"
  sudo cmp "$src/deploy/pilot-admin.sh" /etc/qury-atlas-pilot/pilot-admin.sh
  sudo /etc/qury-atlas-pilot/pilot-admin.sh backup before130
  sudo systemctl disable --now "$unit"
  test "$(systemctl show "$unit" -p ActiveState --value)" = inactive
  for file in backup-before130.sqlite3 .atlas-pilot
  do
    sudo test -f "$data/$file"
    sudo test ! -L "$data/$file"
    sudo install -m 0600 "$data/$file" "$save/$file"
    sudo cmp "$data/$file" "$save/$file"
  done
  sudo sha256sum "$save/backup-before130.sqlite3" "$save/.atlas-pilot"
  sudo /usr/bin/python3 -I -B "$src/deploy/atlasctl.py" preflight
)
```

**RU** Сохраните контрольные суммы, номер прежней версии и её проверенный ZIP отдельно. До переключения выполните [пробное восстановление](BACKUP-RESTORE.md) защищённой копии под непривилегированным пользователем на изолированной машине с прежней версией. Проверьте `update`, незанятый порт и свободную учётную запись после остановки. Если проверка не прошла, оставьте предыдущие файлы без изменений.

**EN** Store the checksums, previous version number and its verified ZIP separately. Before switching, rehearse [restore](BACKUP-RESTORE.md) of the protected copy offline as an unprivileged user with the previous version. Confirm `update`, a free port and a free identity after stopping. On failure leave the prior installation intact.

```bash
(
  set -eu
  test "$(systemctl show "$unit" -p ActiveState --value)" = inactive
  sudo /usr/bin/python3 -I -B "$src/deploy/atlasctl.py" preflight
  sudo mkdir -m 0700 "$change"
  sudo mkdir -m 0755 "$change/new" "$change/new/web"
  for file in atlas.py storage.py handoff.py execution.py adapters.py office.py operations.py calendar_export.py project_changes.py owner_requests.py reply_merge.py project_transfer.py transfer_validation.py recovery.py received.py model_routes.py permits.py local_model.py generation.py \
              web/app.css web/app.js web/mark.svg web/index.html
  do
    sudo install -m 0644 "$src/$file" "$change/new/$file"
    sudo cmp "$src/$file" "$change/new/$file"
  done
  sudo mv -T "$app" "$change/previous"
  sudo mv -T "$change/new" "$app"
  sudo systemctl start "$unit"
)
```

**RU** Повторите приёмку из раздела 3 до возобновления записей. Если перенос нового каталога прервался до старта, убедитесь, что путь `$app` полностью свободен, и верните туда `$change/previous`. После попытки запуска используйте полный откат ниже.

**EN** Repeat section 3 before resuming writes. If the directory switch was interrupted before startup, confirm `$app` is completely absent and move `$change/previous` back. After any attempted startup use full rollback below.

## 5. Остановка и откат / Stop and rollback

**RU** Для остановки первого пилота выполните `sudo systemctl disable --now "$unit"`. Отключите только его выделенный маршрут. Сохраните файлы и данные для проверки. Не используйте числовой UID службы вне systemd.

**EN** To decommission a first installation run `sudo systemctl disable --now "$unit"`. Revoke only its dedicated proxy route. Retain code and state for inspection. Never reuse a dynamic numeric UID outside systemd.

**1.3.0 → 1.2.0** · Для возврата используйте весь прежний комплект 1.2.0, его полный резерв и соответствующий маркер origin. Схема SQLite 3 общая. Изменённую базу 1.3.0 сохраните отдельно. Не запускайте на ней предыдущую версию.

Use the complete previous 1.2.0 release, its full pre-upgrade backup and the matching origin marker. Both versions use SQLite schema 3. Keep the newer database separate and never open it with the older release.

**RU** Откат возвращает каталог кода и базу из одного окна обслуживания. **Не открывайте базу со схемой 3 в Atlas 0.6.0 и более ранних версиях.** Верните каталог `$change/previous` целиком и используйте сохранённый до перехода `backup-before130.sqlite3`. Восстановление старой копии средствами 1.3.0 создаёт базу со схемой 3 и для такого отката не подходит. Сначала исключите новые записи. Изменения после резерва останутся только в отложенном каталоге и потребуют сверки вручную. Используйте сохранённые переменные и тот же origin. Сверьте обе суммы с сохранёнными значениями. Инструкция рассчитана на штатную ссылку DynamicUser и проверенный резерв SQLite, созданный предыдущей версией.

**EN** Restore the full code directory and database from the same maintenance window. **Never open a schema 3 database with 0.6.0 or earlier.** Restore the complete `$change/previous` tree with the original `backup-before130.sqlite3`. A restore made by 1.3.0 produces schema 3 and cannot roll back to those earlier releases. Freeze writes first. Newer changes remain in the retained directory for manual reconciliation. Use the original variables and origin. Compare both digests with the saved values. This procedure requires the standard DynamicUser link and a verified SQLite backup produced by the previous release.

```bash
sudo sha256sum "$save/backup-before130.sqlite3" "$save/.atlas-pilot"
```

```bash
(
  set -eu
  private=/var/lib/private/qury-atlas-pilot
  hold=/var/lib/private/qury-atlas-hold130
  sudo systemctl disable --now "$unit"
  test "$(systemctl show "$unit" -p ActiveState --value)" = inactive
  sudo test -d "$change/previous"
  sudo test -L "$data"
  test "$(sudo readlink -f "$data")" = "$private"
  sudo test ! -L "$private"
  sudo cmp "$private/.atlas-pilot" "$save/.atlas-pilot"
  sudo mkdir -m 0700 "$hold"
  sudo mkdir -m 0700 "$hold/restored"
  sudo install -m 0600 "$save/backup-before130.sqlite3" "$hold/restored/atlas.sqlite3"
  sudo install -m 0600 "$save/.atlas-pilot" "$hold/restored/.atlas-pilot"
  sudo cmp "$save/backup-before130.sqlite3" "$hold/restored/atlas.sqlite3"
  sudo mv -T "$private" "$hold/after-update"
  sudo mv -T "$hold/restored" "$private"
  sudo mv -T "$app" "$change/after-update"
  sudo mv -T "$change/previous" "$app"
  sudo systemctl start "$unit"
)
```

**RU** Systemd назначает права службе при старте. Повторите приёмку с исходной версией (0.3.0, 0.4.0, 0.5.0, 0.6.0, 0.7.0, 0.8.0, 0.9.0, 0.10.0, 0.11.0, 1.0.0-rc.1, 1.0.0, 1.1.0 или 1.2.0), получите новую ссылку и проверьте ID карточки, историю и вложение. Не возвращайте сеансы и не подменяйте отдельные файлы открытой базы. При прерывании сначала разберите состояние обоих каталогов. Не повторяйте переносы вслепую.

**EN** Systemd assigns directory ownership at startup. Repeat acceptance against the original version (0.3.0, 0.4.0, 0.5.0, 0.6.0, 0.7.0, 0.8.0, 0.9.0, 0.10.0, 0.11.0, 1.0.0-rc.1, 1.0.0, 1.1.0 or 1.2.0), issue a fresh URL and inspect a task ID, history and attachment. Keep sessions out of the restore. Never replace individual files of an open database. If interrupted, inspect both directory trees before resuming.
