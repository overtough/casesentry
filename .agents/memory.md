# NEST 3.0 — CaseSentry Memory

_Updated: 2026-12-21 · Turn 4_

## Goal
Win **NEST 3.0 PS 01 — Detect hidden quality issues in safety case data** with **CaseSentry**, an evidence-backed pre-finalisation QA copilot for pharmacovigilance safety cases. Current phase: pre-registration foundation.

## Context
- User strengths to reuse: Evidence Extraction (RAG + evidence reports), NeuraX (winner; evidence trails/confidence), DrDoS (leak-free evaluation), MemoryVerse (noisy retrieval), amalga1gam (ML ensembles), Ship Context (explainable verdicts).
- PS 01 is primary; PS 04 is an optional hedge. Full brief, data and resources are locked until NEST team registration; current work uses the public PS line plus synthetic fixtures only.

## Current State
- NEST workspace initialized as a git repo. Rules synthesized from NeuraX, ama1gam, Tangerine, q2-drdos, MemoryVerse, ACM and Evidence Extraction `.agents` rules.
- Deterministic layer in `casesentry/engine.py` — rule codes:
  `MISSING_FIELD`, `INVALID_DATE`, `IMPLAUSIBLE_AGE`, `PRODUCT_DATE_ORDER`, `EVENT_DATE_ORDER`, `ONSET_AFTER_RECEIPT`, `SERIOUS_WITHOUT_CRITERIA`, `CRITERIA_WITHOUT_SERIOUS`, `FATAL_OUTCOME_NOT_SERIOUS`, `DEATH_CRITERION_MISSING`, `RESOLVED_WITHOUT_RESOLUTION_DATE`, `NARRATIVE_HOSPITALIZATION_UNRECORDED` (0.6), `NARRATIVE_DEATH_UNRECORDED` (0.6).
- Every finding carries code, target, severity, category, message, confidence and non-empty evidence. Narrative cues are low-confidence verification prompts with exact quote offsets; negated mentions are skipped.
- `casesentry/synthetic.py`: 26 seeded synthetic cases (8 clean + 18 variants) with expected findings. `casesentry/evaluate.py`: exact-match synthetic evaluation.
- Reviewer UI + JSON API in `casesentry/web.py` + `casesentry/static/index.html`; run `make demo` at `http://127.0.0.1:8000`. Case queue/filters, narrative evidence highlighting, findings accept/dismiss/reopen, audit log, review-report export. Synthetic fixtures + deterministic layer only; review state is in-memory.
- DevOps build cycle in place: `Makefile` (`make setup`, `test`, `eval`, `demo`, `check`), `.githooks/pre-commit` enabled (`core.hooksPath=.githooks`), GitHub Actions `.github/workflows/ci.yml`, `pyproject.toml` / `__version__` = 0.3.0, `CHANGELOG.md`, tags `v0.1.0` (foundation), `v0.2.0` (DevOps build), `v0.3.0` (reviewer UI).
- Verified:
  - `make check` → 14 tests (7 engine + 7 web), OK; synthetic eval summary OK; inline JS syntax `node --check` OK.
  - `python3 -m casesentry.evaluate` → 26 cases; expected 16, predicted 16; TP 16, FP 0, FN 0; precision/recall/F1 1.0. **This is only a synthetic rule-plumbing check, not real-world performance.**
  - `make setup && make check` → 7 tests OK + synthetic eval summary OK with pre-commit hook enabled; CI YAML syntax parsed OK.

## Decisions
- PS 01 primary; PS 04 optional hedge only if team bandwidth allows.
- Python standard library only for the deterministic core; no third-party deps yet.
- Every finding requires evidence; narrative heuristics stay conservative; never auto-correct or auto-submit — human reviewer decides.
- Rules live in `.agents/rules/rules.md`; this memory is a concise living state doc, updated in place every turn; natural commit each turn.
- **Every new build MUST be a commit** (code + tests + docs together); follow DevOps cycle: plan → change → `make check` → record CHANGELOG/version → commit → tag `vX.Y.Z` → CI. `main` stays green; rollback via `git revert` or previous tag.
- Docs format: keep rules + memory as Markdown in `.agents/`; README is human onboarding only; YAML only for small machine-readable frontmatter/config, not prose.
- Reviewer UI is a zero-dependency stdlib server + single HTML file (no build step); review state/audit log stay in memory for the synthetic demo; never use real patient data.

## Next Steps
1. Ask user to register for NEST 3.0 and share/unlock PS 01 full brief + data schema; align rule taxonomy and fixtures to it.
2. Draft the 5-slide PS 01 abstract (approach/methodology, model/training/eval, results/visualisations, challenges/next steps), using only verified synthetic numbers with clear labels.
3. Add LLM semantic review layer with quote verification, structured-output validation and abstention; evaluate on held-out semantic contradiction cases.
4. After brief unlock: held-out defect benchmark + PDF/DOCX QA report export if required.
5. Push to a GitHub remote to activate the committed Actions CI workflow (no remote configured yet).

## Open Questions / Blockers
- Full brief/data locked behind NEST registration (user/team action required).
- NEST team + faculty mentor for Build stage not confirmed yet.
