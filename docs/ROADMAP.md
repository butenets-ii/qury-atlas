# Qury Atlas · 1.0.0-rc.1 to 1.0

## One acceptance run for everyday use and recovery

The candidate covers local use. The decision on 1.0 depends on reproducible results and independent review. Live models and network deployment are outside this run. Office exchange remains manual.

1. Verify the candidate ZIP against the published SHA-256. Follow [First steps](START.md) on a clean installation without credentials. Confirm an empty workspace, then create a project and task in one form. Keep this instance as the primary copy.
2. In the primary Atlas, create a second test project to check isolation. In the first project record a dependency, decision and evidence file. Send a [handoff packet](HANDOFF.md) to a second clean Atlas. Return a JSON reply using **Open assignment** and **Download reply** without creating a second project. Check that the primary owner can review it, retain a local edit and avoid applying the same answer twice.
3. Verify the original ID, assignment, history and project separation after restart. Create a panel backup and record one later edit. Run [Test restore](RECOVERY.md) and prepare a paused rollback copy. Check the saved task, links and attachment bytes separately. The primary database must retain the later edit.
4. Have an independent reviewer check the release contents and acceptance evidence. Record the archive digest, expected and actual results, unresolved issues and limits without private records or credentials.

## Proposed follow-up work

- **Multiple models** · With separate authorization, validate two official adapters on one synthetic task. Check what each receives, confirm cost limits and cancellation, then return to the first profile without duplicating work.
- **Office** · Start with a separately authorized read-only source and a synthetic project. Check stable IDs, selective import, rejection of stale input, conflict review and a repeat with no duplicate. Keep the manual file path available.

## Путь к 1.0

Критерий выпуска — воспроизводимая локальная приёмка и независимая проверка. На чистой установке по [инструкции](START.md) создают проект и задачу одной формой. В основном Atlas добавляют второй учебный проект для проверки изоляции. Между двумя экземплярами Atlas передают одно задание из первого проекта и возвращают ответ без ручного редактирования JSON. В основной карточке нужно сохранить свои правки, исключить повторное применение ответа и проверить историю после перезапуска.

После создания резерва вносят ещё одну правку и выполняют [пробное восстановление](RECOVERY.md). В отдельной копии проверяют исходную задачу, связи и байты вложения. В рабочей базе должна остаться последняя правка. Независимый проверяющий сверяет состав выпуска, результаты и ограничения. Запуск моделей и сетевого сервера в приёмку не входит. Office пока работает через ручной обмен файлами.

### Возможные следующие шаги

- **Модели** · При отдельном разрешении проверить два официальных адаптера на одном учебном задании. Сверить переданный контекст, лимиты расходов и отмену. Вернуться к первому профилю без повторного выполнения.
- **Office** · При отдельном разрешении подключить один источник только для чтения к учебному проекту. Проверить постоянные ID, выбор полей, запоздалые данные, конфликты и повтор без дублей. Сохранить ручной обмен.
