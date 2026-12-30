# Changelog

All notable builds are recorded here. Format follows Keep a Changelog; versions use SemVer.

## [0.8.0] - 2026-12-31

### Added
- Deterministic timeline and label-version checks in `casesentry/engine.py` (now 20 rule codes):
  - `ONSET_BEFORE_PRODUCT_START` — case event onset before the earliest conflicting suspect-product start date; confidence 0.7 verification cue with onset + product start evidence.
  - `LABEL_VERSION_STALE` — case product cites an older `label_version` than the latest `label_versions` entry for that product; evidence carries product label version + latest version/effective date.
- Synthetic baseline now includes per-product `label_version` and per-case `label_versions`; two new violation fixtures (`onset-before-suspect-product`, `label-version-stale`), 1 new engine test with two-sided evidence assertions.
- Reviewer product table shows label version; evidence paths render inline.

### Changed
- Version 0.8.0; README coverage/roadmap, tests/synthetic counts and official-template abstract refreshed: `make check` -> 33 tests OK; core eval 35 synthetic cases / 23 expected / TP 23 FP 0 FN 0; scripted semantic replay unchanged 10/10 + 8 rejected (gates only); live gpt-5.4 synthetic result unchanged 10/10. Deterministic abstract notes/banner dated 31 Dec 2026.

### Notes
- Synthetic fixtures only; timeline rule is a low-confidence verification prompt, not a clinical determination. Full retrieval, comparable cases, label-expectedness beyond version staleness, broader unusual-pattern signals, official-data/held-out evaluation and safety-DB benchmark remain pending; live gpt-5.4 result remains a 10-case synthetic development run (not official/held-out).

## [0.7.0] - 2026-12-25

### Added
- `--live` mode for `casesentry/semantic_eval.py` (`make eval-live`): runs the 10 synthetic semantic cases against an OpenAI-compatible endpoint and reports model, elapsed time and token usage; `OpenAICompatibleProvider` accumulates observed API token usage. `make check` and CI remain offline/scripted (no network or credits spent).
- Generic prompt rule 4: for `SEMANTIC_CONTRADICTION`, target the field whose current value directly conflicts, never a value that already agrees; abstain if ambiguous. Tests cover supplied-provider evaluation, token usage capture and the prompt rule (32 unit tests).
- Sanitized live-eval report: `docs/live_semantic_eval_2026-12-25.json`.
- **Measured live semantic eval (synthetic only):** OpenAI API `gpt-5.4`, 10/10 synthetic semantic cases (TP 10, FP 0, FN 0, P/R/F1 1.00), 2 duplicate proposals rejected, no case errors; 17.741 s, 12,585 input + 886 output = 13,471 tokens, estimated **$0.044753** at published standard rates.
- **Model selection evidence:** `gpt-5.4-mini` (lower cost) scored 9/10 (P/R/F1 0.90) on both runs (17 Dec 2026 dev set) due to one two-event target-attribution mismatch on SYN-005-semantic-outcome; `gpt-5.4` resolved that target on a one-case check and the full 10-case run scored 10/10. Estimated total development spend (smoke + mini dev runs + final run): **$0.076139** of the $1.39 API credit.

### Changed
- Version 0.7.0; README documents `make eval-live`, synthetic-only caveats and model/cost selection; official-template abstract refreshed (results: 32 tests, 21/21 synthetic findings, 33 cases; live gpt-5.4 10/10 on 10 synthetic semantic cases).

### Notes
- Live evaluation is a **10-case synthetic development set**, not official/held-out data and not clinical/regulatory or safety-DB performance evidence. API credentials live only in ignored local `.env` (mode 600), never printed or committed; no credentials or raw API auth data in the report. Subsequent official-data/live held-out evaluation remains pending registration/access.

## [0.6.0] - 2026-12-23

### Added
- Source-document, follow-up and version-order deterministic checks in `casesentry/engine.py`:
  - `DOCUMENT_HOSPITALIZATION_UNRECORDED` / `DOCUMENT_DEATH_UNRECORDED` — latest-version supporting documents with unnegated cues but no structured record; superseded versions ignored; exact quote offsets + `document_id`, `version`, `location` evidence.
  - `DOCUMENT_VERSION_ORDER`, `VERSION_DATE_ORDER` — higher document revision or case version dated before the preceding one, with path/value evidence on both entries.
  - `FOLLOWUP_BEFORE_INITIAL_RECEIPT` — follow-up received before case receipt, with both dates as evidence.
- `Evidence` optional metadata (`document_id`, `version`, `location`); reviewer UI shows it alongside document-backed evidence.
- Synthetic fixtures: versioned source documents/follow-ups/case versions on the clean baseline, five new violation variants and two clean negative variants (superseded/negated document cues); four new engine tests.

