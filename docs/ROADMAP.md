# Roadmap · after 0.7.0

## Next proposal · request an owner's decision on a card

Give a task a distinct request for the owner to accept or reject. Show the proposal, supporting evidence and the task version it was prepared against. Opening the card or marking its changes as read would leave the request pending.

### Acceptance criteria

- Only the authorized owner can accept or reject a request. Each outcome is recorded on the same card and linked to the original request.
- If the task version has changed, show both versions and require explicit confirmation that the owner reviewed the mismatch before applying the proposal.
- A rejection preserves the previous decision. An acceptance records the new decision exactly once.
- A repeated submission, a second tab and a retry after restart must produce no second decision or side effect. A conflicting response must show the already recorded outcome.

### По-русски

Следующий предложенный этап — запрос решения владельца в карточке. В запросе будут видны предложение, основания и исходная версия задачи. Открытие карточки и отметка о прочтении оставят запрос без ответа.

Владелец сможет отдельно принять или отклонить предложение. При несовпадении версий перед принятием нужно будет явно подтвердить сверку. Отказ сохранит прежнее решение. Принятие добавит одну запись со ссылкой на запрос. Повторное нажатие, другая вкладка или повтор после перезапуска не должны применять решение ещё раз.

## Later

- Validate private HTTPS deployment and recovery on a clean Linux host. Check a physical phone independently from a narrow desktop browser.
- Review provider-specific access, billing and cancellation with a consenting operator before enabling any real calls. Add new official adapters one at a time.
- Compare conflicting replies against their frozen snapshots, offer a reviewed rebase, improve English diagnostics and paginate long histories.
- Isolate future code workers by operating-system identity and project-specific filesystem, network and credential policies. No arbitrary code execution is available today.

These are proposals. No feature listed here is a prerequisite for offline use.
