# Interfaces and ownership

## 1.3.0 · Generation and Office

[Generation](GENERATION.md) defines a common adapter contract. A capability JSON document can be checked offline. The owner can allow one synthetic check on a manual task and cancel within five seconds. Its journal entry preserves the working result. The live runtime stays unconfigured pending approval.

[Office](OFFICE.md) accepts read-only configuration without endpoints or secrets. Filter the queue and confirm local changes. The source retains its records unchanged.

[Генерация](GENERATION.md) проверяет JSON с описанием возможностей адаптера без сети. Синтетический ответ остаётся в журнале, рабочий результат не меняется. Для живого вызова требуется отдельное согласование. Конфигурация [Office](OFFICE.md) для чтения не содержит адресов или секретов. Владелец фильтрует очередь и подтверждает изменения только в Atlas.

## Provider interface implemented in 0.2.0

```text
describe(project_id) -> {enabled, kind, model, reserve, reason, fingerprint}
check(project_id, expected, cancel_event) -> None | AdapterError
run(project_id, expected, prompt, cancel_event) -> {text, cost, usage} | AdapterError
```

Policy comes from an operator-managed project directory. A browser cannot select a host, set credentials, call arbitrary tools or execute code. The transport rechecks the expected policy before use. The owner approves one job at a time. The adapter sees a limited task text and has no direct database handle. Costs are integer millionths of USD. Actual upstream billing may differ.

New adapters require reviewed code and local failure tests. Keep auth project-specific, limit endpoints, support cancellation, bound request and response sizes, and return safe errors. Never import a browser profile or share a subscription. See [provider configuration](PROVIDERS.md).

## Manual handoff

Roles and profile labels are independent of accounts. Atlas can save a human-authored summary, export it to another client and record a result with source, role and version. A new assignment does not carry another vendor's session or hidden state. A future ACP client would need explicit capability negotiation. A future MCP integration would grant access only to selected project resources. Neither protocol is active here.

## Future online Office synchronization · proposal

Atlas owns AI assignments, handoffs, decisions, evidence and project access. A linked external application keeps business records and workflow rules. Opening a link is a user-initiated browser action. No synchronization runs in this release.

```text
ExternalKey = {service_id, workspace_id, remote_id}
bind(scope, task_id, key, expected_revision, operation_id) -> Projection
read(scope, task_id, known_revision) -> Projection | unchanged | gone
propose(scope, task_id, base_revision, result_id) -> Diff
apply(scope, approved_diff_id, operation_id) -> Revision | conflict
```

Future storage must enforce uniqueness on both (project, task) and ExternalKey. The actor and permitted service come from server-side authorization. Require read-only approval first. Changes require an owner-reviewed diff and conditional write against the exact version. A timeout requires reconciliation before another request.

## По-русски

Atlas хранит поручение и историю передачи. Предметные записи остаются в профильной системе. Для будущей привязки нужны уникальные ключи с обеих сторон, подтверждение полей и версии. Запись в сторонний Office пока отсутствует. Рабочие подключения описаны в [инструкции](PROVIDERS.md).

[Offline import](OFFICE.md) is implemented in 0.4.0. It accepts a narrow technical projection from a file, without network grants. The online operations above remain proposals.
