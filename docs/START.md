# Qury Atlas 1.1.0 · Первый обмен заданием / Your first assignment

[RU](#ru) · [EN](#en) · [Без графической среды / Headless](#headless) · [Восстановление / Restore](#restore)

## RU

1. **Откройте Atlas.** Распакуйте ZIP выпуска целиком в отдельную папку. Нужен Python 3.11+ с SQLite. В Windows запустите `Start-Atlas.cmd`, в Linux с рабочим столом из папки приложения выполните `python3 -B atlas.py --open`. Откроется одноразовая ссылка владельца. Для повторного входа используйте ту же команду. Не пересылайте ссылку. Для Linux без рабочего стола используйте [два терминала](#headless).
2. **Выберите основной экземпляр A.** Нажмите **Создать проект и задачу**. Пример — проект «Мастерская», задача «Выбрать светильники». Прикрепите учебную спецификацию. Запишите решение «Четыре лампы», затем «Шесть ламп» с явной отменой первого. Укажите основание. Текст сам по себе решение не отменяет.
3. **Передайте одно задание.** В карточке откройте **Пакет передачи**, проверьте текст и отметьте нужные файлы. Отправьте ZIP по закрытому каналу, SHA-256 сообщите независимо. Архив содержит историю решений, в том числе отменённых. Внешние ссылки остаются текстом. Файлы, ответы JSON и резервные копии приватны и не зашифрованы Atlas.
4. **Ответьте в Atlas B.** На другом устройстве запустите чистый Atlas. На главной нажмите **Открыть задание** и выберите ZIP до 10 МиБ. Введите полученную контрольную сумму SHA-256. Atlas B проверит пакет в памяти. Выбирайте только доверенный экземпляр. Проверьте действующие решения и доказательства. Укажите источник и результат, предложите следующий шаг. Нажмите **Скачать ответ** до закрытия окна. Черновик не сохраняется. Верните JSON лично отправителю.
5. **Примите ответ в A.** В той же карточке нажмите **Ответ по пакету**. Выберите JSON. Сравните каждое предложение со снимком и текущей карточкой. Сохраните свои правки при конфликте. Решения владельца оформляйте отдельно. Для продолжения работ используйте A.
6. **Проверьте резерв.** Откройте **Состояние Atlas → Создать копию**, затем **Пробное восстановление → Проверить**. Сверьте дату и числа. Сохраните файл SQLite с SHA-256 отдельно от компьютера. Для проверки после потери тестовой установки выполните [восстановление](#restore).

**Учебный запуск.** В карточке с ручным назначением откройте [Тестовые исполнители](RUNS.md). Владелец выбирает проверки и лимит проекта, просматривает точное содержимое и разрешает один запуск. Вызовов моделей нет.

**Целый проект** переносите через [Импорт проекта](TRANSFER.md) один раз. Изменённый пакет с тем же ID вызывает конфликт. Синхронизации нет. Перенос и автоматическая проверка восстановления рассчитаны на 500 задач на проект, включая архив. Архивирование не уменьшает счётчик. Atlas не удаляет задачи сверх предела. Храните полную копию базы.

## EN

1. **Open Atlas.** Extract the entire release ZIP into a new folder. Use Python 3.11+ with SQLite. Run `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` from this folder on a Linux desktop. The command opens a one-use owner link. Run it again to sign in. Keep that link private. Without a desktop, follow the [two-terminal instructions](#headless).
2. **Choose primary instance A.** Select **Create project and task**. Try “Workshop” and “Select lighting”. Attach a sample specification. Record “Four lamps”, then “Six lamps”, explicitly cancelling the first decision. Reference the document. Prose alone cannot cancel a decision.
3. **Send one assignment.** Choose **Handoff packet**, check the text and select the files. Send the ZIP privately. Share its SHA-256 independently. The packet includes decision history, including cancellations. External links remain text. Atlas does not encrypt the ZIP, JSON replies or database backups.
4. **Reply in Atlas B.** Start a clean Atlas on another computer. Choose **Open assignment** on the home page. Supply the ZIP (up to 10 MiB) and the expected SHA-256. Atlas B checks the packet in memory. Choose a trusted instance. Inspect current decisions and evidence. Enter a source, result and proposed next step. Choose **Download reply** before closing. Drafts are discarded. Return the JSON privately.
5. **Review in A.** Open **Packet reply** in the original card. Load the JSON. Compare each proposal with the snapshot and current card. Keep your local edits in a conflict. Record owner decisions separately. Continue work in A.
6. **Test recovery.** In the status panel, create a backup. Open **Test restore** and run the check. Compare the date and counts. Keep the SQLite file and its SHA-256 on separate protected storage. Follow [restore](#restore) to simulate a lost test installation.

**Practice run.** Open [Test runners](RUNS.md) on a manually assigned task. The owner selects checks, sets a project limit, previews the exact input and allows one run. No model calls occur.

**Moving a project** is a one-time [import](TRANSFER.md). A changed package with the same ID conflicts. There is no sync. Transfer and automated test restore support 500 tasks per project, including archived tasks. Archiving does not reduce the count. Atlas does not delete tasks above the limit. Keep full database backups.

## Headless

**RU** · В Linux без графической среды откройте два терминала на одном компьютере. В обоих перейдите в папку одной и той же версии Atlas. Используйте одного пользователя, один Python и одинаковые переменные окружения, особенно `ATLAS_DATA` и `ATLAS_PORT`. Переменные из первого терминала не переходят во второй автоматически.

**EN** · On Linux without a graphical desktop, open two terminals on the same computer. Run both commands from the same Atlas folder as the same user, with the same Python and environment. Set `ATLAS_DATA` and `ATLAS_PORT` identically if you override them. A second terminal does not inherit the first terminal's changes automatically.

**1 · Запустите и оставьте работать / Start and keep running**

```sh
python3 -B atlas.py --serve
```

**2 · После запуска получите ссылку / Once running, issue the link**

```sh
python3 -B atlas.py --issue
```

**RU** · Ссылка даёт одноразовый вход владельца. Открывайте её в браузере на той же машине. Не пересылайте ссылку, не помещайте её в журналы. Команда не открывает браузер и не меняет привязку к loopback. Для доступа с другого устройства требуется отдельное [закрытое развёртывание](DEPLOYMENT.md). Для остановки нажмите Ctrl+C в первом терминале.

**EN** · Use the single-use owner link in a browser on that machine. Do not forward or log it. This command opens no browser and keeps the listener on loopback. Access from another device requires a separate [private deployment](DEPLOYMENT.md). Stop Atlas with Ctrl+C in the first terminal.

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
  python3 -B storage.py restore copy.sqlite3
```

**RU** · После успешного восстановления в Linux с рабочим столом выполните `python3 -B atlas.py --open`. Без него используйте [два терминала](#headless) и в обоих укажите новый `ATLAS_DATA`. Для отката версии используйте архив 1.0.0 с совместимым резервом, созданным до обновления. Не заменяйте рабочую базу.

**EN** · After a successful Linux restore, run `python3 -B atlas.py --open` on a desktop or use [two terminals](#headless) with the restored `ATLAS_DATA` in both. For version rollback use 1.0.0 with its compatible pre-upgrade backup. Preserve the working database.

[Резерв / Recovery](RECOVERY.md) · [Откат / Rollback](BACKUP-RESTORE.md) · [Безопасность / Security](../SECURITY.md)
