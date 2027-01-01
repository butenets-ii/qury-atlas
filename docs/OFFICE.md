# Office 1.4.0 · Очередь изменений и импорт / Review queue and file import

## По-русски

Atlas сравнивает технический JSON с последней принятой сводкой одного проекта. Владелец решает, какие сведения сохранить. Atlas не опрашивает Office, не скачивает доказательства и не пишет в исходную систему. Предметные записи остаются у источника. Будущая [сетевая интеграция](ADAPTERS.md) потребует отдельного согласования.

### Настроить очередь владельца

1. Выберите учебный проект без привязки и предыдущих сверок Office. Владелец открывает **Office → Импорт настроек**. Скачайте **Пример А · JSON** либо **Пример Б · JSON** и в том же окне выберите сохранённый файл. Обе серии встроены в Atlas. Сведения о внешних системах не нужны.
2. Нажмите **Предпросмотр**. Сверьте ID проекта, источник, область, количество версий и SHA-256. Закройте окно без записи или нажмите **Подключить учебный канал**. Подтверждение закрепляет одну область за одним проектом. Оно не создаёт карточек и не обращается к источнику. Переключение канала и обход очереди через прямой импорт закрыты.
3. Нажмите **Получить снимок · r1**. Для каждой строки видны прежнее и поступившее значения. Выберите **Принять** для новой карточки `TASK-101`, **Отклонить** для состояния источника, оставьте сборку и вторую карточку в состоянии **Отложить**. Нажмите **Сохранить решения**. Для серии Б в первой версии только одна карточка.
4. Проверьте итог версии. Принятые строки изменили сводку или создали карточки. Отклонённые окончательно закрыты для этой версии. Отложенные не внесли изменений и доступны через **Продолжить сверку** даже после перезапуска. Фильтр показывает конфликты или конкретный выбор. Сохранение охватывает все строки, включая скрытые фильтром.
5. Завершите отложенные строки до следующей версии. В карточке `TASK-101` задайте своё название и срок. При сверке r2 выберите фильтр **Конфликты**. Принятие названия источника сохранит локальную правку. Повторное чтение завершённой версии не создаёт новых записей. При изменении данных после предпросмотра откройте очередь заново.

Скачиваемый отчёт считает рассмотренные версии и окончательные решения. Отложенные строки видны в очереди. До начала работы выберите один способ для проекта — очередь из настроек или прежний импорт снимка. Для второго способа используйте отдельный проект и свободную область.

### Снимки без настроенного канала

Владелец выбирает версию встроенного источника в открытом проекте. Atlas получает те же данные при каждом чтении этой версии. Сетевых запросов к Office нет. Все изменения поступают на обычную сверку. Создание карточек и привязка источника требуют подтверждения. Для каждого примера нужен отдельный учебный проект.

1. В первом проекте откройте **Office → Получить снимок · Пример А · r1**. Проверьте данные и примите все четыре строки. В **Карточки в Atlas** найдите соответствие между внешним `TASK-101` и локальной карточкой. Перейдите в неё, задайте своё название и срок.
2. Вернитесь в Office. Откройте **Сравнить с примером А · r2**. Сравните пять строк. Изменение названия конфликтует с вашей правкой. Отметьте состояние источника, название `TASK-101` и статус `TASK-102`. Подтвердите выбор. В сводке появятся `ready`, `Verify restore` и `review`. Сборка и доказательство останутся прежними. В карточке сохранятся ваши название и срок.
3. Нажмите **Получить обновление А · r3**. У источника `TASK-101` закрыта, `TASK-102` отсутствует и появилась `TASK-103`. Отметьте статус `TASK-101` и создание `TASK-103`. Подтвердите выбор. В Atlas первая задача сохраняет свой статус, вторая остаётся доступной по прежнему ID. Третья получает собственную карточку.
4. Нажмите **Повторить чтение А · r3**. Счётчики сверок и число карточек не изменятся. После полного отказа можно повторно прочитать рассмотренную версию или проверить следующую, если она есть. Для нового выбора нужна более высокая ревизия.
5. Во втором проекте выберите **Получить снимок · Пример Б · r1**, затем проверьте обновление до r2. У этой серии собственная карточка `TASK-101` и свои доказательства. Сверка не меняет первый проект.

Если карточка изменилась после предпросмотра, повторите чтение перед подтверждением. Для собственных файлов используйте **Выбрать пакет**. Встроенные версии служат для проверки обмена на вымышленных сведениях.

### Свой пакет

