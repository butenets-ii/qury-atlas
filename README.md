<img src="web/mark.svg" width="52" alt="Qury Atlas mark">

# Qury Atlas · 0.7.0

**Keep one task across different assistants.** Record a decision, freeze a brief and hand it to the next reviewer. Keep the same ID, artifacts, costs and conversation when you come back.

[Русский](README.ru.md) · [Quick start](#quick-start) · [Provider policy](docs/PROVIDERS.md) · [Security](SECURITY.md) · [Release notes](CHANGELOG.md)

![Qury Atlas with two fictional projects](tests/preview-en.png)

## Quick start

Python 3.11 or later with SQLite and a current browser. No package installation, account or model is needed. Extract the entire release ZIP into a new directory. Open a terminal there. Do not run the app inside the archive.

**Windows** · Double-click `Start-Atlas.cmd`. If Python is available only through the Windows launcher, use `py -3 -B atlas.py --open`.

**Linux** · Run the following command as a normal user.

```sh
python3 -B atlas.py --open
```

To initialize English examples and default to English in a new browser profile, set `ATLAS_SAMPLE=en` before starting (`$env:ATLAS_SAMPLE='en'` in PowerShell or `export ATLAS_SAMPLE=en` in a POSIX shell). Existing records never change language automatically.

The default listener is `http://127.0.0.1:18861/`. The launcher opens a single-use sign-in link. A bookmark alone will not authenticate you. For a headless start use `python3 -B atlas.py --serve` and then `python3 -B atlas.py --issue` in a second terminal with the same environment. Use the private link locally. Do not forward it. For a remote host use [private HTTPS deployment](docs/DEPLOYMENT.md).

If the port is taken, set `ATLAS_PORT` to a free port between 1024 and 65535 before both commands. Atlas never terminates another application. Close Atlas from the server menu in the local UI or press Ctrl+C in its own terminal. Closing the tab alone does not stop the service.

## Catch up on one project

1. Open **What's changed** (`#changes`). The project list shows unread counts for projects you can access. Select one project to see its oldest unread changes, up to 50 at a time. Opening or closing the view leaves the count unchanged.
2. Check deadline and priority changes, blockers, assignments, statuses and decisions that may need review. The feed also notes attachments and Office activity. It omits message bodies, file names and decision text. Open the relevant card for details.
3. If you searched or filtered by type or source, choose **Clear filters**. Select **Mark as read**. Only the displayed batch counts as read. Later arrivals and the rest of the queue stay unread. For example, with 53 unread entries and one new arrival during review, confirming the first 50 leaves four.

Atlas remembers the last acknowledged event separately for each user and project across restarts. An owner or reader with project access can mark only their own batch. This leaves the task and its audit history intact.

[View the feed](tests/preview-changes.png) · [How read markers work](docs/CHANGES.md)

## Plan the week and save a calendar file

Start with **Today's focus** in **Task map** (`#plan`). **Need attention** highlights decisions, deadlines and open questions. **Waiting on tasks** shows unfinished dependencies. **Ready to continue** lists tasks with no known blockers. A task may need attention and be waiting on another task. These local suggestions never launch an agent.

1. **Weekly overview** starts today on your device and covers seven calendar days. Move a week at a time or select a single day. Results are grouped by project. Filter by project, profile, status or priority.
2. Check overdue work, undated tasks and blockers. A task can be blocked by an unfinished dependency even if its own status is **In progress**. **For review** includes active tasks with the status **Under review** and those whose latest decision records a different version from the card.
3. Choose **Date & history** on an active task. Set the deadline to tomorrow and choose high, normal or low priority. The same panel shows earlier dates and assignments.
4. Select tomorrow in the overview, then choose **Export ICS**. Pick **1–100 active tasks with due dates from one project** in the filtered results. Choose **Preview**, check dates and titles, then select **Download ICS**. If the underlying cards change, refresh and preview again.

[Weekly view](tests/preview-week.png) · [Export preview](tests/preview-calendar.png) · [Narrow layout](tests/preview-narrow-week.png) · [Calendar guide](docs/CALENDAR.md)

By default, each all-day event displays **Task due** and its date. You can opt in to the task title, project name, profile and priority. These details may appear on shared calendars and lock screens. Each event has a stable identifier. Keep it private even with neutral titles.

Atlas saves a local file. Import it manually in a calendar client. Changing a deadline in Atlas does not update an imported event automatically. Some clients create duplicates on repeat imports.

## Try a selective Office review

1. In a disposable project choose **Office → Sample A**. Accept all four rows. The first acceptance binds the source to this project. Use a different test project for Sample B.
2. Open **Verify backup** (source ID `TASK-101`). Change its title and set **Due date** to tomorrow. Save. Find it under tomorrow in the weekly view (`#plan`). Follow the source link back to **Office**.
3. Choose **Compare sample A · r2**. Select only health, the title of `TASK-101` and the status of `TASK-102`. Confirm with **Accept selection**. The source title changes in the Office summary. The card keeps your own title and deadline. The previous build and proof digest remain in the summary.
4. Choose **Download receipt**. For this example in a new project the JSON shows 2 reviews, 7 accepted rows, 2 rejected rows and 1 conflict. Conflicts overlap the other counts. The receipt omits names, IDs, dates and source details. Keep the full project export private, including declined input.

[Task map preview](tests/preview-plan.png) · [Field comparison](tests/preview-diff.png) · [Office format and safeguards](docs/OFFICE.md)

## Operations

- Open **Status and sign out** in the header. Check SQLite, create a verified backup and inspect the latest success or error. Move a copy off the application disk. [Backup and restore](docs/BACKUP-RESTORE.md)
- For an approved offline import, provide the exact JSON file and an independently obtained SHA-256. Proof references consist of IDs and digests. Atlas never fetches source documents or writes back to Office.
- **Team** offers an offline cost calculator and a local runtime contract preview. Neither enables execution.
- Private Linux operators can run `python3 -B deploy/atlasctl.py preflight` from a verified release. Read [the deployment procedure](docs/PILOT.md) before installing. A fresh layout still requires separate operator rights and a dedicated private HTTPS origin.

![Technical snapshot from a fictional source](tests/preview-office.png)

## Your first handoff

**Guide** · [Evidence packets and checked replies](docs/HANDOFF.md) · [Private systemd pilot](docs/PILOT.md) · [Office file import](docs/OFFICE.md)

1. Choose **EN**. Open **Northlight Studio** and task **T-101**. The included sample records are fictional and retain their original text when switching languages.
2. Add a decision and a version. Attach a short evidence file, then cite its ID in another decision. Save a snapshot.
3. Hand the task from Astra to Claude. Edit the next step and confirm. This closes the prior assignment. A profile name does not establish a provider connection.
4. For a checked return, choose **Handoff packet**, review all decisions and select files. Ask the reviewer to fill only source and text in reply.json. Use **Packet reply** to check and accept it. A later project or task edit requires a new packet. To explicitly replace an old decision, choose it in the decision form.
5. Copy the brief or save the task ZIP. Material URLs omit query strings and fragments in these two outputs. Check paths and free text for confidential content before sharing. Paste the result back using manual import with a source, role and version. Return the same task to Astra. Inspect earlier snapshots and the timeline.
6. Review the actual result before confirming completion. Project settings control profiles, budget and pauses. The archive is reversible. A project ZIP includes full history and attachments. Keep it private.

[Task view](tests/preview-card.png) · [Narrow layout](tests/preview-phone.png) · [Project map and design](docs/ARCHITECTURE.md)

## Start with your own data

Set `ATLAS_EMPTY=1` before creating a database to skip the two examples. It never erases existing records. The default directory is `state/`. For upgrades and private work choose an owner-only directory outside the code. Use these settings on Linux.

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

| Mode | Access | Verification |
| --- | --- | --- |
| Manual | Always available offline | Browser handoff, restart, import and export |
| Loopback test | Explicit per-project test profile | Tested against a synthetic local HTTP server |
| OpenAI Responses API | Explicit server configuration, separate key per project, allowed profile, budget and one confirmed request | Transport and billing logic tested locally with a substitute. No live provider or actual billing tested |
| Other assistants and Office | Manual brief and result, user-configured links | No native session transfer, account reuse, ACP/CLI execution or Office synchronization |

There is no autonomous scheduler. A job cannot be submitted twice under the same assignment. A stop request interrupts local waiting. It cannot guarantee remote cancellation. Ambiguous results require reconciliation. Review the exact text before sending. See [provider setup and limitations](docs/PROVIDERS.md).

## Back up, upgrade, recover

**0.7.0 uses SQLite schema 3.** Install the complete release, including `project_changes.py` and the matching web files. Keep enough free space for a full copy of the database with attachments.

1. Stop the existing service. Keep the 0.6.0 release and use its `python -B storage.py backup /path/to/new-copy.sqlite3` command with the existing data environment and a new destination. Keep an independent copy off the application disk.
2. Extract 0.7.0 into a separate directory. Start with the existing `ATLAS_DATA`. If you used the default `state/`, point `ATLAS_DATA` to that original directory. Before upgrading a schema 1 or 2 database, Atlas validates it and saves a verified `schema1-*.sqlite3` or `schema2-*.sqlite3` copy in the data directory. Fresh databases start at schema 3.
3. To roll back to 0.6.0, stop 0.7.0 and use **the 0.6.0 restore command** with the pre-migration backup and an empty data directory. Start 0.6.0 against the restored copy. Keep the schema 3 database separate. Restoring an old backup with 0.7.0 upgrades the restored data to schema 3.

[Recovery procedure](docs/BACKUP-RESTORE.md) · [Private deployment and Docker](docs/DEPLOYMENT.md) · [Contributing and tests](CONTRIBUTING.md)

## Limits

One trusted owner and one writing process per database. Use a protected local filesystem. This release is not a public multi-tenant hosting platform. The UI is in English and Russian. Some validation details and historical events retain the original language. Text and selected image/PDF attachments are limited to 1 MiB each and 32 MiB per project.

[MIT](LICENSE) · [Third-party notices and design references](docs/THIRD_PARTY_NOTICES.md)