### Changed
- Version 0.6.0; official-template abstract deck regenerated with current results (31 tests, 21/21 synthetic findings, 33 cases) and honest remaining gaps; README coverage/roadmap and counts updated. `make check` -> 31 tests OK; core eval 33 synthetic cases / 21 expected / TP 21 FP 0 FN 0; semantic scripted replay unchanged (10/10, 8 rejected).

### Notes
- All figures remain synthetic fixtures/scripted replay only. Full source-doc/follow-up/version retrieval, label versions, comparable cases, timeline/unusual-pattern signals, read-only sidecar benchmark and live LLM/official-data evaluation remain pending; no official-data, live-LLM or safety-DB performance claims.

## [0.5.0] - 2026-12-23

### Added
- Official NEST 3.0 abstract-template deliverables: `deliverables/NEST3_AbstractSubmission_PS01_CaseSentry.pptx` (7 slides: title + five content slides + THANK YOU; 3,536,670 bytes) and `.pdf` (7 pages; 1,301,563 bytes). Preserves Novartis/H2S branding, logos, right gradient strip and thank-you slide; notes on all five content slides.
- Title fields filled as draft assumptions: Team Name CaseSentry; Team Leader Anurag Krishna Vennela; Problem Statement No. 01; Problem Statement Name "Detect hidden quality issues in safety case data".
- Content slides updated to official brief: problem/thesis (~10% post-lock baseline → every case pre-lock target); read-only hybrid approach; model choice/setup + evaluation protocol; synthetic/scripted results + rejection chart; hard constraints & next steps.

### Changed
- `scripts/build_abstract_deck.py` rewritten to read the user-provided official template (`--template`) and fill it, rather than building a custom deck; the template file itself is not committed.
- Retired the old custom `deliverables/PS01_CaseSentry_5Slide_Abstract.*` deck; README/rules/memory updated to point to the official-template submission.

### Notes
- No runtime code/performance changes. All figures are synthetic fixtures/scripted replay verified 22 Dec 2026; no official-data, live-LLM or safety-DB performance claims. Team name/leader and faculty mentor remain draft assumptions pending registration confirmation.

## [0.4.2] - 2026-12-23

### Added
- `docs/ps01_brief.md` — distilled official NEST 3.0 PS 01 briefing (shared 23 Dec 2026) with CaseSentry implications and pending gaps.

### Changed
- Project rules/scope aligned to the official brief: ~10% post-lock quality-review baseline; every-case pre-lock target across structured fields, narrative, timelines, supporting documents, follow-ups, version history, label versions and comparable cases; traceable evidence + uncertainty; human decision-maker; no reduction in safety-database speed, availability or response times.
- Abstract deck regenerated as draft v0.2: official framing, 100% pre-lock coverage target, eight evidence dimensions, performance boundary, built-vs-pending gaps, and pre-build roadmap. Speaker notes updated; team/faculty mentor placeholders remain.

### Notes
- No runtime code or performance changes. All figures remain synthetic fixtures/scripted replay verified 22 Dec 2026 — not official-data, live-LLM, or safety-DB performance results. Official dataset/schema, registration/team details and LLM credentials remain pending.

## [0.4.1] - 2026-12-22

### Added
- PS 01 five-slide abstract deck draft (PPTX + PDF) covering problem & thesis, approach & methodology, model choice/setup & evaluation protocol, verified synthetic/scripted results & visualisation, and challenges/next steps; includes speaker notes.
- Reproducible deck generator in `scripts/build_abstract_deck.py` (requires python-pptx).

### Notes
- Draft only: numbers are labelled synthetic fixtures/scripted replay; not live-LLM or real-world accuracy. Team/faculty mentor details and official PS 01 brief/data pending NEST registration.

## [0.4.0] - 2026-12-22

### Added
- Optional LLM semantic review layer (`casesentry/semantic.py`): strict JSON proposal validation, exact narrative-quote re-grounding with offsets, structured field-path resolution, code/target/severity/confidence gates, dedupe, rejection audit and abstention. Provider failures never crash case review.
- Minimal `OpenAICompatibleProvider` for any `/chat/completions` endpoint, configured via `CASESENTRY_LLM_BASE_URL`, `CASESENTRY_LLM_MODEL`, `CASESENTRY_LLM_API_KEY`, `CASESENTRY_LLM_TIMEOUT_S`.
- Synthetic narrative-only contradiction fixtures and scripted replay provider (`semantic_synthetic.py`), replay evaluation CLI (`semantic_eval.py`), and unit tests.
- Reviewer UI/API now runs semantic review when configured and reports semantic errors in the exported report.

### Changed
- `make eval` runs both deterministic synthetic evaluation and scripted semantic replay evaluation; pre-commit hook runs `make check`.

### Notes
- Scripted replay verifies validation/grounding gates only, not live LLM detection accuracy; real evaluation still needs configured credentials and the official brief.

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