Получите ожидаемый SHA-256 отдельно по доверенному каналу. Укажите его при загрузке. Любой пробел, смена кодировки или перевода строки меняет хеш. Сверка подтверждает совпадение байтов, но не личность отправителя. Проверьте проект, источник, область, время наблюдения и каждую строку.

- Первый принятый выбор, даже одно поле, закрепляет `source` и `scope` за проектом. Другим пакетом их не сменить. До первого импорта сделайте [резервную копию](BACKUP-RESTORE.md). Полный отказ записывается в журнал без привязки и без изменения рабочей сводки. Закрытие предпросмотра ничего не сохраняет.
- Выбирайте `health` и `build` отдельно. До первого принятия их значения пусты. Новая задача выбирается целиком и попадает в очередь с первым разрешённым профилем, ролью `Review` и моделью `manual`.
- Для существующей задачи отдельно выбираются `title`, `status` и `evidence`. Рабочая сводка объединяет выбранные значения с прежними. Локальный заголовок, статус, заметки и исполнитель сохраняются. Значение `done` у источника не закрывает задачу Atlas. Пропавший ID отмечается как конфликт без возможности удаления.
- Изменение принятых сведений карточки или сборки у присутствующей в пакете задачи повышает её ревизию. Старый ответ на передачу потребует сверки. У карточки отображается ревизия последнего изменения её технических сведений. В сводке указаны ревизия и SHA-256 последнего частично или полностью принятого **входного файла**. Его хеш не описывает объединённую сводку.

Принимайте только разрешённые обезличенные данные. Не кодируйте в псевдонимах имена, адреса, секреты и номера дел. В журнале, экспорте проекта и резервных копиях сохраняется исходный файл, включая отклонённые сведения. В ручной ZIP данные Office входят только при явном выборе. Atlas не добавляет служебные ID и хеши в запрос модели. Доказательство содержит ID и заявленный хеш. Сам материал и его достоверность проверяют отдельно.

## English

Atlas compares a technical JSON snapshot with the selected project's last accepted summary. The owner chooses what to keep. Office retains its business records. Atlas never polls the source, downloads proof files or writes back. A future [live adapter](ADAPTERS.md) would require separate approval.

### Set up an owner review queue

1. Select a disposable project with no Office binding or previous Office reviews. As owner, choose **Office → Import settings**. Download **Sample A · JSON** or **Sample B · JSON** and select the saved file in the same window. Both series are built in.
2. Select **Preview**. Check the project ID, source, scope, revision count and SHA-256. Close without saving or choose **Enable sample channel** to reserve that scope for this project. This creates no tasks and contacts no source. The binding is permanent. Direct file import cannot bypass the queue.
3. Select **Fetch snapshot · r1**. Compare the previous and incoming values. Try **Accept** for the new `TASK-101` card and **Decline** for source health. Leave build and the second card on **Defer**. Choose **Save choices**. Sample B has only one initial card.
4. Accepted rows update the summary or create cards. Declined rows are final for that revision. Deferred rows make no changes and remain available through **Resume review** after a restart. Filter by conflict or choice. Saving includes rows hidden by filters.
5. Resolve the deferred rows to unlock the next revision. Edit the local title and date on `TASK-101`. Filter r2 by **Conflicts**. Accepting the source title preserves local edits. Reading a finished revision again adds no entries. Reopen the queue if data changed after preview.

The downloaded receipt counts reviewed revisions and final decisions. The queue shows outstanding rows. Choose either configured reviews or the original snapshot import below. Use separate projects and available scopes to try both methods.

### Samples without a configured channel

The owner requests a built-in revision from the project's Office tab. The same revision always returns identical bytes. Atlas makes no network request to Office. All observations use the regular review process. A preview creates no cards and binds no source. Use a separate disposable project for each sample.

1. In the first project, choose **Office → Fetch snapshot · Sample A · r1**. Accept all four rows. Open **Cards in Atlas** to find the local task linked to `TASK-101`. Follow the link and change the task title and due date.
2. Return to Office and select **Compare sample A · r2**. Inspect five changes. The incoming title conflicts with your edit. Select source health, the title of `TASK-101` and status of `TASK-102`. Confirm. The summary shows `ready`, `Verify restore` and `review`. Earlier build and evidence remain. The local task keeps your title and due date.
3. Choose **Fetch update A · r3**. The source marks `TASK-101` done, omits `TASK-102` and adds `TASK-103`. Select the new status and creation of `TASK-103`. Confirm. In Atlas, the first card retains its local status, the second keeps its ID and the third gets its own card.
4. Choose **Read again A · r3**. Review totals and card count stay the same. After a full rejection you can repeat the read or check the next available revision. Reconsidering a declined change requires a newer revision.
5. In the second project, choose **Fetch snapshot · Sample B · r1** and review its r2 update. The same external `TASK-101` belongs to a different local card and evidence set. The first project remains unchanged.

