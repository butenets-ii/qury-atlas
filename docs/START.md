# Первый обмен заданием / Your first assignment

[RU](#ru) · [EN](#en) · [Windows / Linux](#restore)

## RU

1. **Откройте Atlas.** Распакуйте ZIP выпуска целиком в отдельную папку. Нужен Python 3.11+ с SQLite. В Windows запустите `Start-Atlas.cmd`, в Linux из папки приложения выполните `python3 -B atlas.py --open`. Браузер получит одноразовую ссылку владельца. Для повторного входа используйте ту же команду. Не пересылайте ссылку.
2. **Выберите основной экземпляр A.** Нажмите **Создать проект и задачу**. Пример — проект «Мастерская», задача «Выбрать светильники». Прикрепите учебную спецификацию. Запишите решение «Четыре лампы», затем «Шесть ламп» с явной отменой первого. Укажите основание. Текст сам по себе решение не отменяет.
3. **Передайте одно задание.** В карточке откройте **Пакет передачи**, проверьте текст и отметьте нужные файлы. Отправьте ZIP по закрытому каналу, SHA-256 сообщите независимо. Архив содержит историю решений, в том числе отменённых. Внешние ссылки остаются текстом. Файлы, ответы JSON и резервные копии приватны и не зашифрованы Atlas.
4. **Ответьте в Atlas B.** На другом устройстве запустите чистый Atlas. На главной нажмите **Открыть задание** и выберите ZIP до 10 МиБ. Введите полученную сумму. Проверьте действующие решения и доказательства. Укажите источник и результат, предложите следующий шаг. Нажмите **Скачать ответ** до закрытия окна. Черновик не сохраняется. Верните JSON лично отправителю.
5. **Примите ответ в A.** В той же карточке нажмите **Ответ по пакету**. Выберите JSON. Сравните каждое предложение со снимком и текущей карточкой. Сохраните свои правки при конфликте. Решения владельца оформляйте отдельно. Для продолжения работ используйте A.
6. **Проверьте резерв.** Откройте **Состояние Atlas → Создать копию**, затем **Пробное восстановление → Проверить**. Сверьте дату и числа. Сохраните файл SQLite с SHA-256 отдельно от компьютера. Для проверки после потери тестовой установки выполните [восстановление](#restore).

**Целый проект** переносите через [Импорт проекта](TRANSFER.md) один раз. Изменённый пакет с тем же ID вызывает конфликт. Синхронизации нет. Перенос и автоматическая проверка восстановления рассчитаны на 500 задач на проект, включая архив. При приближении к пределу начните новый проект. Храните полную копию базы.

## EN

1. **Open Atlas.** Extract the entire release ZIP into a new folder. Install Python 3.11+ with SQLite. Run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` from this folder on Linux. The command opens a one-use owner link. Run it again to sign in. Keep that link private.
2. **Choose primary instance A.** Select **Create project and task**. Try “Workshop” and “Select lighting”. Attach a sample specification. Record “Four lamps”, then “Six lamps”, explicitly cancelling the first decision. Reference the document. Prose alone cannot cancel a decision.
3. **Send one assignment.** Choose **Handoff packet**, check the text and select the files. Send the ZIP privately. Share its SHA-256 independently. The packet includes decision history, including cancellations. External links remain text. Atlas does not encrypt the ZIP, JSON replies or database backups.
4. **Reply in Atlas B.** Start a clean Atlas on another computer. Choose **Open assignment** on the home page. Provide the ZIP (up to 10 MiB) and the digest. Inspect current decisions and evidence. Enter a source, result and proposed next step. Choose **Download reply** before closing. Drafts are discarded. Return the JSON privately.
5. **Review in A.** Open **Packet reply** in the original card. Load the JSON. Compare each proposal with the snapshot and current card. Keep your local edits in a conflict. Record owner decisions separately. Continue work in A.
6. **Test recovery.** In the status panel, create a backup. Open **Test restore** and run the check. Compare the date and counts. Keep the SQLite file and its SHA-256 on separate protected storage. Follow [restore](#restore) to simulate a lost test installation.

**Moving a project** is a one-time [import](TRANSFER.md). A changed package with the same ID conflicts. There is no sync. Transfer and automated test restore support 500 tasks per project, including archived tasks. Start another project before reaching the limit. Keep full database backups.

## Restore

**RU** Распакуйте ту же версию заново. В закрытой папке положите проверенную независимую копию под именем `copy.sqlite3` рядом с `atlas.py`. Сравните хеш с отдельно сохранённой суммой до восстановления. Остановите тестовый экземпляр. Выберите новый пустой каталог. Не подключайте модели. После запуска сверьте ID, журнал и скачанное вложение. Сохраните путь `ATLAS_DATA` для следующих запусков.

**EN** Extract the matching release again. In a private folder put the detached backup next to `atlas.py` as `copy.sqlite3`. Compare its digest with the separately saved SHA-256 before restoring. Stop the test instance. Choose a new empty directory. Leave providers disconnected. Verify the card ID, history and downloaded attachment. Keep the same `ATLAS_DATA` for later launches.

**Windows · PowerShell** — `Get-FileHash .\copy.sqlite3 -Algorithm SHA256`

```powershell
$env:ATLAS_DATA = Join-Path $HOME 'atlas-restored-01'
New-Item -ItemType Directory -Path $env:ATLAS_DATA -ErrorAction Stop | Out-Null
python -B storage.py restore copy.sqlite3
if ($LASTEXITCODE -eq 0) { python -B atlas.py --open }
```

**Linux** — `sha256sum copy.sqlite3`

```sh
export ATLAS_DATA="$HOME/atlas-restored-01"
mkdir -m 700 "$ATLAS_DATA" &&
  python3 -B storage.py restore copy.sqlite3 &&
  python3 -B atlas.py --open
```

[Резерв / Recovery](RECOVERY.md) · [Откат / Rollback](BACKUP-RESTORE.md) · [Безопасность / Security](../SECURITY.md)
