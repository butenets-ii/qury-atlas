# Contributing to Qury Atlas

Use Python 3.11+ with the standard library, SQLite and a modern browser. A clean clone runs locally without a model or API key. Keep your development data outside the repository and use synthetic records only. See [README](README.md).

1. Describe the user journey, affected trust boundary and how you verified it.
2. Keep changes small. No external scripts, remote fonts, telemetry, bundled credentials, or provider calls in tests. Name new dependencies and their exact licenses before inclusion.
3. Preserve stable IDs, existing snapshots and append-only events. Include a migration path and an isolated restore check for schema changes.
4. Check the personal feed with `python -B tests/check_changes.py` and `python -B tests/check_browser.py --changes` (Windows with Edge). Run `python -B tests/check_office.py` and `python -B tests/check_operations.py`. For weekly review and exports run `python -B tests/check_calendar.py` and `python -B tests/check_browser.py --week`. For Office use `python -B tests/check_browser.py --operations`. For first-run and two-instance handoffs, run `python -B tests/check_browser.py --roundtrip` in Windows with Edge. For packet changes run `python -B tests/check_handoff.py`. For the local synthetic adapter suite use `python -B tests/check_storage.py`, `python -B tests/check_backup.py` and `python -B tests/check_adapter.py`. On Windows with Edge, run `python -B tests/check_browser.py`. Verify changed flows in Russian and English and include actual viewport sizes.
5. Review staged changes with `git diff --cached` and `git status --short`. New source files require an explicit addition to the allowlists in `.gitignore` and `tests/build_release.py`. Review every screenshot separately. Do not commit live project names, personal paths, private links, browser profiles, databases, PDFs from real tasks or local exports.
6. Explain any test you could not run. Follow [SECURITY.md](SECURITY.md) for vulnerability reports.

The project is distributed under the [MIT license](LICENSE). Only submit material you can license on those terms.

## Decision checks

Run `python -B tests/check_requests.py` with synthetic data. On Windows with Edge use `python -B tests/check_browser.py --requests`. Keep proposal text out of the reader view and feed. Ensure a repeated submission cannot change a recorded outcome.

## Late reply checks

Use `python -B tests/check_merge.py` and, on Windows with Edge, `python -B tests/check_browser.py --merge`. Preserve packet identity, previous decisions and project isolation. Check the receipt after a retry and the original values after undo.

## Project transfer

Run `python -B tests/check_transfer.py` and, on Windows with Edge, `python -B tests/check_browser.py --transfer`. Use synthetic projects and independent data directories. Confirm stale previews, invalid references, duplicate imports and local edits cannot overwrite destination data. Never attach a private transfer archive to a public issue.

## Recovery rehearsal

Use `python -B tests/check_recovery.py` and on Windows with Edge `python -B tests/check_browser.py --recovery`. Test with disposable data only. Check that the original database checksum and backup are unchanged, project boundaries survive and retries cannot replace an occupied folder. Never publish backups, receipts, private operations logs or working reports.


On Windows with Edge, run `python -B tests/check_browser.py --permits` for the test queue, owner preview and cancellation. Use disposable data.

## Generation and read-only Office review

Use synthetic inputs only. Run `python -B tests/check_generation.py` for the [generation contract](docs/GENERATION.md) and `python -B tests/check_office_read.py` for the Office queue. On a manual task, compare the working result before and after a synthetic check. Try cancellation separately. For Office, filter the changes and verify only confirmed selections affect local records. Keep addresses, secrets and real source data out of fixtures.
