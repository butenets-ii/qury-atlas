# Release tree · 0.5.0

- Workspace
  - Favorites, archive, search, filters, dependency queue and cross-project overview
  - Per-project profile policy, cost limits and pause controls
- [Task map](../tests/preview-plan.png) · `#plan`
  - Device calendar, overdue, today through day six and undated work
  - Project, profile and status filters, version checks and related-card links
- Task
  - Optional due date, history, decisions with evidence, file metadata, manual result import
  - Snapshot, handoff, stale-write protection and explicit acceptance
  - Brief ZIP, [evidence packet and verified re-import](HANDOFF.md), full project export
- Execution
  - Offline-first manual assignment and private provider readiness calculator
  - Loopback test and opt-in HTTPS adapter
  - Reservation, single submission, pause, cancellation and settlement
- Operations
  - Verified backups, operations history and Linux preflight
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

A parent controls nesting. A dependency controls readiness. The map links to both and flags a decision recorded against a different version.
