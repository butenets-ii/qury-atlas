# Qury Atlas 1.4.0 — сторонние компоненты и первоисточники

## 1.4.0

The [Windows launcher](../qwen_atlas.py) and Atlas integration are original [MIT](../LICENSE) code. The operator separately provides the optional components below. Atlas neither bundles nor downloads them. See [exact filenames, sizes, image digest and SHA-256](GENERATION.md#assets). Verify the applicable license and notices before use or redistribution.

[Запуск для Windows](../qwen_atlas.py) и интеграция с Atlas написаны авторами проекта под [MIT](../LICENSE). Внешние компоненты владелец предоставляет отдельно. Atlas их не распространяет и не скачивает. См. [имена, размеры и контрольные суммы](GENERATION.md#assets). Перед использованием или передачей проверьте лицензии и уведомления.

| Компонент / Component | Версия / Version | Условия / Terms |
|---|---|---|
| [Qwen2.5-0.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/commit/9217f5db79a29953eb74d5343926648285ec7e67) | Q4_K_M · `9217f5db79a29953eb74d5343926648285ec7e67` | [Apache-2.0](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/9217f5db79a29953eb74d5343926648285ec7e67/LICENSE) |
| [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13880) | b13880 · Ubuntu x64 CPU | [MIT](https://github.com/ggml-org/llama.cpp/blob/b13880/LICENSE) |
| [Debian trixie libgomp1](https://deb.debian.org/debian/pool/main/g/gcc-14/libgomp1_14.2.0-19_amd64.deb) | `14.2.0-19` · amd64 · `libgomp.deb` | [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html) WITH [GCC-exception-3.1](https://www.gnu.org/licenses/gcc-exception-3.1.html) |
| [Docker Desktop](https://docs.docker.com/subscription/desktop-license/) · [Python image](https://hub.docker.com/_/python) | local Linux engine · [digest](GENERATION.md#assets) | Docker Desktop terms and individual image component licenses / Условия Docker Desktop и лицензии компонентов образа |

## 1.3.0

The [generation contract](GENERATION.md), offline check, synthetic reply, tests and Office review changes are original Atlas contributions under [MIT](../LICENSE). The check bundles no generative model, model weights, provider SDK or additional runtime.

Контракт генерации, автономная проверка, синтетический ответ, тесты и изменения сверки Office входят в собственный код Atlas под лицензией MIT. Для проверки не распространяются веса генеративной модели, SDK провайдера или дополнительная среда выполнения.

## 1.2.0

The Atlas contributors created [`atlas-action-v1`](../local_model.py) and its synthetic English and Russian training examples for this project. The model, code and new synthetic Office scenario are covered by the [MIT license](../LICENSE). Inference uses the Python standard library on CPU. This release adds no third-party model weights, external training corpus, provider SDK or additional Python package.

Авторы Atlas создали [модель](../local_model.py) и синтетические обучающие примеры на русском и английском для этого проекта. На модель, код и новый учебный сценарий Office распространяется лицензия MIT. Для вычислений на процессоре достаточно стандартной библиотеки Python. Сторонние веса, внешние обучающие наборы и дополнительные библиотеки в выпуск не добавлялись.

## 1.1.0

The approval queue, two deterministic fixtures and sample screenshots are original Atlas work under MIT. The checks use the Python standard library and the existing browser UI. No models, provider SDKs or third-party assets are bundled.

## 1.0.0

The Linux restart change uses Python's standard socket server. No additional runtime, container images or third-party code are included.

## 1.0.0-rc.1

The new packet reader, onboarding artwork and example flow are original MIT-licensed Atlas work. Only the Python standard library and browser APIs are used. Screenshots contain synthetic records.

Qury Atlas is original code under the [MIT license](../LICENSE). The references below informed design choices. No code, branding, fonts, enterprise features, bundled runtime or dependencies from these projects are distributed. Python, SQLite and the browser are provided by the operator. The Docker base image is a separate download.

## Состав поставки

Серверный код Atlas, разметка HTML, стили CSS, JavaScript и графика SVG написаны с нуля. Не включены фрагменты чужого кода, фирменное оформление, сторонние модели и компоненты Enterprise. Для перечисленных ниже проектов нет скопированных файлов или модификаций. Названия приведены для идентификации источников. Ссылки на лицензии относятся к указанным версиям исходных проектов.

Владелец предоставляет [Python 3.11+](https://docs.python.org/3/license.html) с модулем [sqlite3](https://docs.python.org/3/library/sqlite3.html), встроенной [SQLite](https://sqlite.org/copyright.html) и современный браузер. Зависимости устанавливать через pip не требуется. Базовый образ для серверной сборки поставляется отдельно. До распространения собранного образа нужно проверить лицензии его конкретного состава.

Если в будущем в поставку войдут внешние исходники, для каждого файла здесь следует указать репозиторий, тег или коммит, исходный путь, применимую лицензию, авторские уведомления и изменения.

## Изученные решения

Проверено 1 января 2027 года. Теги и корневые лицензии сверены по релизам. Ссылки на текущую документацию описывают поведение на дату проверки. Сторонние системы в рамках изучения не запускались.

### Paperclip

[v2026.1221.0 · f5ed6c4](https://github.com/paperclipai/paperclip/releases/tag/v2026.1221.0) · [MIT, © 2025 Paperclip AI](https://github.com/paperclipai/paperclip/blob/v2026.1221.0/LICENSE)

[Сервер Node.js и интерфейс React](https://github.com/paperclipai/paperclip/blob/v2026.1221.0/README.md) ведут задачи, роли, согласования и расходы. В Atlas полезны [переписка и передача вместе с сообщением](https://github.com/paperclipai/paperclip-docs/blob/main/docs/experimental/task-chat.md), [явные блокеры и один активный исполнитель](https://github.com/paperclipai/paperclip-docs/blob/main/docs/guides/day-to-day/issues.md). Снимок, закрытие прежнего запуска, назначение и запись события должны проходить одной транзакцией. Автономные запуски исключены.

В [открытой заявке №11288](https://github.com/paperclipai/paperclip/issues/11288) описано чтение файлов соседних организаций процессами с общим UID. Для будущего исполнения в Atlas планируются отдельный UID и контейнер на проект с доступом только к рабочему каталогу этого проекта.

В [бюллетенях безопасности](https://github.com/paperclipai/paperclip/security/advisories) отмечены [наследование личных подключений](https://github.com/paperclipai/paperclip/security/advisories/GHSA-gqqj-85qm-8qhf), [пропущенная проверка доступа к организации](https://github.com/paperclipai/paperclip/security/advisories/GHSA-47wq-cj9q-wpmp) и [доверие локальному запросу без проверки Host](https://github.com/paperclipai/paperclip/security/advisories/GHSA-x8hx-rhr2-9rf7). Важные меры для Atlas — проверять пользователя и проект на сервере, ограничивать Host и Origin, исключить наследование профиля владельца. Бюллетени относятся к указанным в них версиям. Уязвимость выбранного тега не установлена.

### OpenHands

[v1.60.1 · c9efdf1](https://github.com/OpenHands/OpenHands/releases/tag/v1.60.1) · [MIT, © 2025 OpenHands contributors](https://github.com/OpenHands/OpenHands/blob/v1.60.1/LICENSE)

[Agent Canvas и сервер](https://github.com/OpenHands/OpenHands/blob/v1.60.1/README.md) разделены. [REST и WebSocket](https://docs.openhands.dev/overview/introduction) связывают клиента, исполнителя и рабочую область. [Сохранённое состояние SDK](https://docs.openhands.dev/sdk/guides/convo-persistence) содержит события, настройки и потенциально секреты. [Смена агента ACP](https://github.com/OpenHands/docs/blob/main/openhands/usage/agent-canvas/acp-agents.mdx) применяется к следующим диалогам. В Atlas сохраняется ID задачи, новый запуск получает разрешённую сводку. Внутреннюю сессию и учётные данные между провайдерами не переносим. Условия Enterprise отдельно не исследовались.

### OpenCode

[v2.7.0 · 0bca64a](https://github.com/anomalyco/opencode/releases/tag/v2.7.0) · [MIT, © 2025 opencode](https://github.com/anomalyco/opencode/blob/v2.7.0/LICENSE)

[Документация сервера](https://opencode.ai/docs/server/) перенаправляет на [экспериментальный HTTP API](https://opencode.ai/docs/build/api). Модель и агента можно выбирать для следующего вызова. Отправка задания подтверждает постановку в очередь, завершение определяется отдельным событием или чтением результата. В Atlas эти статусы следует различать, а внешний ID сессии хранить внутри адаптера. Перед подключением нужна проверка схемы установленной версии.

### LibreChat

[v0.9.0 · 1587bdc, предварительный релиз](https://github.com/LibreChat-AI/LibreChat/releases/tag/v0.9.0) · [MIT, © 2026 LibreChat](https://raw.githubusercontent.com/LibreChat-AI/LibreChat/v0.9.0/LICENSE)

[Клиент и Node.js API](https://raw.githubusercontent.com/LibreChat-AI/LibreChat/v0.9.0/package.json) разделены. Полезны [выбор модели для следующего сообщения с сохранением авторства](https://github.com/LibreChat-AI/docs/blob/main/content/docs/user_guides/models.mdx) и [навигация по проектам](https://www.librechat.ai/docs/user_guides/projects). [Общая память](https://www.librechat.ai/docs/features/memory) может попадать в новые чаты. В Atlas контекст ограничивается выбранным проектом и задачей.

[Продолжение обзора — Vibe Kanban, OpenAgents, Open WebUI, ACP и MCP](SOURCES-2.md)

## 0.3.0

Пакеты передачи, шаблон systemd и проверки написаны для Atlas. Сторонний код и библиотеки к выпуску не добавлены. Python, systemd и браузер предоставляются системой пользователя.

## 0.4.0

Код импорта, журнал операций и установщик написаны для Atlas на стандартной библиотеке Python. Новые библиотеки в ZIP не входят. Dockerfile использует официальный внешний образ Python по digest. Образ, его системные пакеты, Docker и OpenSSL не распространяются в релизном архиве.

## 0.5.0

The review workflow, task map and updated fixtures are original to this project. No added dependencies, copied code or third-party artwork.

## 0.6.0

Weekly review and calendar generation are original code using the Python standard library and browser APIs. The file format follows [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545). No new runtime dependencies.

## 0.11.0

The recovery worker, owner dashboard, checks and synthetic screenshots are original Atlas work under MIT. Python standard library, SQLite and standard browser APIs are used. No external source, packages, fonts or binaries were added.

## 0.10.0

The transfer format, validation code, previews, tests and synthetic screenshots are original Atlas materials under MIT. This release uses Python standard library modules and browser APIs. No new third-party code, binaries, services, fonts or packages are bundled.

## 0.9.0

The field comparison, review journal, rollback code, tests and synthetic screenshots are original Atlas work covered by MIT. This release adds no third-party source, runtime dependencies or bundled fonts.

## 0.8.0

Owner requests, offline forms, tests and screenshots are original Atlas materials under MIT. The standard library and browser provide the JSON, SQLite, file and DOM interfaces. No additional third-party code or packages are distributed.

## 0.7.0

The change feed, read receipts and focus controls are original code. The release adds no third-party dependencies or external services.
