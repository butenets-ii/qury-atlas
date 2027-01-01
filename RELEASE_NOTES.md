# Qury Atlas 0.3.0

Carry a task between reviewers with its evidence and a verifiable return path.

- Mark a prior decision as cancelled and cite the replacement source.
- Create a handoff ZIP with selected files, a checksum manifest and a reply template. Inspect the frozen report or download it again.
- Review replies before accepting them. Stale or conflicting answers leave the card unchanged. Identical retries do not duplicate results.
- See which assignment is active and where Atlas runs. The optional private Linux pilot binds to loopback and blocks provider calls.

Download **Qury-Atlas-0.3.0.zip**, extract into a new directory and use Python 3.11+. Start with `Start-Atlas.cmd` on Windows or `python3 -B atlas.py --open` on Linux. Save a database backup and keep the old release before upgrading. Restore into a fresh data directory for rollback. See README and docs/PILOT.md.

**Русский** · Передавайте задачу с выбранными документами и историей отменённых решений. Ответ по пакету проходит предварительную сверку. Повторный импорт не создаёт дубликат. Перед обновлением сохраните старый код и копию БД. Запуск и восстановление описаны в README.ru.md.

No hosted service, model access, credentials or Office synchronization are included. The systemd template requires a dedicated trusted private HTTPS hostname and operator review. The default workflow is manual.
