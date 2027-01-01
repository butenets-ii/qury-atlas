# Roadmap · after 0.8.0

## Next proposal · review a late reply against today's card

A reviewer may send back a useful answer after the owner edits a task. Today the [handoff](HANDOFF.md) requires a fresh packet when the original context has changed. A future comparison could preserve useful work without silently replacing newer decisions.

### Acceptance criteria

- For a reply linked to the same authorized project and task, compare the original snapshot, current values and proposed edits side by side. Keep unmatched replies out of the card.
- Let the owner choose fields explicitly. Preserve local edits by default. Show conflicting values, evidence and source before confirmation.
- Recheck the card at confirmation. A further edit requires another preview. Apply the selected fields once, keep the original evidence and record the result in history.
- Preserve the scope of every [owner decision](REQUESTS.md). When context changes, require fresh review. A reply cannot approve its own proposal or trigger external work.

### По-русски

Следующее предложение — сравнение запоздалого ответа с текущей карточкой. Сейчас при изменении исходного контекста нужен свежий пакет передачи. Цель следующего этапа — использовать полезные части ответа, сохраняя собственные правки и доказательства.

Владелец увидит рядом исходный снимок, текущие поля и предложение исполнителя в той же задаче и проекте. По умолчанию останутся локальные значения. Владелец выберет изменения вручную. Если карточка снова изменится до подтверждения, потребуется повторная сверка. Выбранные изменения должны применяться один раз с записью в журнале. Изменение контекста потребует нового согласования. Ответ не сможет сам подтвердить своё предложение или запустить внешнее действие.

## Later

- Validate private HTTPS deployment and recovery on a clean Linux host. Check a physical phone independently from a narrow desktop browser.
- Review provider-specific access, billing and cancellation with a consenting operator before enabling any real calls. Add new official adapters one at a time.
- Improve English diagnostics and paginate long histories.
- Isolate future code workers by operating-system identity and project-specific filesystem, network and credential policies. No arbitrary code execution is available today.

These are proposals. No feature listed here is a prerequisite for offline use.
