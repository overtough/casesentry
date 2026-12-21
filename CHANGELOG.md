# Changelog

All notable builds are recorded here. Format follows Keep a Changelog; versions use SemVer.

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
