<img src="web/mark.svg" width="52" alt="Qury Atlas mark">

# Qury Atlas · 1.4.0

**One task, one history, different reviewers.** Keep the original card, decisions and evidence in one primary Atlas. A reviewer can open a single assignment in another Atlas and send back a reply for you to check.

[Русский](README.ru.md) · [First steps](docs/START.md) · [Generation](docs/GENERATION.md) · [Local model](docs/LOCAL-MODEL.md) · [Test runners](docs/RUNS.md) · [Recovery](docs/RECOVERY.md) · [Transfer a project](docs/TRANSFER.md) · [Security](SECURITY.md) · [Release notes](RELEASE_NOTES.md)

## Quick start

Extract the entire release ZIP to a new folder. For standard use you need Python 3.11+ with SQLite and a current browser. No account, model download or package installation is required.

- **Windows** · Double-click `Start-Atlas.cmd`. With only the Python launcher, use `py -3 -B atlas.py --open`.
- **Linux desktop** · Run `python3 -B atlas.py --open` in the extracted folder as a regular user.

A new database opens empty. **Create project and task** saves both from one form. To explore first, choose **Load example** while the database is empty. It adds two fictional projects. If someone sent you a task, choose **Open assignment**.

[Welcome screen](docs/welcome.png) · [Assignment on a narrow screen](docs/assignment-mobile.png) · [Example projects](tests/preview-en.png)

## Generate a short reply with local Qwen on Windows

