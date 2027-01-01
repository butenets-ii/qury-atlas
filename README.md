<img src="web/mark.svg" width="52" alt="Qury Atlas mark">

# Qury Atlas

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

## Operations and Office in 0.4.0

- Open **Status and sign out** in the header. Check SQLite, create a verified backup and inspect the latest success or error. Move a copy off the application disk. [Backup and restore](docs/BACKUP-RESTORE.md)
- In a disposable project open **Office**. Preview sample A and confirm. Use another project for B. The same source task ID maps to independent cards. To import your own approved metadata, supply an exact JSON file and an independently obtained SHA-256. Evidence references are IDs and digests. No live connection, source documents or business records. [Packet specification](docs/OFFICE.md)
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

Set `ATLAS_EMPTY=1` before creating a database to skip the two examples. It never erases existing records. The default directory is `state/`. For upgrades and private work choose an owner-only directory outside the code. Example for Linux:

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

Version 0.4.0 retains SQLite schema 2 from 0.2.0 and 0.3.0. New event types and reply checks require the updated code. Roll back using both the old release and its pre-update database copy.

Use `python -B storage.py backup /path/to/new-copy.sqlite3` with a new destination. This covers the database and file contents. The archive for a chat is not a backup. Before upgrading, stop Atlas, preserve the previous code and make a backup. Start the new release with the same `ATLAS_DATA`. Schema 1 is migrated on first start and a pre-migration copy retained. Restore only into a fresh, empty directory. Never downgrade a live database in place.

[Recovery procedure](docs/BACKUP-RESTORE.md) · [Private deployment and Docker](docs/DEPLOYMENT.md) · [Contributing and tests](CONTRIBUTING.md)

## Limits

One trusted owner and one writing process per database. Use a protected local filesystem. This release is not a public multi-tenant hosting platform. The UI is in English and Russian. Some validation details and historical events retain the original language. Text and selected image/PDF attachments are limited to 1 MiB each and 32 MiB per project.

[MIT](LICENSE) · [Third-party notices and design references](docs/THIRD_PARTY_NOTICES.md)
