# Atlas 1.3 · Local text adapter / Локальная генерация

[Контракт Python](../generation.py) · [English](#english) · [Узкий экран](contract-mobile.png) · [Office](OFFICE.md)

## Проверка без подключения

**Генеративный адаптер не подключён.** В выпуске доступна проверка контракта без модели. Встроенный [поиск действий](LOCAL-MODEL.md) по-прежнему использует отдельную модель. Генерация текста в него не входит.

В ручной карточке откройте **Генерация → Проверить контракт**.

1. Разверните **Проверить JSON возможностей**. Сверьте пример. При изменении `network` на `true` проверка отклонит сетевой доступ. Введите только техническое описание без адресов, ключей, путей и личных данных. Проверка сверяет декларацию, не устанавливает подключение и не подтверждает изоляцию.
2. По умолчанию на вход проверки идёт встроенный вымышленный пример. Вы можете вручную выбрать цель, критерии, сводку или следующий шаг. Вложения, история, ссылки из отдельного поля и решения не передаются адаптеру. Проверьте выбранные строки сами. В них может быть конфиденциальная информация. Ограничение входа — 1 024 байта JSON в UTF-8.
3. Сверьте точный текст, проект, карточку, редакцию и назначение. Подтвердите за 90 секунд. В течение следующих пяти секунд отмените проверку в карточке или очереди, если передумали.
4. В журнале останется квитанция с пометкой **ТЕСТ**, идентификатором проверки, версией контракта и номером снимка. Рабочий результат, решения и план не меняются. Локальный снимок Atlas содержит полную карточку и шире выбранного входа. Храните резерв и экспорт в закрытой папке. Для нового запроса нужно новое назначение, в том числе после отмены.

![Проверка возможностей в Atlas](contract.png)

Проверка доступна владельцу в активном проекте. Переменная окружения `ATLAS_DISABLE_LOCAL=1` и режим `--pilot` запрещают запуск. Локальные вычисления и проверки генерации занимают один общий слот. Выход из сеанса и пауза останавливают ожидающие проверки. Перезапуск оставляет прерванную попытку в журнале без повторной отправки. Расход API — $0. На стороне сервера нет пути для включения генерации через JSON.

## Один запрос после отдельного согласия

Ниже приведён план. Веса, исполняемые файлы и лицензии этих сторонних компонентов не входят в дистрибутив. Получены только официальные метаданные. Перед пробой оператор сверяет происхождение, лицензии и хэши скачанных артефактов.

| Компонент | Зафиксированная версия | Размер |
|---|---|---|
| [Qwen2.5-0.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/commit/9217f5db79a29953eb74d5343926648285ec7e67) · [Apache-2.0](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/9217f5db79a29953eb74d5343926648285ec7e67/LICENSE) | `qwen2.5-0.5b-instruct-q4_k_m.gguf` · 9217f5db79a29953eb74d5343926648285ec7e67 | 491 400 032 байта |
| [llama.cpp b13880](https://github.com/ggml-org/llama.cpp/releases/tag/b13880) · [MIT](https://github.com/ggml-org/llama.cpp/blob/b13880/LICENSE) | `llama-b13880-bin-ubuntu-x64.tar.gz` · предварительный выпуск CPU Linux x64 | 24 931 771 байт |

Контрольные суммы SHA-256 по [метаданным Qwen](https://huggingface.co/api/models/Qwen/Qwen2.5-0.5B-Instruct-GGUF?blobs=true) и [релизу llama.cpp](https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b13880) приведены в том же порядке.

```text
74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db
968a0f3ce8e134d4495c13cbe3eedbbbd3f41e5955024181b2bdbf8d9d5cb2f6
```

- Всего **516 331 803 байта, 492,41 МиБ**. Жёсткий предел загрузки — **600 МиБ** с учётом любых дополнительных компонентов и повторов. Проверить свободное место с учётом распаковки. Только по отдельному разрешению, только на выделенной машине. Сначала проверить совместимость существующего Linux-окружения, CPU и зависимостей. При нехватке места, недоступности файлов, несовместимости или отказе доступа остановиться.
- Запуск в отдельном одноразовом непривилегированном контейнере без сети, сокетов хоста, ключей, папок проектов и доступа к базе Atlas. Веса доступны только для чтения. Один поток CPU, одна попытка, без GPU, максимум 30 секунд, 2 048 МиБ на всё дерево процессов, без дополнительного swap. Сверить реальные границы cgroup и остановить запуск при невозможности их обеспечить. Пик памяти измерить по счётчикам группы. Поле JSON `memoryEnforced` остаётся декларацией.
- Только вымышленная фраза «Монтаж завершён. Осталось проверить подсветку. Назови одно предстоящее действие». До 512 токенов вместе с системной обёрткой и ответом, выход до 32 токенов. Перед отправкой пересчитать токены фактическим токенизатором и получить отдельное одноразовое разрешение на точный ввод. Переключение на облако, инструменты, повтор и доступ к рабочим моделям запрещены.
- В будущем транспорт должен принять ответ только с совпадающими ID, хэшем входа и версией модели. Отмена и таймаут завершают дерево исполнителя и блокируют поздний ответ. Критерий — один содержательный ответ о подсветке в исходной карточке, подтверждённый предел памяти, отсутствие сети и повторов. Фактический пик памяти, совместимость бинарного файла и качество русского языка не проверены.

## English

**No generative runtime is connected.** Open **Generation → Check contract** on a manual assignment. Inspect the example capability declaration. A matching document grants no authority. The server accepts a strict schema with a CPU backend, resource caps, no network, tools, retention or fallback, and declared support for cancellation, isolation and memory enforcement. It never resolves a URL, executable or class from the document. A capability claim cannot prove an OS control.

The default preview uses a synthetic sample with no task fields. Select individual goal, criteria, summary or next-step fields only when needed. Review the exact input of up to 1,024 UTF-8 bytes. Approve within 90 seconds. Cancel from the card or queue within five seconds. The saved synthetic receipt has zero output tokens and never replaces the latest working result. The internal Atlas snapshot includes additional task fields. Protect archives and backups. Hand off before another check. The pilot and `ATLAS_DISABLE_LOCAL=1` block runs.

### Contract boundary

- `generationStatus` accepts a project ID and an optional JSON declaration up to 4 KiB. It always reports `connected: false`. Even a compatible declaration is discarded after inspection.
- `generationPreview` binds the owner session, project, assignment, revision, dependencies, selected fields, adapter identity and input digest. `generationAllow` consumes the ticket once. `generationCancel` invalidates the pending job. Results are checked again before commit. Restart never replays a job.
- The only adapter binding is a bounded in-memory synthetic transport. Its response must match the request ID, model, input hash, schema, fixed test text and zero usage. A live binding would require separate authorization, OS-level isolation, a reviewed response validator and a different source label.
- For the proposed **one** future CPU run use the exact versions and hashes above. The model and Linux binary total **492.41 MiB**. Count dependencies and retries against the 600 MiB download cap. Use a disposable unprivileged offline runtime, no shared workspaces or tokens, one CPU thread, a hard 2 GiB memory cap including child processes, no extra swap, a 30-second deadline, 512 context tokens and at most 32 output tokens. Verify capability enforcement and record actual peak memory. Stop on mismatch. No automatic retries, network access, cloud fallback or tools. No model weights or runtime were downloaded or bundled.

Run `python -B tests/check_generation.py` and `python -B tests/check_office_read.py` with Python 3.11+ from the extracted directory. On Windows with Edge, `python -B tests/check_browser.py --generation` exercises the actual launcher in a disposable workspace.