Standard startup leaves Qwen off. The owner can enable it from a local console using Docker Desktop with a local Linux engine, a pinned image and [three separately supplied files](docs/GENERATION.md#assets). Stop the earlier Atlas instance. From the extracted directory, replace `PATH_TO_ASSETS` with the absolute path to the private asset folder.

```powershell
python -I -B qwen_atlas.py --assets "PATH_TO_ASSETS" --open
```

Keep this instance on loopback. On a fresh manual assignment, open **Generation**, choose Qwen and preview. Leave all fields unchecked for the fictional sample. Approve once within 90 seconds. You have five seconds to cancel before execution. Read the response and source in history. The working result stays intact. Even after cancellation, use **Hand off** before another attempt.

**Check contract** remains available without Qwen. It records a synthetic receipt without inference. The [setup guide](docs/GENERATION.md#english) explains Docker privileges, input limits and how to disable Qwen. Release checks use synthetic scenarios only. API cost is $0.

## Find an upcoming action in a task

The built-in [local model](docs/LOCAL-MODEL.md) `atlas-action-v1` looks for a line describing work still to do. It runs on the CPU inside Atlas, using only Python and no network. It was trained on original synthetic examples in English and Russian. It can quote an existing line and name the source field, or return no match. It cannot generate a plan or carry it out.

1. As the owner, open a manually assigned task in a new project. In the summary, put “The gallery plan is ready.” and “Confirm the opening time with the guide.” on separate lines. Save the task.
2. Choose **Local model → Limit** and set **1**. The project limit counts successful requests. It defaults to 0 (off) and goes up to 1,000. API cost is $0.
3. Open **Preview**. Review the text, then choose **Allow once**. You have **5 seconds** to cancel.
4. Read the result on the same card. Check any quote against the source. A prediction can be wrong, especially if the text includes abandoned plans. The decision history and the next-step field stay unchanged.

Only `facts`, `summary` and `next` are considered. Put one candidate per line. The combined JSON values must fit in 8,192 bytes, with at most 96 lines and 512 characters per line. The feature is unavailable in `--pilot`.

## Try the two test runners

As owner, open a manually assigned task with a permitted profile. Under **Test runners → Configure**, allow **Context check** (1 practice unit) and **Handoff check** (2). Set a project limit of 3 for a fresh trial. Select a check, read **Preview** and choose **Allow once** within 90 seconds. The queue gives you 20 seconds to cancel. Results appear on the card. For a second check, choose **Hand off** and approve the new assignment separately.

[How test runners work](docs/RUNS.md) · Off by default and unavailable in `--pilot`. Both checks run in server memory without network access or model inference. Practice units are separate from money. API cost is $0. Office exchange remains manual.

## Exchange one assignment

1. **Primary Atlas A** · On the original card, choose **Handoff packet**. Review the decisions and selected files. Send the private ZIP through a trusted channel and share its SHA-256 separately.
2. **Reviewer’s Atlas B** · On a trusted Atlas home page, choose **Open assignment**, select the ZIP (up to 10 MiB) and enter the expected SHA-256. That instance checks the archive in memory. Check the decisions and files before replying.
3. Enter the reply source and text. Optionally propose a next step and due date. Select **Download reply** and return the JSON file privately. You can do this without creating a project or editing JSON.
4. **Back in A** · On the original card, open **Packet reply**, choose the returned file and [review each change](docs/MERGE.md). Check the source independently.

Choose one primary instance for edits. [Project transfer](docs/TRANSFER.md) moves a whole project separately. Neither workflow synchronizes databases.

## Local access

The desktop launcher opens a single-use owner link. Keep it private. Atlas listens only on this computer by default. A bookmark alone cannot sign you in.

**Headless Linux** · Keep `python3 -B atlas.py --serve` running in one terminal. Run `python3 -B atlas.py --issue` in a second terminal on the **same machine**, in the same directory with the same user and environment. The command prints a local link. It neither starts a browser nor makes the service reachable from another computer. [Headless instructions](docs/START.md)

If another app uses the port, choose a free port from 1024 to 65535 and set `ATLAS_PORT` in both terminals. To stop Atlas use its local menu or press Ctrl+C in the serving terminal. Closing a tab leaves Atlas running.

**Capacity** · Project transfer and automated test restore support up to **500 tasks per project**, including archived tasks. Archiving does not lower the count. Atlas never deletes a 501st task to meet this limit. Keep your full database backup.

## Check a backup before you need it

1. Open **Atlas status** as the owner. Create a backup there, then select **Test restore** and choose a backup created through the panel.
2. Review the SHA-256 and SQLite checks. Atlas also checks tasks, links between records, assignments, history, decisions and attachments. Compare the counts for the backup and the live database. Later edits may explain differences. Equal counts alone cannot prove the records are identical.
3. Stop here for a routine check. Atlas used a private temporary copy without opening a listener, connecting to providers or writing to the live database.
4. If you need a separate recovery copy, confirm **Prepare rollback**. If the live database changed, run **Test restore** again first. Atlas repeats the checks and writes a paused copy to `ATLAS_DATA/rollback-ready/atlas.sqlite3`. The original database stays active.

For a trusted backup stored separately, replace `FILE` with its path and `HEX` with the expected SHA-256 you recorded independently. Use `python3` on Linux.

```sh
python -B recovery.py check FILE --sha256 HEX
```

[Recovery guide](docs/RECOVERY.md) · [Desktop in Russian](docs/recovery.png) · [Narrow view in English](docs/recovery-mobile.png)

## Move one project to another Atlas

1. In the source project, select **Transfer project**. Review the contents before confirming. The portable ZIP includes free text and uploaded attachments. Check them for confidential material. Atlas never fetches files from links.
2. Keep the ZIP private. Compare its SHA-256 with the value from the source over a trusted channel. Provider settings, credentials, access grants and sessions stay on the source installation. Text and attachments may still contain secrets you entered yourself.
3. On the destination home page, choose **Import project**. Select the portable ZIP and inspect the preview before confirming. For a first trial, use an isolated workspace with `ATLAS_EMPTY=1` set before creating its database.
4. Atlas backs up the destination database first. It then adds the new project in one transaction. Verify the imported project is paused and inspect a card and an attachment. Repeating the same transfer creates no duplicate. Different contents under the same project ID or other ID conflicts block import.

For rollback, restore the pre-import database backup into a separate empty data directory. This returns the whole workspace to the time of the backup. Keep the current database for comparison.

[Transfer and rollback](docs/TRANSFER.md) · [Desktop in Russian](docs/transfer.png) · [Narrow view in English](docs/transfer-mobile.png)

## Review a late reply without losing your edits

1. On a test card, choose **Handoff packet**. After saving the packet, edit the next step in Atlas, for example “Measure the east entrance”.
2. In a second Atlas, choose **Open assignment** on the home page. Open the saved ZIP and write a reply. Propose “Measure the west entrance” as the next step. Select **Download reply**.
3. Return to the original card and choose **Packet reply**. Select the downloaded JSON. Compare the original next step, the suggestion and your current value. Keep your edit to decline the suggestion, or accept the replacement with explicit conflict consent. Defer the result if it still needs checking.
4. Reopen deferred work from the task, task map, requests queue or changes feed. An exact replay adds no duplicate. You can undo the last merge only while its context is unchanged. Undo leaves the packet closed and does not restore approvals.

The review keeps version, assignment, decisions and evidence intact. Context changes require fresh approval. Older plain replies still work through **Packet reply** under their original rules.

[Reply format and review](docs/MERGE.md) · [Desktop in Russian](docs/merge.png) · [Narrow view in English](docs/merge-mobile.png)

## Ask the owner to choose

1. In a test task, select **Request decision**. Enter the assigned performer's question manually or import their completed offline JSON form. Check the source yourself. A profile name or a file cannot verify who wrote the request.
2. For example, ask which entrance to use for a rehearsal of the exhibition tour. Compare the east entrance (quieter) with the west entrance (shorter walk). Cite a dated floor plan, propose an option and limit the choice to one rehearsal. List anything that can continue meanwhile, such as proofreading labels.
3. Open the [owner's queue](docs/REQUESTS.md). Search or filter by project and status. Review the scope, evidence and version. Accept one option, decline, or ask for clarification. The task retains the comment and earlier exchanges. A request can also be withdrawn.
4. Check **Task map** for work awaiting a choice and **What's changed** for updates. Marking an entry as read leaves the request open. If the context changes, review a fresh request. The old answer remains in history.

The choice applies only to the recorded scope and version. It grants no external permissions, launches no model and makes no payment.

[Desktop view in Russian](docs/requests.png) · [Narrow view in English](docs/requests-mobile.png)

## Catch up on one project

1. Open **What's changed**. The project list shows unread counts for projects you can access. Select one project to see its oldest unread changes, up to 50 at a time. Opening or closing the view leaves the count unchanged.
2. Check deadline and priority changes, blockers, assignments, statuses and decisions that may need review. The feed also notes attachments and Office activity. It omits message bodies, file names and decision text. Open the relevant card for details.
3. If you searched or filtered by type or source, choose **Clear filters**. Select **Mark as read**. Only the displayed batch counts as read. Later arrivals and the rest of the queue stay unread. For example, with 53 unread entries and one new arrival during review, confirming the first 50 leaves four.

Atlas remembers the last acknowledged event separately for each user and project across restarts. An owner or reader with project access can mark only their own batch. This leaves the task and its audit history intact.

[View the feed](tests/preview-changes.png) · [How read markers work](docs/CHANGES.md)

## Plan the week and save a calendar file

Start with **Today's focus** in **Task map**. **Need attention** highlights decisions, deadlines and open questions. **Waiting on tasks** shows unfinished dependencies. **Ready to continue** lists tasks with no known blockers. A task may need attention and be waiting on another task. These local suggestions never launch an agent.

1. **Weekly overview** starts today on your device and covers seven calendar days. Move a week at a time or select a single day. Results are grouped by project. Filter by project, profile, status or priority.
2. Check overdue work, undated tasks and blockers. A task can be blocked by an unfinished dependency even if its own status is **In progress**. **For review** includes active tasks with the status **Under review** and those whose latest decision records a different version from the card.
3. Choose **Date & history** on an active task. Set the deadline to tomorrow and choose high, normal or low priority. The same panel shows earlier dates and assignments.
4. Select tomorrow in the overview, then choose **Export ICS**. Pick **1–100 active tasks with due dates from one project** in the filtered results. Choose **Preview**, check dates and titles, then select **Download ICS**. If the underlying cards change, refresh and preview again.

[Weekly view](tests/preview-week.png) · [Export preview](tests/preview-calendar.png) · [Narrow layout](tests/preview-narrow-week.png) · [Calendar guide](docs/CALENDAR.md)

By default, each all-day event displays **Task due** and its date. You can opt in to the task title, project name, profile and priority. These details may appear on shared calendars and lock screens. Each event has a stable identifier. Keep it private even with neutral titles.

Atlas saves a local file. Import it manually in a calendar client. Changing a deadline in Atlas does not update an imported event automatically. Some clients create duplicates on repeat imports.

## Try a selective Office review

Import a [read-only Office configuration](docs/OFFICE.md) without addresses or secrets. Filter the proposed changes in the queue, compare them with the current task and confirm the selection. Atlas updates local records only. It never writes back to the source. To try the file workflow with fictional data, use the samples below.

1. In a disposable project choose **Office → Sample A**. Accept all four rows. The first acceptance binds the source to this project. Use a different test project for Sample B.
2. Open **Verify backup** (source ID `TASK-101`). Change its title and set **Due date** to tomorrow. Save. Find it under tomorrow in the weekly view. Follow the source link back to **Office**.
3. Choose **Compare sample A · r2**. Select only health, the title of `TASK-101` and the status of `TASK-102`. Confirm with **Accept selection**. The source title changes in the Office summary. The card keeps your own title and deadline. The previous build and proof digest remain in the summary.
4. Choose **Download receipt**. For this example in a new project the JSON shows 2 reviews, 7 accepted rows, 2 rejected rows and 1 conflict. Conflicts overlap the other counts. The receipt omits names, IDs, dates and source details. Keep the full project export private, including declined input.

For a longer [offline review exercise](tests/check_office_read.py), use synthetic snapshots from two separate projects. Follow A through r1 → r2 → r3 and B through r1 → r2. Preview each revision, check that manual edits survive, then replay a snapshot and look for duplicates. No live Office connection is required.

[Task map preview](tests/preview-plan.png) · [Field comparison](tests/preview-diff.png) · [Office format and safeguards](docs/OFFICE.md)

## Operations

- Open **Atlas status** in the header. Check SQLite, create a verified backup and inspect the latest success or error. Move a copy off the application disk. [Backup and restore](docs/BACKUP-RESTORE.md)
- For an approved offline import, provide the exact JSON file and an independently obtained SHA-256. Proof references consist of IDs and digests. Atlas never fetches source documents or writes back to Office.
- **Team** offers an offline cost calculator and a preview of a proposed runtime for a general-purpose model. Use **Local model** on a task for the built-in action finder.
- Private Linux operators can run `python3 -B deploy/atlasctl.py preflight` from a verified release. Read [the deployment procedure](docs/PILOT.md) before installing. A fresh layout still requires separate operator rights and a dedicated private HTTPS origin.

![Technical snapshot from a fictional source](tests/preview-office.png)

## Your first handoff

**Guide** · [Evidence packets and checked replies](docs/HANDOFF.md) · [Private systemd pilot](docs/PILOT.md) · [Office file import](docs/OFFICE.md)

1. In an empty test workspace, choose **EN** and **Load example**. Open **Northlight Studio** and task **T-101**. The included sample records are fictional and retain their original text when switching languages.
2. Add a decision and a version. Attach a short evidence file, then cite its ID in another decision. Save a snapshot.
3. Hand the task from Astra to Claude. Edit the next step and confirm. This closes the prior assignment. A profile name does not establish a provider connection.
4. [Exchange the assignment](docs/START.md) and [review the returned edits](docs/MERGE.md). To replace an old decision, choose it in the separate decision form.
5. Copy the brief or save the task ZIP. Material URLs omit query strings and fragments in these two outputs. Check paths and free text for confidential content before sharing. Paste the result back using manual import with a source, role and version. Return the same task to Astra. Inspect earlier snapshots and the timeline.
6. Review the actual result before confirming completion. Project settings control profiles, budget and pauses. The archive is reversible. A project ZIP includes full history and attachments. Keep it private.

[Task view](tests/preview-card.png) · [Narrow layout](tests/preview-phone.png) · [Project map and design](docs/ARCHITECTURE.md)

## Start with your own data

Keep your working data in a private directory separate from the application. Atlas uses `state/` by default. A fresh database starts empty. To preload [example projects](tests/preview-en.png) on first creation, choose `ATLAS_SAMPLE=en`, `ATLAS_SAMPLE=ru` or `ATLAS_EMPTY=0`. Setting `ATLAS_EMPTY=1` forces an empty start. These settings never clear an existing database or translate saved entries. For a Linux desktop, use the following settings.

```sh
export ATLAS_DATA="$HOME/.local/share/qury-atlas"
export ATLAS_EMPTY=1
python3 -B atlas.py --open
```

For Windows PowerShell, use an equivalent user-specific directory.

```powershell
$env:ATLAS_DATA = Join-Path $env:LOCALAPPDATA 'QuryAtlas\state'
$env:ATLAS_EMPTY = '1'
.\Start-Atlas.cmd
```

Retain the same environment for subsequent commands. The sample `.env.example` is documentation. Python does not automatically load environment files.

## What can run

| Mode | Access | Scope and limits |
| --- | --- | --- |
| Manual | Always available offline | Browser handoff, restart, import and export |
| [Generation](docs/GENERATION.md#english) | Owner, one manual assignment | Offline contract check or optional local Qwen via Windows launcher. Both keep the working result intact |
| [Local model](docs/LOCAL-MODEL.md) | One owner approval on a manual task | Quotes an existing line or abstains. Up to 1,000 successful requests per project, separate from practice units and money |
| [Test runners](docs/RUNS.md) | Owner approval for one manual assignment | Two local checks with a shared project limit from 0 to 10,000 practice units |
| Loopback test | Explicit per-project test profile | Tested against a synthetic local HTTP server |
| OpenAI Responses API | Explicit server configuration, separate key per project, allowed profile, budget and one confirmed request | Live generation and billing require separate authorization and testing |
| Other assistants and Office | Manual exchange and reviewed read-only Office imports | No native session transfer, account reuse, ACP/CLI execution or Office synchronization |

There is no autonomous scheduler. An execution job can use an assignment only once. Cancelling a queued test or stopping Atlas before it completes releases its practice units. The assignment stays used even after a new sign-in. For external providers a stop request interrupts local waiting. It cannot guarantee remote cancellation. Ambiguous results require reconciliation. Review the exact text before sending. See [provider setup and limitations](docs/PROVIDERS.md).

## Back up, upgrade, recover

**1.4.0 keeps SQLite schema 3.** Use the complete release. Leave space for the backup, temporary restore and optional rollback copy, including attachments.

1. Stop Atlas 1.3.0. Keep its code and settings. With its original data environment, run `python3 -B storage.py backup new-copy.sqlite3` on Linux or `python -B storage.py backup new-copy.sqlite3` on Windows. Choose a new private file and keep a verified copy separately.
2. Extract 1.4.0 into a separate directory. Set `ATLAS_DATA` to the existing data directory, including the old `state/` if you used the default. A 1.3.0 database needs no schema change. Atlas saves a verified copy before migrating schema 1 or 2.
3. For rollback, stop 1.4.0 and preserve its database. Use the original 1.3.0 release to [restore the pre-upgrade backup](docs/BACKUP-RESTORE.md) into a separate empty directory. Verify the records before switching. Later edits and model results remain in the 1.4.0 database.

[Recovery procedure](docs/BACKUP-RESTORE.md) · [Private deployment and Docker](docs/DEPLOYMENT.md) · [Contributing and tests](CONTRIBUTING.md)

## Limits

One trusted owner and one writing process per database. Use a protected local filesystem. This release is not a public multi-tenant hosting platform. The UI is in English and Russian. Some validation details and historical events retain the original language. Text and selected image/PDF attachments are limited to 1 MiB each and 32 MiB per project.

[MIT](LICENSE) · [Third-party notices and design references](docs/THIRD_PARTY_NOTICES.md)
