# Release tree · 1.4.0

- [Start here](START.md) · standalone release for local use
  - An empty database by default, one **Create project and task** form, **Load example** only while empty
  - [Welcome screen](welcome.png) and [assignment on a narrow screen](assignment-mobile.png)
- One private assignment between two installations
  - A keeps the primary card and creates a **Handoff packet**
  - B checks the ZIP in memory through **Open assignment** (up to 10 MiB). Review the decisions and files
  - Source and text, optional next step and due date, **Download reply** without a local project or JSON editing
  - A opens **Packet reply** for review. Whole-project transfer is separate. No automatic synchronization
- Workspace
  - Favorites, archive, search, filters, dependency queue and cross-project overview
  - Per-project profile policy, cost limits and pause controls
  - Project transfer and automated test restore support up to 500 tasks per project, including archived tasks. Excess tasks are never automatically deleted.
- [Test restore](RECOVERY.md)
  - Owner selects a backup created through **Atlas status**
  - Private temporary copy without a listener, provider connections or writes to the live database
  - SHA-256, SQLite, task links, assignments, history, decisions, attachments and counts for both databases
  - Repeat the rehearsal after a live change. Confirm **Prepare rollback** separately to recheck and create a paused copy at `ATLAS_DATA/rollback-ready/atlas.sqlite3`
  - Offline check for a trusted file with `python -B recovery.py check FILE --sha256 HEX`
  - [Desktop](recovery.png) and [narrow layout](recovery-mobile.png)
- [Transfer one project](TRANSFER.md)
  - Source overview and consent before creating a private ZIP with free text and attachments
  - SHA-256 comparison and destination preview, project-scoped identifiers and conflict checks
  - New projects only, replay detection, pre-import backup and atomic insertion with execution paused
  - Restore the previous workspace separately to roll back
  - [Desktop](transfer.png) and [narrow layout](transfer-mobile.png)
- [Packet reply review](MERGE.md)
  - Compare the original snapshot, returned result and suggested edits with the current card
  - Keep, accept or defer each row separately, with explicit consent for conflicting replacements
  - Reopen deferred work from the card, task map, requests queue or changes feed
  - Exact replay protection, undo of the last merge only in unchanged context
  - [Desktop](merge.png) and [narrow layout](merge-mobile.png)
- [Owner decisions](REQUESTS.md) · `#requests`
  - Search, project and status filters, links to the original task
  - Manual entry or offline JSON form for the assigned performer
  - Question, reasons, tradeoffs, alternatives, scoped action, evidence and optional independent work
  - One choice, rejection, clarification, revision or withdrawal with history on the same card
  - Context checks, stale answers and repeat protection across restarts
  - [Desktop](requests.png) and [narrow layout](requests-mobile.png)
