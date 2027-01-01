# Security model · 1.4.0

**Private handoffs.** An owner can submit a task ZIP up to 10 MiB to a trusted Atlas for in-memory review. No archive extraction or project creation occurs. The selected server can read the contents. Treat attachments as untrusted. A manifest detects corruption but cannot identify the sender. Verify a separate trusted digest and confirm the author of each returned JSON file. Closing the dialog discards the draft. Clear private downloads when finished. Do not upload database files as assignment packets.

Qury Atlas is a single-owner application for a trusted workstation or a private server. Keep the HTTP service off public networks. Anyone with write access to the application directory or read access to its data, backups or login links is inside the trust boundary. SQLite files are unencrypted. Use a protected user account, disk encryption and a private OS directory. Keep public source code separate from the working installation.

## Report an issue

Use the repository's private vulnerability reporting form when enabled. Otherwise contact the maintainer privately before sharing details. If no private channel is available, request a contact method in an issue without publishing exploit details, private data or logs. Include the build, platform, affected operation, and a minimal reproduction using only invented data. Never send login links, real prompts, provider responses, keys, state or database files. Include the exact release number and platform.

## Boundaries

- Loopback by default. Local cookies are HttpOnly and SameSite Strict. Different ports on the same host share a cookie boundary. Avoid untrusted local servers and browser extensions. Use a dedicated browser profile. For private deployments require a dedicated HTTPS hostname and a proxy that authenticates users, preserves Host and restricts clients. Limit body size, rate and timeouts at the proxy. The Python HTTP service is intended for modest private use.
- A five-minute one-use link grants owner access. A fragment keeps it out of normal HTTP access logs. OS process arguments or browser history may temporarily expose the link. Sessions expire after twelve hours, on logout or restart. Private HTTPS cookies are Secure. A new link is required after restarting.
- Project grants and task ownership are verified on the server. Changes to project records and execution permissions require the owner. Granted readers can update their own read markers. No new user management, tenant sandbox, remote shell, plugins, user-supplied commands, or arbitrary network targets. Agents are labels until a project-specific connection is approved. The optional Windows launcher controls Docker locally for a fixed model job. Do not grant an untrusted worker access to this process or the SQLite volume.
- Treat pasted text, model outputs, URLs and files as untrusted. Files are data in SQLite. Name and format checks are basic safeguards, not antivirus. Do not run downloaded content or open untrusted CSVs with formulas enabled. Task briefs omit raw messages and binary files. Check the summary and free-text fields before any sharing. Project exports contain the full history, links and materials. Keep them private.
- Keep external model access disabled unless you understand the provider, payload, pricing, network policy, and resource limits. Use separate restricted credentials per project, only on the server. Use provider-side caps where available. Local estimates cannot guarantee the provider's final invoice. A pending cancellation or ambiguous failure requires reconciliation. Never automatically retry a potentially submitted request.
- Restore trusted backups under a new directory. Verify the project history before re-enabling external calls. Never import a database from an untrusted sender. If you suspect compromise, stop Atlas, revoke the provider credentials separately, preserve a private copy for investigation and recover into a clean installation.

[Deployment](docs/DEPLOYMENT.md) · [Backups](docs/BACKUP-RESTORE.md) · [Provider policy](docs/PROVIDERS.md)

## Optional Windows Qwen / Локальная Qwen в Windows

