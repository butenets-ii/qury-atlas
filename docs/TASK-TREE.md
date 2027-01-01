# Release tree · 0.7.0

- Workspace
  - Favorites, archive, search, filters, dependency queue and cross-project overview
  - Per-project profile policy, cost limits and pause controls
- [What's changed](CHANGES.md) · `#changes`
  - Unread counts across granted projects and [one open project](../tests/preview-changes.png)
  - Dates, priorities, blockers, dependencies, assignments, statuses and decision freshness
  - Attachment and Office activity without message bodies, decision text or file names
  - Read-only browsing and filtering, explicit acknowledgement of up to 50 oldest unread entries
  - Independent owner and reader markers per project, persisted across restarts
- [Weekly view](../tests/preview-week.png) · `#plan`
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
- Execution
  - Offline-first manual assignment and private provider readiness calculator
  - Loopback test and opt-in HTTPS adapter
  - Reservation, single submission, pause, cancellation and settlement
- Operations
  - Verified backups, automatic pre-migration copies for schema 1 or 2, schema 3 read markers
  - Operations history and Linux preflight
  - [Office comparison](../tests/preview-diff.png) with independent choices, stable IDs and proof digests
  - Retained missing cards, explicit rejection, private input audit and counts-only receipt
  - One-click Windows launch and headless Python CLI
  - [Private manual pilot](PILOT.md), Docker deployment template, recovery and clean release packaging

## Synthetic example

```text
Northlight Studio   P-STUDIO
  T-101  Exhibition route
    T-102  Exhibit labels, depends on T-101
Field Notes         P-FIELD
  T-201  Journal format, blocked
  T-202  Weekly planner, depends on T-201
```

A parent controls nesting. A dependency controls readiness. The weekly view links to both. Move the deadline of T-101 to tomorrow to find it under that day. Until T-101 is complete, its dependent T-102 has an unfinished prerequisite. Open **What's changed** for the studio and find the date change. Mark the unfiltered batch as read. The journal retains the edit and the second project keeps its own count.