- [What's changed](CHANGES.md) · `#changes`
  - Unread counts across granted projects and [one open project](../tests/preview-changes.png)
  - Dates, priorities, blockers, dependencies, assignments, statuses and decision freshness
  - Request, attachment and Office activity without message bodies, decision text or file names
  - Read-only browsing and filtering, explicit acknowledgement of up to 50 oldest unread entries
  - Independent owner and reader markers per project, persisted across restarts
- [Weekly view](../tests/preview-week.png) · `#plan`
  - Work awaiting an owner decision and steps that can continue independently
  - Local suggestions for deadlines, decisions, tasks without known blockers and dependencies holding up work
  - Today and the next six days, week navigation, individual days and grouping by project
  - Overdue and undated tasks, blockers including unfinished prerequisites
  - Project, profile, priority and status filters, tasks under review and separate decision-version checks
  - Quick edits for deadline and priority, with schedule history and assignment history in the same panel
- [Local calendar export](CALENDAR.md)
  - Select 1–100 active dated tasks from the filtered results in a single project
  - [Preview](../tests/preview-calendar.png), inspect optional fields and confirm the ICS download
  - All-day dates and neutral labels by default, stable UUIDs and event sequences
- Task
  - Optional date, high/normal/low priority, decisions with evidence, file metadata, manual result import
  - Snapshot, handoff, stale-write protection and explicit acceptance
  - Brief ZIP, [evidence packet and verified re-import](HANDOFF.md), full project export
- [Local model](LOCAL-MODEL.md) · `atlas-action-v1` on a manual task, no network or API cost
  - Review `facts`, `summary` and `next`, approve once and allow five seconds to cancel
  - Quote one line with its source field or abstain. Keep text and a snapshot in task history
  - Separate project limit of 0–1,000 successful requests. Project transfer omits this limit
  - Blocked under `--pilot` or `ATLAS_DISABLE_LOCAL=1`
- [Test runners](RUNS.md) · owner only, disabled by default and unavailable in `--pilot`
  - Allowed task profile and local checks, one project limit of 0–10,000 practice units
  - Context check (1 unit) and Handoff check (2 units) in server memory without networking
  - Exact preview for 90 seconds, explicit one-time approval, 20 seconds to cancel
  - A used assignment requires a handoff even after cancellation or restart
- [Generation](GENERATION.md#english) · offline contract check or optional local Qwen via the Windows launcher
  - One owner approval per manual assignment, five seconds before dispatch, source and response in history
- Execution
  - [1.4 scope and future work](ROADMAP.md) · live model acceptance and Office connections require separate validation
  - Offline-first manual assignment and private provider readiness calculator
  - Loopback test and opt-in HTTPS adapter
  - Reservation, single submission, pause, cancellation and settlement
- Operations
  - Verified backups, automatic pre-migration copies for schema 1 or 2, schema 3 read markers
  - Operations history and Linux preflight
  - [Office comparison](../tests/preview-diff.png) with independent choices, stable IDs and proof digests
  - Retained missing cards, explicit rejection, private input audit and counts-only receipt
  - [Synthetic Office review](../tests/check_office_read.py) · two projects, A r1 → r2 → r3 and B r1 → r2. Check preview, manual edits and replay
  - Read-only configuration without addresses or secrets. Filter the [Office queue](OFFICE.md) and confirm local changes without writing back
  - Windows and Linux desktop launch, [headless Linux](START.md) with `--serve` and `--issue` on the same machine
  - [Private manual pilot](PILOT.md), Docker deployment template, recovery and clean release packaging

## Synthetic example

Choose **Load example** on an empty installation. You can also request examples before database creation with `ATLAS_SAMPLE=en`, `ATLAS_SAMPLE=ru` or `ATLAS_EMPTY=0`. `ATLAS_EMPTY=1` forces an empty start.

```text
Northlight Studio   P-STUDIO
  T-101  Exhibition route
    T-102  Exhibit labels, depends on T-101
Field Notes         P-FIELD
  T-201  Journal format, blocked
  T-202  Weekly planner, depends on T-201
```

A parent controls nesting. A dependency controls readiness. The weekly view links to both. Move the deadline of T-101 to tomorrow to find it under that day. Until T-101 is complete, its dependent T-102 has an unfinished prerequisite. Open **What's changed** for the studio and find the date change. Mark the unfiltered batch as read. The journal retains the edit and the second project keeps its own count.

On the same T-101 card, choose **Request decision**. Compare two entrances for a single exhibition rehearsal. Leave label proofreading as an independent step. Review the request in `#requests`, ask for clarification and check the task history. A later change to the card requires fresh review. The example never calls a provider.

For a separate test on T-101, create a **Handoff packet**. Edit the next step on the card. In a second Atlas choose **Open assignment**, suggest a different next step and select **Download reply**. In the primary Atlas choose **Packet reply**. Compare the three values, keep your local next step and defer the result. Reopen the review from the task map.

For a transfer trial, choose **Transfer project** in Northlight Studio. Review the contents, confirm and take the private ZIP to a separate empty workspace. Choose **Import project** on its home page, compare the SHA-256 and inspect the preview. After confirmation, check that the studio is paused, T-102 still depends on T-101 and Field Notes stayed behind. A repeat must leave one copy of the studio.

For a recovery rehearsal, create a backup through **Atlas status**. Add one more test task after the backup. Choose **Test restore** and compare the task totals. The current count should exceed the backup count by one. If you choose **Prepare rollback**, the separate paused database should contain the earlier state. The live task must remain visible.