If a task changes between preview and confirmation, read again for a fresh comparison. Use **Select packet** for your own files. The built-in observations are fictional.

### Review a package

Obtain the expected SHA-256 separately through a trusted channel. Enter it when loading the file. Changes to encoding, whitespace or line endings affect the digest. A checksum verifies bytes and cannot authenticate the sender. Check the project, source, scope, observation time and each row.

- Accepting even one field permanently binds that project to its `source` and `scope`. Make a [backup](BACKUP-RESTORE.md) before the first import. Rejecting everything records a decision without claiming a scope or changing the summary. Closing preview writes nothing.
- Select `health` and `build` independently. Their values stay blank until first accepted. Each new task is a single choice. It enters the local queue with the first allowed profile, the `Review` role and `manual` model.
- For existing tasks choose `title`, `status` and `evidence` separately. The working summary merges selected values with the previous ones. Updates preserve the local title, status, notes and assignment. External `done` never confirms local completion. A missing ID raises a conflict and preserves the card. Deletion is unavailable.
- Accepting changes to an item or to the build for items present advances their card revision and invalidates outstanding handoff replies. Each card records the last revision that changed its technical details. The project summary shows the revision and digest of the latest fully or partly accepted **input file**. This digest does not describe the merged summary.

Use approved anonymous aliases. Never encode names, addresses, case numbers or secrets in IDs. History, backups and project exports contain the original file, including declined data. Manual ZIP handoffs omit Office metadata unless you opt in. Atlas does not add technical IDs and hashes to provider prompts. Evidence consists of an ID and claimed digest. Verify the actual material independently.

## Настройки канала / Channel settings · `atlas-office-read/1`

```json
{
  "schema": "atlas-office-read/1",
  "project": "P-STUDIO",
  "mode": "read-only",
  "source": "office-a",
  "scope": "demo-scope-a"
}
```

- RU · Только эти пять полей, до 2 КиБ UTF-8 без BOM. `project` должен совпадать с текущим ID. Варианты — `office-a` и `demo-scope-a` (r1–r3), либо `office-b` и `demo-scope-b` (r1–r2). Нельзя включать адреса, пути, ключи, команды, дополнительные или повторяющиеся поля.
- EN · Exactly these five fields in up to 2 KiB UTF-8 without BOM. Use the actual selected project ID. The allowed pairs are `office-a` with `demo-scope-a` (r1–r3) and `office-b` with `demo-scope-b` (r1–r2). Addresses, paths, credentials, code, extra fields and duplicate keys are rejected.

| Операция / Operation | Поля / Fields |
| --- | --- |
| `officeConfigPreview` | `p`, `raw` |
| `officeConfigApply` | `p`, `raw`, `preview`, `confirmed: true` |
| `officeRead` | `p`, `revision` |
| `officeDecide` | `p`, `revision`, `preview`, `confirmed: true`, `accepted`, `rejected`, `deferred` |

Каждый ключ из предпросмотра укажите ровно в одном массиве. Для отсутствующих записей разрешены только отказ или отсрочка. В журнале проекта `officeConfig` хранит утверждённые настройки, а `officeQueue` — решения по строкам. После перезапуска для незавершённых строк нужен свежий просмотр.

Put each preview key in exactly one array. An absent item can only be declined or deferred. Project events store confirmed settings in `officeConfig` and row decisions in `officeQueue`. Reopen pending rows for a fresh preview after restart.

## Формат / Format · `atlas-office-meta/2`

```json
{
  "schema": "atlas-office-meta/2",
  "source": "office-a",
  "scope": "demo-scope-a",
  "revision": 1,
  "build": "1.1.0",
  "health": "ready",
  "checkedAt": "2026-01-01T12:00:00Z",
  "items": [
    {
      "id": "TASK-101",
      "title": "Verify backup",
      "status": "queued",
      "evidence": "TEST-101@58eaf554c1457bbded3be003769960e680d105923bbcdc634476c01fb17cbedc"
    }
  ]
}
```

