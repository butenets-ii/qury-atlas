# Roadmap · after 0.11.0

## Goal for 1.0 · one end-to-end acceptance run

A reviewer should be able to follow the public instructions on a clean installation, use Atlas offline and recover the same synthetic work. The release decision depends on the evidence from this run and an independent review.

1. Verify the release archive against its published SHA-256. Start in an empty data directory with no provider credentials. Record the version and confirm local access.
2. Create two sample projects. In the first, record a task, dependency, decision and attachment. Change the assignment and restart. Check the original task ID, history and separation from the second project.
3. Create a panel backup. Add a later edit so the two states can be distinguished. Run [Test restore](RECOVERY.md), compare the inventories and prepare a paused rollback copy. Verify that the original still contains the later edit.
4. Open the recovered workspace separately with external execution disabled. Check task links, assignment, history, decision and attachment bytes against the saved state. Preserve the current database.
5. Have an independent reviewer verify the outcome and release contents. Record the archive digest, expected and actual results, limitations and any blocking issues without including private records or credentials.

### По-русски

Цель 1.0 — одна сквозная приёмка на чистой установке по открытой инструкции. Проверяющий сверяет SHA-256 архива, заводит два учебных проекта, меняет исполнителя задачи и после перезапуска проверяет связи, историю, решение, вложение и разделение проектов.

После создания резерва проверяющий вносит различимую правку, выполняет [пробное восстановление](RECOVERY.md) и готовит копию на паузе. В отдельном хранилище нужно подтвердить состояние на момент резервирования, включая содержимое вложения. В рабочей базе должна остаться более поздняя правка. Независимый проверяющий сверяет результат и состав выпуска. Итог приёмки фиксирует ожидаемые и фактические результаты, ограничения и нерешённые проблемы без личных данных и ключей.

## Separate proposals beyond the acceptance run

- Validate private HTTPS deployment and recovery on a clean Linux host. Check a physical phone independently from a narrow desktop browser.
- Review provider-specific access, billing and cancellation with a consenting operator before enabling any real calls. Add new official adapters one at a time.
- Improve English diagnostics and paginate long histories.
- Isolate future code workers by operating-system identity and project-specific filesystem, network and credential policies. No arbitrary code execution is available today.

These are proposals. No feature listed here is a prerequisite for offline use.
