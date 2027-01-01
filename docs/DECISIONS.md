# Decision log

| ID | Choice | Consequence |
| --- | --- | --- |
| 01 | Maintain the original Python and SQLite codebase | Existing schema 1 databases migrate in place after a verified copy |
| 02 | Separate task identity from assignment and job | A manual transfer keeps its history and cannot reopen an old execution |
| 03 | Archive instead of delete | Project history and file references survive cleanup |
| 04 | Keep bounded evidence files in SQLite | One backup covers both metadata and bytes, with 1 MiB per file and 32 MiB per project |
| 05 | Default to manual use | First launch requires no model credentials and cannot create a charge |
| 06 | Separate connection settings from source and user input | A reviewed adapter controls the destination and auth for a project |
| 07 | Persist a reservation before submission | Uncertain outcomes must be reconciled, including interruption at restart |
| 08 | Release a reviewed allowlist in a clean repository | Working history, databases and private service addresses stay outside public sources |

[Source review](THIRD_PARTY_NOTICES.md) · [Design](ARCHITECTURE.md)

## 0.3.0 · frozen packets

Keep decisions append-only. Explicit supersession makes cancellation traceable. Save a scoped packet event with a snapshot instead of copying file contents into each event. Reject a stale reply before it changes the card. Source labels remain user-supplied. The pilot refuses provider configuration and runs under a separate OS identity. No schema migration or new runtime dependency.

## 0.4.0 · operations and Office

Keep the maintenance ledger local to the installation. Publish backup filenames only after a validated SQLite copy and never prune by default. Restore pilot data with a separately approved origin marker and start it paused. Bind a single authorized Office scope per project. Keep each new observation in the event stream, preserve owner edits and include technical metadata in handoff only by opt-in. Separate cost planning from credentials and network dispatch. Leave TLS, ACLs and service activation in operator hands.

## 0.5.0 · dates and selective review

| Choice | Consequence |
| --- | --- |
| Store a calendar date on the card | The device determines today. A different server time zone cannot shift a deadline. |
| Show version drift as a warning | The owner can inspect the decision and its history before superseding it. |
| Separate raw Office input from accepted values | Local edits, deadlines and missing cards survive review. The source digest covers the original bytes. |
| Record explicit rejections and keep preview read-only | A first refusal claims no scope. Replaying the same decision makes no new entry. |
| Export aggregate counts separately | A conflict also counts as accepted or rejected. The private archive retains the underlying input. |

Схема SQLite 2 сохранена. Срок принадлежит владельцу карточки. Подтверждение выбирает поля внешней сводки, а отказ сохраняет прежние значения.
