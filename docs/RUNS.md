# Qury Atlas 1.3.0 · Тестовые исполнители / Test runners

[Карточка / Task](runners.png) · [Предпросмотр / Preview](runners-mobile.png)

## RU

Владелец может проверить на учебной задаче, какой контекст получит исполнитель и как сохранится результат при передаче. Обе проверки работают в памяти сервера Atlas без сетевых вызовов. Это фиксированные проверки без генерации моделью. Расход API — $0. По умолчанию они выключены. В режиме `--pilot` они недоступны.

**Поиск предстоящего действия** доступен в отдельном разделе [Локальная модель](LOCAL-MODEL.md). Для него действует свой лимит успешных запросов, а на отмену отводится 5 секунд. Учебные проверки ниже используют отдельный счётчик и дают 20 секунд на отмену.

| Исполнитель | ID | Учебные единицы за завершение |
| --- | --- | ---: |
| Проверка контекста | `fixture-a` | 1 |
| Проверка передачи | `fixture-b` | 2 |

1. Откройте карточку с ручным назначением. Убедитесь, что профиль задачи разрешён в проекте. Подготовьте вымышленный пример без секретов.
2. В разделе **Тестовые исполнители** нажмите **Настроить**. Разрешите нужные проверки и задайте общий для проекта лимит от 0 до 10 000 учебных единиц. Для двух проверок на новом проекте достаточно 3. При нулевом лимите запуск невозможен. Денежный бюджет учитывается отдельно.
3. Выберите **Проверка контекста** и нажмите **Предпросмотр**. Прочтите точное содержимое. В течение 90 секунд нажмите **Разрешить один раз** или откройте новый предпросмотр после истечения срока.
4. У вас есть 20 секунд, чтобы отменить запуск в очереди. Дождитесь результата в карточке. Завершённая **Проверка контекста** израсходует 1 единицу из общего лимита.
5. Нажмите **Передать** и оформите новое ручное назначение с разрешённым профилем. Выберите **Проверка передачи**, повторите предпросмотр и подтвердите отдельно. При завершении обеих проверок расход составит 3 единицы. История остаётся в той же карточке.

**Если передумали.** При отмене или остановке сервера до завершения проверки резерв учебных единиц освобождается. Номер запуска сохраняется. Обновление страницы, повторный вход и перезапуск не дают второго разрешения. Для новой попытки используйте **Передать**. Прерванная проверка остаётся отменённой. Назначение уже использовано.

**После переноса и восстановления.** При переносе проекта сохраняется журнал, разрешения сбрасываются. Потраченные единицы учитываются по истории запусков. После восстановления выполнение на паузе.

## EN

The owner can inspect the context for a manual assignment and follow the result across a handoff. Both built-in checks run in the Atlas server’s memory without network calls or model inference. API cost is $0. They are off by default and unavailable in `--pilot` mode.

Use the separate [Local model](LOCAL-MODEL.md) section to find a possible upcoming action. It has its own successful request limit and a five-second cancellation window. The practice checks below use a separate counter and allow 20 seconds to cancel.

| Runner | ID | Practice units per completed check |
| --- | --- | ---: |
| Context check | `fixture-a` | 1 |
| Handoff check | `fixture-b` | 2 |

1. Open a manually assigned task with a profile allowed for this project. Use fictional content without secrets.
2. In **Test runners**, choose **Configure**. Allow the checks you need and set the shared project limit from 0 to 10,000 practice units. On a fresh project, 3 covers both checks. Zero blocks runs. The monetary budget is separate.
3. Select **Context check** and choose **Preview**. Review the exact content. Choose **Allow once** within 90 seconds. If the preview expires, open a fresh one.
4. The run waits in the queue for 20 seconds so you can cancel. Look for the result on the task. A completed **Context check** uses 1 unit.
5. Use **Hand off** for a new manual assignment with a permitted profile. Select **Handoff check**, review and approve separately. Completing both checks uses 3 units in total. The original task keeps its history.

**If you cancel.** Cancelling or stopping the server before completion releases the reserved practice units. The run number remains recorded. Refreshing, signing in again or restarting cannot authorize a second run. An interrupted check remains cancelled and the assignment stays used. For another attempt, use **Hand off**.

**Transfer and recovery.** Project transfer preserves the journal and resets permissions. The job history still counts toward units spent. Execution remains paused after a restore.

[Первые шаги / First steps](START.md) · [Политика провайдеров / Provider policy](PROVIDERS.md) · [Безопасность / Security](../SECURITY.md)
