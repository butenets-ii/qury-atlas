# Календарь / Calendar · 1.0.0-rc.1

## Выгрузка на устройство

1. На карте задач выберите выгрузку ICS и один доступный проект. Отметьте от 1 до 100 открытых задач с указанным сроком. Для второго проекта создайте отдельный файл. Архивные и завершённые карточки недоступны для выгрузки. Если срока нет, оставьте его пустым до решения владельца.
2. Для нейтрального файла оставьте дополнительные поля выключенными. Каждое событие получит название «Срок задачи». По желанию включите название задачи, проект, профиль или приоритет. Эти значения войдут в заголовок события. Проверьте текст на наличие имён и ссылок.
3. Сверьте даты, заголовки и версии событий в предпросмотре. Подтвердите создание файла. Если за время проверки данные изменились, снова откройте просмотр. Окно просмотра ничего не записывает.
4. Храните файл в доверенном месте. Открытие в календаре с облачной синхронизацией может передать сведения поставщику календаря. Atlas сам не подключается к календарю и не отправляет приглашений.

**Перенос срока.** Отредактируйте дату той же задачи и снова выгрузите её из той же базы. Событие сохранит UID и получит следующий номер SEQUENCE. Повтор без изменений сохраняет и номер, и метку времени. Изменение выгружаемого заголовка также создаёт новую версию события.

Поведение импорта зависит от календаря. Если приложение сопоставляет события по UID и учитывает версии, оно может обновить существующую запись. Другие клиенты могут добавить дубль или пропустить изменение. Для проверки используйте учебный календарь. Снятие срока, закрытие задачи или исключение из выбора не удалит ранее импортированное событие. Очистите его в календаре вручную.

**Приватность.** Файл содержит даты, непривязанные к именам идентификаторы, метки времени и заголовки. Даже без названий повторные выгрузки можно сопоставить по UID. Вложений, решений, переписки, ссылок из поля материалов, адресов участников и внутренних ID задач нет. Метка PRIVATE не шифрует файл. Журнал фиксирует формирование версии на сервере. Сохранение файла браузером и импорт в календарь проверяет владелец.

## Save a local calendar file

1. From the task map, open the ICS export and choose one accessible project. Select 1–100 open tasks with actual due dates. Use separate files for separate projects. Archived and completed tasks are ineligible. Leave an undecided deadline blank.
2. Leave optional fields unchecked for the neutral summary “Task due”. You can include the task title, project name, profile or priority in the summary. Check the resulting text for names and embedded links.
3. Inspect dates, summaries and event versions before confirming the download. Preview is read-only. Preview again if the selection or its data changed.
4. Keep the file private. Opening it in a calendar that syncs to the cloud may disclose information to that provider. Atlas contacts no calendar service and sends no invitations.

**Moving a deadline.** Edit the date on the same card and export it again from the same database. The event keeps its UID and advances SEQUENCE. An unchanged repeat preserves both the sequence and the timestamp. Changing the exported summary also advances the event version.

Some calendar clients update matching UIDs when they recognize newer revisions. Others may add duplicates or ignore changes. Test the workflow in a disposable calendar. Removing a due date, closing a task or omitting it from a later file sends no cancellation. Remove the old event in your calendar if necessary.

**Privacy.** Each event contains a date, an opaque identifier, a timestamp and a summary. The UID links repeated exports even when names are omitted. Attachments, decisions, chat, reference links, attendees and internal task IDs are excluded. PRIVATE is a classification flag. It provides no encryption. The Atlas journal records event generation. It cannot verify the browser download or calendar import.

## Формат и проверка / Format and verification

| Поле / Field | Значение / Meaning |
| --- | --- |
| DTSTART | VALUE=DATE · целый день по календарю без сдвига часового пояса / one all-day date without a timezone conversion |
| DTSTAMP | UTC с суффиксом Z / UTC ending in Z |
| UID | UUIDv4 при первой подтверждённой выгрузке / random UUIDv4 on first confirmed export |
| SEQUENCE | С нуля, растёт при изменении даты или итогового заголовка / starts at zero, increments on changes to the date or resulting summary |
| CLASS, TRANSP | PRIVATE, TRANSPARENT · не занимает время / does not block availability |

[Local calendar format, RFC 5545](https://www.rfc-editor.org/rfc/rfc5545) · UTF-8, CRLF, folded lines up to 75 octets. Each VEVENT spans one calendar day by the default for DATE without DTEND or DURATION (§3.6.1). A date has no TZID. The timestamp describes the export revision and is independent of the due date.

UID и номер версии хранятся в журнале SQLite. После отката к копии, сделанной до первой выгрузки, UID будет создан заново. Более ранняя копия может также вернуть прежний номер версии. После восстановления сверьтесь с календарём перед новой выгрузкой.

The SQLite event history preserves identifier and version state. Restoring a backup from before the first export generates a new UID on the next export. An older backup may also restore an earlier sequence. Reconcile the destination calendar after a rollback.

Проверка на двух вымышленных проектах без запуска календаря / Offline check using two synthetic projects and no calendar client

```sh
python -B tests/check_calendar.py
```
