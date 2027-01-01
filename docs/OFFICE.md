# Office · выборочный импорт / selective offline import

## По-русски

Atlas сравнивает технический JSON с последней принятой сводкой одного проекта. Владелец решает, какие сведения сохранить. Atlas не опрашивает Office, не скачивает доказательства и не пишет в исходную систему. Предметные записи остаются у источника. Будущая [сетевая интеграция](ADAPTERS.md) потребует отдельного согласования.

### Попробовать на примерах

1. Возьмите два **отдельных тестовых проекта**. Предпросмотр ничего не записывает. Примите первый пример целиком в одном проекте, второй — в другом. У них совпадает `TASK-101`, но карточки и доказательства независимы.
2. В первом проекте переименуйте локальную карточку `TASK-101`. Откройте третий пример, обновление первого источника до второй ревизии. Сравните пять строк. Изменение названия конфликтует с вашей правкой.
3. Выберите состояние источника, название `TASK-101` и статус `TASK-102`. Подтвердите выбор. В принятой сводке появятся `ready`, `Verify restore` и `review`. Сборка и доказательство останутся прежними. Ваш заголовок сохранится в карточке.
4. Повторите тот же импорт. Новых задач и записей журнала не появится. Для пересмотра отклонённых значений нужен пакет с большей ревизией.

### Свой пакет

Получите ожидаемый SHA-256 отдельно по доверенному каналу. Укажите его при загрузке. Любой пробел, смена кодировки или перевода строки меняет хеш. Сверка подтверждает совпадение байтов, но не личность отправителя. Проверьте проект, источник, область, время наблюдения и каждую строку.

- Первый принятый выбор, даже одно поле, закрепляет `source` и `scope` за проектом. Другим пакетом их не сменить. До первого импорта сделайте [резервную копию](BACKUP-RESTORE.md). Полный отказ записывается в журнал без привязки и без изменения рабочей сводки. Закрытие предпросмотра ничего не сохраняет.
- Выбирайте `health` и `build` отдельно. До первого принятия их значения пусты. Новая задача выбирается целиком и попадает в очередь с первым разрешённым профилем, ролью `Review` и моделью `manual`.
- Для существующей задачи отдельно выбираются `title`, `status` и `evidence`. Рабочая сводка объединяет выбранные значения с прежними. Локальный заголовок, статус, заметки и исполнитель сохраняются. Значение `done` у источника не закрывает задачу Atlas. Пропавший ID отмечается как конфликт без возможности удаления.
- Изменение принятых сведений карточки или сборки у присутствующей в пакете задачи повышает её ревизию. Старый ответ на передачу потребует сверки. У карточки отображается ревизия последнего изменения её технических сведений. В сводке указаны ревизия и SHA-256 последнего частично или полностью принятого **входного файла**. Его хеш не описывает объединённую сводку.

Принимайте только разрешённые обезличенные данные. Не кодируйте в псевдонимах имена, адреса, секреты и номера дел. В журнале, экспорте проекта и резервных копиях сохраняется исходный файл, включая отклонённые сведения. В ручной ZIP данные Office входят только при явном выборе. Atlas не добавляет служебные ID и хеши в запрос модели. Доказательство содержит ID и заявленный хеш. Сам материал и его достоверность проверяют отдельно.

## English

Atlas compares a technical JSON snapshot with the selected project's last accepted summary. The owner chooses what to keep. Office retains its business records. Atlas never polls the source, downloads proof files or writes back. A future [live adapter](ADAPTERS.md) would require separate approval.

### Try the samples

1. Use **two disposable projects**. Preview writes nothing. Accept all of sample one in one project and sample two in the other. Their `TASK-101` IDs refer to independent cards and evidence.
2. Rename the local `TASK-101` card in the first project. Preview sample three, an update of the first source to revision two. Compare the five changes. The external title conflicts with your edit.
3. Select source health, the title of `TASK-101` and the status of `TASK-102`. Confirm. The summary should show `ready`, `Verify restore` and `review`. The previous build and evidence remain. The local card keeps your title.
4. Repeat the same import. Atlas creates no additional tasks or events. To reconsider declined values, request a higher revision from the source.