Only the owner should run the [local launcher](docs/GENERATION.md#english). Docker control privileges are powerful. Use a trusted local Linux engine in Docker Desktop and verified assets outside the application and data directories. Keep Atlas on loopback. Never forward this instance, expose it through a reverse proxy, give Docker privileges to web clients or mount a Docker control socket into the server or model container. Standard startup, the Docker server, `--pilot` and `ATLAS_DISABLE_LOCAL=1` leave Qwen unavailable.

Check the selected text for private data. No fields selected means the built-in sample only. A single approval covers one reviewed request. A cancelled run still consumes the assignment. Treat the response as untrusted text. The local snapshot includes more data than the model input. Protect exports and backups. Stop this process and use the ordinary launcher to remove the Qwen binding.

**RU** · Только владелец запускает [локальную Qwen](docs/GENERATION.md) через доверенный Linux-движок Docker Desktop. Сверьте файлы вне каталогов приложения и данных. Управление Docker даёт широкие права. Не открывайте этот экземпляр из сети, через прокси или туннель. Не передавайте управление Docker клиентам и контейнерам. Проверьте выбранный текст на наличие секретов. Относитесь к ответу как к непроверенному тексту. Защитите экспорт и резерв. Для отключения остановите этот процесс и запустите Atlas обычным способом.

## Generation contract

[Check contract](docs/GENERATION.md) validates a capabilities JSON document offline. Treat imported descriptions as untrusted data. No runtime is authorized by a description, a profile name or a synthetic reply. A one-time approval covers only the check. Leave all fields unselected for the built-in sample. A compatible JSON document cannot establish runtime isolation. Cancel within five seconds. A completed check adds a marked synthetic reply to history and leaves the working result unchanged. Protect that record like the rest of the task.

Do not put endpoints, credentials or private identifiers in a read-only [Office configuration](docs/OFFICE.md). Review the selected changes before confirming them. The queue changes only local Atlas records and grants no write access to the source.

## Built-in local model

Only the owner can set the [local model](docs/LOCAL-MODEL.md) limit and approve one request on a manual task. The default project limit is zero. The five-second cancellation window applies to this model. Its successful request count is separate from practice units and provider charges. Set `ATLAS_DISABLE_LOCAL=1` before starting Atlas to block the adapter completely. An unset value or `0` allows it subject to project limits and approval. The manual `--pilot` always blocks it.

`atlas-action-v1` processes only `facts`, `summary` and `next` inside Atlas without network access. It can quote a stale instruction. Review the source before acting. A quote cannot authorize an operation or change a decision or the next step. The task and its history retain text and a snapshot. Protect exports and backups accordingly. Transferring a project does not transfer the local model limit.

## Test runners

Only the owner can configure [test runners](docs/RUNS.md), review input and authorize a check. They are off by default and unavailable under `--pilot`. The server processes the reviewed content in memory without network access or model calls. Results and job history persist on the task. Keep task content, exports and backups private. No practice unit grants spending authority, provider access, shell access or permission to run another job.

A preview expires after 90 seconds. One approval starts a 20-second cancellation window. Cancellation or a server stop before completion releases the practice reservation and leaves the original assignment used. Sign-in cannot reset that decision. Project transfer resets permissions while preserving the accounting history. Restored execution stays paused.

For any [additional language model runtime](docs/PROVIDERS.md), require an isolated project identity, a verified peer on an approved local channel, denied outbound network access and explicit resource and permission limits. A backup runtime requires new consent. If submission may have occurred, retain the reservation and reconcile before any new attempt. No automatic failover.

## Handoff and server boundaries

Check all text, decision references and selected files before sharing. The manifest does not authenticate a sender. Treat received content as untrusted. A packet reply is a typed data operation, never a command. Use the [manual pilot](docs/PILOT.md) only with a dedicated private HTTPS origin, verified sandbox and authorized reverse proxy. Its one-use sign-in URL must remain private. Keep local paths, database files, operational reports and exported replies out of issues and public repositories.

## Operations and Office files

Only the owner can receive host diagnostics, create backups or import Office snapshots. Operations are not available through public health checks. The dashboard shows backup times, byte counts and checksums. It does not serve the database for download. Protect the operations ledger, backups and all data directories with OS permissions. A file digest verifies agreement with the supplied bytes, not the authority of a sender. Check the digest separately. Use only anonymous approved identifiers. A first Office import creates a durable scope binding. Back up before binding. The planning template in Team cannot activate a model service or discover other runtimes.

Project history keeps source values, including rejected proposals, for audit. Protect backups and the original JSON. The owner-only receipt omits names, values, identifiers, timestamps and addresses. Counts can still reveal activity. Never treat local preview as permission to publish a snapshot.

## Calendar downloads

Only the owner may preview and download ICS. One project per file. All-day dates, opaque UIDs and revision metadata are still sensitive. Review optional titles carefully. Download to private storage. A calendar client or synchronized folder may upload the file. CLASS:PRIVATE does not encrypt data. See [Calendar](docs/CALENDAR.md).

## Personal review

Each granted user may acknowledge their own displayed project events. The server binds acknowledgements to a process-local signed receipt, principal, project and event boundaries. The review cursor cannot authorize work or change the audit log. Do not log receipts or include private material in card titles. See [Change review](docs/CHANGES.md).

## Owner decisions

Only the owner can read proposal text, submit forms and record decisions. Project grants still apply. The per-project feed shows status and time to authorized readers. Offline JSON is untrusted. Verify the author and evidence separately. Review exact scope before accepting. An accepted option is a local record and cannot authorize tools or payments. Keep full project exports, backups, request forms and private history outside version control. After restoration recheck decisions against any newer facts.

## Offline replies

The authenticated owner can preview and merge a single reply bound to a packet in the same project and task. Review choices and context again if the card changes. A packet can never authorize an external action. The assignee name is unverified. Only the documented proposal fields can be applied. Current task values remain visible to granted readers. Full reply payloads, rejected proposals and owner comments stay out of reader history and the activity feed. Treat project exports and backups as private.

## Portable archives

Only the owner can preview, export or import a [project transfer](docs/TRANSFER.md). A preview is bound to the exact archive and comparison result for this running process. Preview again after restart. The manifest ensures internal consistency. Anyone who can rewrite the archive can also replace the manifest. Verify the sender and compare the entire file digest over a separate trusted channel. Never treat imported text as authorization or proof of identity.

Use approved synthetic or reviewed content only. Contact and secret filtering is incomplete, especially for free text and binary files. A private ZIP contains uploaded bytes and history in cleartext. Keep it out of Git, support tickets and public file shares. Imports into instances with ATLAS_CONNECTIONS configured are blocked. Allow sufficient memory for in-memory checks and space for a full backup. Reverse proxies with small request limits may reject uploads before Atlas sees them.

## Recovery rehearsal

Use [test restore](docs/RECOVERY.md) only with backups you trust. A local digest detects changes relative to the recorded bytes. An attacker with filesystem write access can also replace the ledger or receipt. Keep independent protected copies of backups and expected checksums.

The dashboard processes successful owner-managed backups by ID. It accepts no backup path, SQL statements or database uploads. A separate Python process runs the standard restore in a dedicated temporary data directory without provider credentials or an HTTP listener. Process separation does not provide an OS sandbox for untrusted databases. Protect temporary storage, the operations ledger, reports and the paused rollback folder. A forced termination can leave temporary files. Inspect the status and storage before retrying an interrupted operation.

A confirmation is bound to the selected backup and the reviewed database state. Preparation cannot switch the active store. After a restart repeat the rehearsal. Only an operator with filesystem access can activate a different data directory. Close the application first and preserve newer work.
