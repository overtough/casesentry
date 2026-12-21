# Changelog

All notable builds are recorded here. Format follows Keep a Changelog; versions use SemVer.

## [0.3.0] - 2026-12-21

### Added
- Local reviewer UI (`make demo` / `python3 -m casesentry.web`) with case queue, filters, narrative evidence highlighting, findings cards and accept/dismiss/reopen actions.
- JSON API (`/api/cases`, `/api/cases/<id>`, `/api/cases/<id>/actions`, `/api/report`) with in-memory review state and audit log.
- Store and HTTP API tests in `tests/test_web.py`.

### Notes
- UI runs on synthetic fixtures only; findings shown are the deterministic layer, not the planned LLM semantic layer.

## [0.2.0] - 2026-12-21

### Added
- DevOps build cycle: `Makefile`, local pre-commit hook (`.githooks/pre-commit`), GitHub Actions CI (`.github/workflows/ci.yml`), `CHANGELOG.md`, and project version metadata.
- `--summary` output for synthetic evaluation.

### Changed
- Project rules now require every new build to be committed and to follow the plan -> change -> verify -> record -> commit -> tag -> CI cycle.

## [0.1.0] - 2026-12-21

### Added
- CaseSentry deterministic QC engine for safety cases.
- Seeded synthetic fixtures + exact-match evaluation.
- Unit tests, project rules, and living memory.
