# Atlas 1.4.0 · Локальная Qwen / Local Qwen

[English](#english) · [Файлы / Assets](#assets) · [Контракт / Contract](../generation.py) · [Запуск / Launcher](../qwen_atlas.py)

## Как выбрать режим

В карточке с ручным назначением откройте **Генерация**. При обычном запуске Atlas модель Qwen отключена.

- **Проверить контракт** даёт синтетическую квитанцию **ТЕСТ** без вызова модели. Описание возможностей в JSON до 4 096 байт можно сверить без сети. Не вводите адреса, пути или секреты. Даже верное описание не подключает модель и не доказывает изоляцию.
- **Qwen** генерирует короткий текст на процессоре владельца. Для этого владелец должен отдельно запустить Atlas из локальной консоли Windows. Проверка контракта для этого не требуется.
- [Поиск действия](LOCAL-MODEL.md) с `atlas-action-v1` работает отдельно. Он выбирает строку исходного текста.

Проверки 1.4.0 ограничены синтетическими сценариями. Реальный ответ Qwen через кнопку на конкретном компьютере и работа на сервере не подтверждены. Расход API — $0.

![Предпросмотр на синтетическом стенде](qwen.png)

## Подготовка на Windows

1. Нужны Python 3.11+ с SQLite, Docker Desktop с **локальным Linux-движком** для amd64, уже имеющийся [образ и три файла](#assets). Проверьте источник, лицензии, имена, размеры и SHA-256. Храните файлы в отдельной закрытой локальной папке вне приложения, репозитория и `ATLAS_DATA`. Не распаковывайте архив заранее. В Atlas нет загрузчика, образа, весов или сторонних бинарных файлов.
2. Если будете использовать тот же порт или базу, дождитесь завершения заданий и остановите прежний Atlas. Закрытие вкладки его не останавливает. В локальной консоли владельца откройте каталог распакованного выпуска. При необходимости задайте `ATLAS_DATA` для нужной базы и `ATLAS_PORT` для свободного порта. Замените `PATH_TO_ASSETS` абсолютным путём к подготовленной папке.

```powershell
python -I -B qwen_atlas.py --assets "PATH_TO_ASSETS" --open
```

3. Используйте только браузер этого компьютера и loopback. Запущенный таким образом процесс получает доступ к Docker. Не открывайте его через прокси, туннель или сеть. Не передавайте доступ к Docker веб-клиентам и серверным контейнерам. Режим недоступен при `--pilot`, `ATLAS_DISABLE_LOCAL=1` и в серверной сборке Docker. Чтобы отключить Qwen, остановите этот экземпляр и вернитесь к `Start-Atlas.cmd`.

Перед запуском можно заменить `--open` на `--check` для проверки без генерации. Для готовности требуется от 2 304 МиБ свободной памяти Windows и более 512 МиБ на диске временных файлов.

## Один запрос из карточки

1. Войдите как владелец. В активном проекте выберите ручное назначение без предыдущего запуска. Откройте **Генерация**, выберите Qwen и предпросмотр. Для пробы не отмечайте поля. В модель пойдёт только встроенная вымышленная фраза. С таким входом Qwen всё равно выполняет настоящую генерацию.
2. При необходимости отметьте цель (`goal`), критерии (`criteria`), сводку (`summary`) или следующий шаг (`next`). Предел для JSON — 1 024 байта UTF-8. Вложения, журнал, решения и отдельное поле ссылок не передаются. Удалите секреты и личные данные из выбранного текста. Сверьте точный ввод, источник, проект, карточку, редакцию и назначение.
3. Подтвердите один запрос в течение **90 секунд**. При истечении срока или изменении контекста заново откройте предпросмотр. До начала есть **5 секунд** на отмену. Для остановки используйте отмену в карточке или очереди либо поставьте выполнение на паузу.
4. Проверьте источник и ответ в истории карточки. Рабочий результат останется прежним. Ответ может быть ошибочным или оборваться из-за лимита. Он не разрешает никаких действий. Локальный снимок Atlas шире входа модели и содержит полную карточку. Защищайте журнал, экспорт и резерв.
5. Один подтверждённый запуск занимает назначение даже после отмены. Перезапуск Atlas не повторяет его. Сначала проверьте исход попытки. Для повтора используйте **Передать**, новое ручное назначение и новое разовое разрешение.

Если Qwen недоступна, проверьте способ запуска, движок, локальный образ, файлы и ограничения ниже. При несовпадении остановитесь. Для проверки без модели выберите **Проверить контракт** на отдельном назначении.

<a id="assets"></a>

## Файлы и пределы / Assets and limits

**Локальный образ / Existing local image** · `python@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f`

| Источник / Source | Имя в папке / Local filename | Байт / Bytes |
|---|---|---:|
| [Qwen2.5-0.5B-Instruct-GGUF · 9217f5d](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/commit/9217f5db79a29953eb74d5343926648285ec7e67) | `qwen2.5-0.5b-instruct-q4_k_m.gguf` | 491400032 |
| [llama.cpp b13880 · Ubuntu x64 CPU](https://github.com/ggml-org/llama.cpp/releases/tag/b13880) | `llama-b13880-bin-ubuntu-x64.tar.gz` | 24931771 |
| [Debian trixie · libgomp1_14.2.0-19_amd64.deb](https://deb.debian.org/debian/pool/main/g/gcc-14/libgomp1_14.2.0-19_amd64.deb) | `libgomp.deb` | 137148 |

**SHA-256** · [Лицензии / Licenses](THIRD_PARTY_NOTICES.md)

```text
74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db  qwen2.5-0.5b-instruct-q4_k_m.gguf
968a0f3ce8e134d4495c13cbe3eedbbbd3f41e5955024181b2bdbf8d9d5cb2f6  llama-b13880-bin-ubuntu-x64.tar.gz
72b7a1a33c48f3195efeb044111b34ae684b1e640bb6495c832443b798601cd5  libgomp.deb
```

| Контейнер Qwen / Qwen container | Предел / Limit |
|---|---|
| Процессор и память / CPU and memory | 1 CPU · 1 536 MiB |
| Сеть и дополнительный swap / Network and extra swap | Отключены / Disabled |
| Время всего контейнера / Total container time | 30 s |
| Контекст с ответом / Context including reply | 512 tokens |
| Ответ / Output | ≤ 32 tokens |

Пределы относятся к контейнеру модели. Для Windows, Docker Desktop и Atlas нужна дополнительная память. Даже при соблюдении лимита JSON ввод может не поместиться в контекст. Сократите его и проверьте снова.

## English

**Standard startup leaves Qwen off.** On a manual task, **Contract test → Check contract** produces a marked synthetic test receipt without calling any model. You can inspect capability JSON up to 4,096 bytes offline. Never enter paths, addresses or secrets. A declaration cannot enable a runtime or prove its isolation. The built-in [action finder](LOCAL-MODEL.md) separately quotes an existing line.

**Optional Qwen** generates short text on the owner's CPU. Version 1.4.0 checks cover synthetic scenarios only. They do not establish a successful live button run on your machine or a server deployment. API cost is $0.

### Windows setup

1. Use Python 3.11+ with SQLite and Docker Desktop running a **local Linux engine** for amd64. The [pinned image and three files](#assets) must already be available. Confirm provenance, licenses, filenames, sizes and hashes. Keep the files in a separate private local directory outside the app, repository and `ATLAS_DATA`. Keep the archive intact. Atlas bundles no downloader, weights, image or third-party binaries.
2. If reusing the port or database, finish pending runs and stop the old Atlas process. Closing a tab leaves it running. From the owner's local console in the extracted release directory, optionally set `ATLAS_DATA` for your database and `ATLAS_PORT` for a free port. Substitute the absolute asset directory.

```powershell
python -I -B qwen_atlas.py --assets "PATH_TO_ASSETS" --open
```

3. Keep this instance on loopback and use a browser on the same machine. The launcher needs Docker control privileges. Never expose this process via a proxy, tunnel or network. Do not grant Docker access to web clients or server containers. The Docker server build, `--pilot` and `ATLAS_DISABLE_LOCAL=1` exclude Qwen. To disable Qwen, stop this process and use `Start-Atlas.cmd`.

Replace `--open` with `--check` to check readiness without inference. Readiness requires at least 2,304 MiB free Windows memory and more than 512 MiB free on the temporary drive.

### One request on a task

1. Sign in as owner. Open an active project's unused manual assignment. Under **Generation**, choose Qwen and preview the input. Leave all fields unchecked for the built-in fictional sentence only. Qwen still performs real inference on that sample.
2. Optionally select `goal`, `criteria`, `summary` or `next`. The JSON limit is 1,024 UTF-8 bytes. Attachments, history, decisions and the separate links field are excluded. Remove sensitive details from selected text. Check the exact input, source, project, task, revision and assignment. A byte limit cannot guarantee the token budget. Shorten the input if needed. The [limits](#assets) apply to the model container. Allow additional memory for Windows, Docker Desktop and Atlas.
3. Approve once within **90 seconds**. Preview again after expiry or a context change. There is a **five-second delay** before execution. Cancel from the card or queue, or pause execution.
4. Check the source and response in task history. The working result stays intact. Text can be inaccurate or cut short and grants no authority. The internal Atlas snapshot includes the whole card beyond the selected input. Protect history, exports and backups.
5. One approved run consumes the assignment even after cancellation. Restart never replays the request. Check the outcome first. Use **Hand off** for a new manual assignment and approve again to retry.

If unavailable, verify startup mode, local engine, image, files and limits. Stop on any mismatch. To test without inference, use **Check contract** on a separate assignment.
