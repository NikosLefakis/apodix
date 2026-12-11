# Changelog

## 0.1.1 — 2026-12-11

Released to PyPI on 2026-12-11.

- **Fixed:** a project with criteria but no tests yet stopped with `pytest ran no tests`. It now reports every criterion as missing (exit code 1). A pytest that cannot run still stops with an error.
- `skills/apodix/SKILL.md`: an agent skill for the check-fix-recheck loop and the rules an agent must not bend.

## 0.1.0 — 2026-12-09

First version meant for other people. Compared with the 0.0.1 prototype:

- **Fixed:** a change whose tests timed out, or could not start, counted as "caught", so a slow or overloaded
  machine could prove anything. It is now reported as not tested, and never counted as caught.
- **Criteria lock:** `apodix lock` records the criteria in `criteria.lock`. `verify` answers "Not done yet" when a
  criterion was reworded, added, dropped or narrowed with `[in: ...]`.
- **Assertion or crash:** each caught change is labelled. A criterion needs at least 15% of the weight caught by a
  failed assertion, on top of the 60% bar (measured in `docs/RESEARCH.md`).
- The report shows which functions an `[in: ...]` limited the check to.
- Test counts are read from pytest's last summary line only. Heavy folders (`node_modules`, `dist`, `build`, caches)
  are left out of the working copies.
- `apodix init` creates a starter `criteria.md` and prints the next steps.
- **GitHub Action** (`action.yml`) that posts and updates one pull request comment.
- MCP server: `verify_done` and `suggest_tests` over stdio. Pings are answered during long checks.
- The `verify_done` description tells agents to check a hint before adding `[in: ...]` and never to reword, drop or narrow a criterion.
- README rewritten for the current state, with a Greek translation (`README.el.md`).
- Package metadata for PyPI, `server.json` for the MCP Registry, release workflow with PyPI trusted publishing.
- Known limits are unchanged: Python and pytest only, the 60% bar is not calibrated beyond 12 criteria, and a check
  takes seconds to minutes.