| Поле / Field | Ограничение / Constraint |
| --- | --- |
| Файл / File | UTF-8 без BOM / no BOM, ≤ 32 KiB. Все поля обязательны / all fields required. No extra or duplicate keys. |
| `source` | `office-[a-z][a-z0-9]{0,16}` |
| `scope` | `[a-z][a-z0-9-]{7,47}`, уникален во всей базе / unique across the database |
| `revision` | 0…2147483647, целое / integer |
| `build` | Три группы по 1–6 цифр / three groups of 1–6 ASCII digits separated by dots |
| `health` | `ready`, `degraded`, `unavailable` |
| `checkedAt` | UTC, `YYYY-MM-DDTHH:MM:SSZ`, без возврата назад / non-decreasing |
| `items` | 1…64, пропущенные ID сохраняются / omitted IDs are retained |
| `id` | `TASK-[1-9][0-9]{0,8}`, уникален в области / unique in scope |
| `title` | Только словарь ниже / exact vocabulary below |
| `status` | `queued`, `active`, `blocked`, `review`, `done` |
| `evidence` | `TEST`, `LOG`, `BUILD` or `CHECK` + `-[1-9][0-9]{0,8}@[0-9a-f]{64}`. Один ID на пакет / unique evidence ID per package. |

- RU · `Проверить` + пробел + один вариант из списка «резервную копию», «восстановление», «развёртывание», «экспорт», «импорт», «миграцию», «состояние», «изоляцию», «сборку», «права», «откат», «хранилище», «запуск», «остановку», «выпуск».
- EN · `Check`, `Verify`, `Review` or `Test` + space + one of backup, restore, deployment, export, import, migration, health, isolation, build, permissions, rollback, storage, startup, shutdown, release.

## Контроль / Verification

```powershell
Get-FileHash -LiteralPath .\office.json -Algorithm SHA256
python -B tests\check_office.py
python -B tests\check_office_read.py
```

```sh
sha256sum office.json
python3 -B tests/check_office.py
python3 -B tests/check_office_read.py
```

### API · совместимость / compatibility

`officeSample` · 1 = A r1, 2 = B r1, 3 = A r2, 4 = B r2, 5 = A r3. Значения 1–3 сохраняют исходные байты / IDs 1–3 retain their original bytes.

`officePreview` принимает `p`, `raw` и `sha256`. В ответе `changes` каждая строка содержит `key, id, field, before, after, local, conflict, selectable`. Для `officeApply` добавьте `confirmed: true`, точное значение `preview` и массив уникальных ключей `accepted`. Разрешены только строки с `selectable: true`. Пустой массив означает явный отказ. Клиент 0.4 может опустить массив только при первом импорте, когда подтверждает всё.

`officePreview` takes `p`, `raw` and `sha256`. Each entry in `changes` contains `key, id, field, before, after, local, conflict, selectable`. For `officeApply` add `confirmed: true`, the exact `preview` fingerprint and unique `accepted` keys from selectable rows. An empty array explicitly rejects all. A 0.4 client may omit this array only to confirm the entire first import.

```json
{"accepted": ["health", "TASK-101.title", "TASK-102.status"], "confirmed": true}
```

Сервер повторно проверяет состояние проекта и задач. Отсчёт ревизий и времени `checkedAt` идёт от последнего рассмотренного пакета той же пары в проекте, включая отказ. Календарного срока годности нет. Точный повтор возвращает `duplicate` без записи. Старая ревизия, смена решения для уже рассмотренной ревизии, конфликт привязки, устаревший просмотр и повтор ID доказательства после объединения дают HTTP 409.

The server rechecks project and task state. Revision and `checkedAt` are compared against the last review of that source and scope in the project, including rejections. There is no wall-clock expiry. Exact replay returns `duplicate` without writing. Stale revisions, changing a recorded decision, binding conflicts, stale previews and duplicate evidence IDs after merging return HTTP 409.

Журнал хранит `officeBinding`, `officeImport`, `officeRejected` и `officeStatus`. Версия 1.4.0 использует схему БД 3. Формат JSON версии 2 сохранён. Отчёт считает выбранные и отклонённые строки. Конфликты учитываются отдельно и могут входить в любую из двух групп. Для событий 0.4 число принятых строк восстанавливается сравнением сводок. Отказы и конфликты в старых записях не фиксировались.

The log records `officeBinding`, `officeImport`, `officeRejected` and `officeStatus`. Atlas 1.4.0 uses database schema 3. The version 2 JSON format is unchanged. Reports count accepted and rejected rows. Conflicts can overlap either group. For 0.4 events the accepted count is reconstructed from consecutive summaries. Earlier events had no rejection or conflict counters.