### Review a package

Obtain the expected SHA-256 separately through a trusted channel. Enter it when loading the file. Changes to encoding, whitespace or line endings affect the digest. A checksum verifies bytes and cannot authenticate the sender. Check the project, source, scope, observation time and each row.

- Accepting even one field permanently binds that project to its `source` and `scope`. Make a [backup](BACKUP-RESTORE.md) before the first import. Rejecting everything records a decision without claiming a scope or changing the summary. Closing preview writes nothing.
- Select `health` and `build` independently. Their values stay blank until first accepted. Each new task is a single choice. It enters the local queue with the first allowed profile, the `Review` role and `manual` model.
- For existing tasks choose `title`, `status` and `evidence` separately. The working summary merges selected values with the previous ones. Updates preserve the local title, status, notes and assignment. External `done` never confirms local completion. A missing ID raises a conflict and preserves the card. Deletion is unavailable.
- Accepting changes to an item or to the build for items present advances their card revision and invalidates outstanding handoff replies. Each card records the last revision that changed its technical details. The project summary shows the revision and digest of the latest fully or partly accepted **input file**. This digest does not describe the merged summary.

Use approved anonymous aliases. Never encode names, addresses, case numbers or secrets in IDs. History, backups and project exports contain the original file, including declined data. Manual ZIP handoffs omit Office metadata unless you opt in. Atlas does not add technical IDs and hashes to provider prompts. Evidence consists of an ID and claimed digest. Verify the actual material independently.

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
```

```sh
sha256sum office.json
python3 -B tests/check_office.py
```

### API · совместимость / compatibility

`officePreview` принимает `p`, `raw` и `sha256`. В ответе `changes` каждая строка содержит `key, id, field, before, after, local, conflict, selectable`. Для `officeApply` добавьте `confirmed: true`, точное значение `preview` и массив уникальных ключей `accepted`. Разрешены только строки с `selectable: true`. Пустой массив означает явный отказ. Клиент 0.4 может опустить массив только при первом импорте, когда подтверждает всё.

`officePreview` takes `p`, `raw` and `sha256`. Each entry in `changes` contains `key, id, field, before, after, local, conflict, selectable`. For `officeApply` add `confirmed: true`, the exact `preview` fingerprint and unique `accepted` keys from selectable rows. An empty array explicitly rejects all. A 0.4 client may omit this array only to confirm the entire first import.

```json
{"accepted": ["health", "TASK-101.title", "TASK-102.status"], "confirmed": true}
```

Сервер повторно проверяет состояние проекта и задач. Отсчёт ревизий и времени `checkedAt` идёт от последнего рассмотренного пакета той же пары в проекте, включая отказ. Календарного срока годности нет. Точный повтор возвращает `duplicate` без записи. Старая ревизия, смена решения для уже рассмотренной ревизии, конфликт привязки, устаревший просмотр и повтор ID доказательства после объединения дают HTTP 409.

The server rechecks project and task state. Revision and `checkedAt` are compared against the last review of that source and scope in the project, including rejections. There is no wall-clock expiry. Exact replay returns `duplicate` without writing. Stale revisions, changing a recorded decision, binding conflicts, stale previews and duplicate evidence IDs after merging return HTTP 409.

Журнал хранит `officeBinding`, `officeImport`, `officeRejected` и `officeStatus`. Версия 1.0.0-rc.1 использует схему БД 3. Формат JSON версии 2 сохранён. Отчёт считает выбранные и отклонённые строки. Конфликты учитываются отдельно и могут входить в любую из двух групп. Для событий 0.4 число принятых строк восстанавливается сравнением сводок. Отказы и конфликты в старых записях не фиксировались.

The log records `officeBinding`, `officeImport`, `officeRejected` and `officeStatus`. Atlas 1.0.0-rc.1 uses database schema 3. The version 2 JSON format is unchanged. Reports count accepted and rejected rows. Conflicts can overlap either group. For 0.4 events the accepted count is reconstructed from consecutive summaries. Earlier events had no rejection or conflict counters.
