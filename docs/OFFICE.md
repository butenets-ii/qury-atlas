# Office · ручной импорт / offline import

## По-русски

Владелец может перенести техническую сводку в один выбранный проект. Источник готовит полный JSON по схеме ниже. Atlas не опрашивает Office, не скачивает доказательства и не пишет в исходную систему. Предметные записи остаются у источника. Протокол сетевого обмена в [ADAPTERS.md](ADAPTERS.md) потребует отдельного согласования.

1. Для знакомства откройте два **отдельных тестовых проекта**. Загрузите первый встроенный пример в один проект, второй в другой. В примерах совпадает `TASK-101`, но карточки и доказательства независимы. Первый подтверждённый импорт навсегда закрепляет в этой базе пару `source` и `scope` за проектом. Не проверяйте примеры на нужном рабочем проекте.
2. Для своего пакета получите ожидаемый SHA-256 отдельно по доверенному каналу. Сверьте исходный файл, укажите ожидаемый хеш и откройте предпросмотр. Смена кодировки, пробела или перевода строки меняет хеш. Если редактор изменил текст, вернитесь к исходному файлу. Хеш сверяет байты, личность отправителя он не подтверждает.
3. Проверьте **проект, источник, область, время наблюдения, версию и каждую строку**. Предпросмотр ничего не записывает. После подтверждения Atlas сохраняет весь пакет атомарно. При конфликте сравните последнюю сводку с источником и повторите предпросмотр. Если выбрали неверную привязку, её нельзя заменить другим пакетом. Для возврата к прежнему состоянию используйте [отдельное восстановление](BACKUP-RESTORE.md) из копии до импорта.

Новая задача попадает в очередь с первым разрешённым профилем, ролью `Review` и моделью `manual`. Состояние `done` у источника не закрывает задачу Atlas. При обновлении меняются только сведения Office в журнале. Заголовок карточки, локальный статус, заметки и исполнитель остаются у владельца. Изменение элемента или номера сборки повышает ревизию связанной задачи. Прежний ответ на пакет передачи требует сверки. Ревизия у карточки отражает последнее изменение этого элемента, в сводке проекта — последний принятый пакет.

Принимайте только разрешённые обезличенные метаданные. Не используйте в псевдонимах имена, адреса, секреты или номера дел. Проверка формата не определяет смысл идентификаторов. Журнал, резервные копии и экспорт проекта содержат эти сведения. Для ручной передачи ZIP отметьте включение сведений Office, если получателю разрешено их видеть. По умолчанию эти сведения в отчёт не входят. Atlas не добавляет идентификаторы Office и хеши в запрос к модели. Ссылка на доказательство содержит только ID и заявленный хеш. Сам материал и его достоверность проверяют отдельно.

## English

The owner imports one complete technical snapshot into the selected project. Office keeps its own records. Atlas never polls the source, downloads evidence or writes back. A live connection would require separate authorization under the proposed [adapter contract](ADAPTERS.md).

1. Try the two built-in samples in **two disposable projects**. Both use `TASK-101` with independent task identities and evidence. Confirming the first import permanently binds that project to a source and scope in this database. Use a fresh test project for each sample.
2. Obtain the expected SHA-256 separately through a trusted channel. Check the original file, enter the expected digest and preview. Changes to encoding, whitespace or line endings affect the digest. Return to the original file if an editor changed the text. A checksum verifies bytes and cannot authenticate the sender.
3. Check **project, source, scope, observation time, revision and each item** before confirming. Preview writes nothing. Apply commits the entire snapshot in one transaction. On conflict, reconcile the latest summary with the source and preview again. Imports cannot replace an existing binding. Recovery uses a [separate restore](BACKUP-RESTORE.md) from a pre-import backup.

New tasks enter the local queue with the first allowed profile, the `Review` role and `manual` model. External `done` never confirms local completion. Updates preserve the owner's title, notes, status and assignment. A changed item or build advances the linked card revision, invalidating outstanding handoff replies. Each card records the last revision that changed that item. The project summary reflects the latest accepted package.

Use approved, anonymous technical aliases only. Never encode names, addresses, case numbers or secrets in IDs. Validation cannot infer their meaning. History, backups and project exports contain the metadata. For manual ZIP handoff, opt in to include Office metadata only if the recipient is authorized. The default report omits it. Atlas does not add source IDs or proof digests to provider prompts. Evidence consists of an ID and claimed digest only. Verify the actual material independently.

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
| `items` | 0…64, полный список / all previously bound IDs required |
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

Операция `officePreview` принимает `p`, `raw` и `sha256`. Операции `officeApply` дополнительно нужны `confirmed: true` и точное значение `preview` из ответа сервера. Сервер повторно проверяет хеш, привязку, состояние проекта и ревизии задач. Точный повтор последнего пакета возвращает `duplicate` без записи. Старая ревизия, новые байты той же ревизии, потеря ID, смена привязки или устаревший просмотр дают HTTP 409. Журнал хранит неизменяемые события `officeBinding`, `officeImport` и `officeStatus`.

`officePreview` takes `p`, `raw` and `sha256`. `officeApply` also requires `confirmed: true` and the exact `preview` fingerprint returned by the server. The server rechecks the digest, binding, project state and linked card revisions. An exact replay of the latest package returns `duplicate` without writing. An older revision, changed bytes at the same revision, missing IDs, a binding mismatch or a stale preview returns HTTP 409. The append-only log records `officeBinding`, `officeImport` and `officeStatus`.
