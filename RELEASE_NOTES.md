# Qury Atlas 1.1.0

## RU

**Тестовые исполнители в карточке.** Проверьте одну задачу и передайте её другому профилю. Обе проверки работают без ИИ и внешних вызовов. API $0.

1. В ручной карточке откройте «Тестовые исполнители → Настроить». Включите обе проверки и задайте лимит 3 на новом учебном проекте.
2. Нажмите «Предпросмотр». Сверьте текст, назначение и резерв. «Разрешить один раз» ставит тест в очередь. Отменить его можно в течение 20 секунд.
3. После проверки контекста передайте задачу другому профилю. Подтвердите проверку передачи отдельно. Квитанция и решение останутся в исходной карточке.

Лимит учебных единиц отделён от денег. Разрешение действует для конкретной версии, сеанса и исполнителя. Изменение карточки требует нового просмотра. Открытый проект не включает ни приватную инфраструктуру, ни доступ к моделям. Основной и запасной локальные адаптеры описаны как будущий контракт. Подключения к рабочим Office нет.

Для запуска распакуйте ZIP. Нужен Python 3.11+ с SQLite. Windows — `Start-Atlas.cmd`. Linux — `python3 -B atlas.py --open`. Сохраните резерв 1.0.0 до перехода.

## EN

**Test runners on the original card.** Review one assignment and hand it off to another profile. Both deterministic checks run locally without AI inference or an external request.

1. Open a manual task and choose **Test runners → Configure**. Enable both checks and set a project limit of 3 on a new sample project.
2. Preview the exact brief, assignment and reserve. Choose **Allow once**. Cancel from the card or queue within 20 seconds.
3. Once the context check completes, hand off the task and approve the handoff check separately. The receipt and decision stay on the original card.

Test units are separate from money. Approval is bound to a revision, session and runner. Review the latest brief after edits. Primary and standby local adapters are a design contract. Live model access, private hosting and live Office connections require separate authorization and verification.

Extract the full ZIP. Use Python 3.11+ with SQLite. Windows — `Start-Atlas.cmd`. Linux — `python3 -B atlas.py --open`. Back up 1.0.0 before upgrading.
