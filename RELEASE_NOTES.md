# Qury Atlas 1.4.0

## RU · Короткий ответ Qwen в карточке

В Windows владелец может отдельно включить локальную генерацию. Нужны Docker Desktop с локальным Linux-движком, указанный образ и три подготовленных файла. В ZIP нет весов, загрузчика или сторонних программ. Сверьте [требования и хеши](docs/GENERATION.md#assets), остановите предыдущий Atlas и запустите новый из каталога выпуска.

```powershell
python -I -B qwen_atlas.py --assets "PATH_TO_ASSETS" --open
```

Подставьте абсолютный путь к папке с файлами. Не открывайте экземпляр в сеть. В карточке с ручным назначением выберите **Генерация → Qwen**, сверьте предпросмотр и разрешите один запуск. Без выбора полей используется учебная фраза. Ответ и источник останутся в истории, рабочий результат сохранится. Даже после отмены повтор требует нового назначения.

Обычный запуск оставляет Qwen отключённой. **Проверить контракт** работает без модели. Проверки 1.4.0 ограничены синтетическими сценариями. Запуск реальной модели через кнопку на вашем компьютере не подтверждён. Расход API — $0. Схема SQLite 3 сохранена. Перед обновлением сохраните 1.3.0 и полный проверенный резерв.

[Начало работы](README.ru.md) · [Инструкция и ограничения](docs/GENERATION.md) · [Откат](docs/BACKUP-RESTORE.md)

## EN · A short Qwen reply on the task

The owner can enable local generation on Windows. Prepare Docker Desktop with a local Linux engine, the specified image and three [verified files](docs/GENERATION.md#assets) separately. No weights, downloader or third-party binaries ship in the ZIP. Stop the previous Atlas instance. In the release directory, run the command above with the absolute asset directory. Keep it on loopback.

On a manual assignment choose **Generation → Qwen**, review the preview and approve one request. Leave the fields unchecked for a fictional sample. The reply and source stay in history. The working result remains intact. Even after cancellation, retry only on a new assignment.

Standard startup leaves Qwen off. **Check contract** still works without a model. Release checks cover synthetic scenarios only. A live button run on your machine remains unverified. API cost is $0. SQLite schema 3 is unchanged. Keep 1.3.0 and a verified full backup before upgrading.

[Quick start](README.md) · [Setup and limits](docs/GENERATION.md#english) · [Rollback](docs/BACKUP-RESTORE.md) · [History](CHANGELOG.md)
