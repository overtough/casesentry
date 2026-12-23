# NEST 3.0 — CaseSentry Memory

_Updated: 2026-12-23 · Turn 14_

## Goal
Win **NEST 3.0 PS 01 — Detect hidden quality issues in safety case data** with **CaseSentry**, an evidence-backed pre-finalisation QA copilot for pharmacovigilance safety cases. Current phase: official-brief + official-template aligned; pre-registration prototype + official-template abstract deck.

## Context
- User strengths to reuse: Evidence Extraction (RAG + evidence reports), NeuraX (winner; evidence trails/confidence), DrDoS (leak-free evaluation), MemoryVerse (noisy retrieval), amalga1gam (ML ensembles), Ship Context (explainable verdicts).
- PS 01 is primary; PS 04 is an optional hedge. **Official PS 01 briefing slides shared 23 Dec 2026** (distilled in `docs/ps01_brief.md`): today's quality review runs **after lock on ~10% of cases**; errors found lead to a new version, while most cases get no second reading against their source.
- **Official MUSTs:** apply to **every case**; surface issues **while case is open**; show **traceable evidence + uncertainty**; keep **qualified human judgment as decision-maker**; **no reduction in safety database speed, availability or response times**. Evidence dimensions: structured fields, narrative, timelines, supporting documents, follow-ups, version history, label versions, comparable cases; issues = conflicting info, unusual patterns, inconsistencies.
- Deadlines from NEST page: registration closes 24 Jan 2027; separate 5-slide abstract per chosen PS by 24 Jan (extension to 31 Jan for teams registered by 24 Jan); build sprint 15 Feb–14 Mar 2027.
- Official abstract template provided by user: `~/Downloads/NEST3_AbstractSubmission_PS[number]_[TeamName].pptx` (7 slides = title + 5 content + thank-you; 10×5.625 in; Novartis/H2S logos, right gradient strip; read-only/not committed).

## Current State
- `.agents/` files were restored to Git tracking after an unintended untracking removed them from the remote; `.gitignore` still contains `.agents/` but tracked files remain tracked. Never untrack existing tracked files on an ignore-only request without explicit approval.
- Structure confirmed: `.agents/memory.md` + `.agents/rules/rules.md` (rules folder); root `AGENTS.md` points agents to both. Memory updated in place every turn.
- NEST workspace is a git repo. Rules synthesized from NeuraX, ama1gam, Tangerine, q2-drdos, MemoryVerse, ACM and Evidence Extraction `.agents` rules.
- Deterministic layer in `casesentry/engine.py` — rule codes:
  `MISSING_FIELD`, `INVALID_DATE`, `IMPLAUSIBLE_AGE`, `PRODUCT_DATE_ORDER`, `EVENT_DATE_ORDER`, `ONSET_AFTER_RECEIPT`, `SERIOUS_WITHOUT_CRITERIA`, `CRITERIA_WITHOUT_SERIOUS`, `FATAL_OUTCOME_NOT_SERIOUS`, `DEATH_CRITERION_MISSING`, `RESOLVED_WITHOUT_RESOLUTION_DATE`, `NARRATIVE_HOSPITALIZATION_UNRECORDED` (0.6), `NARRATIVE_DEATH_UNRECORDED` (0.6).
- Every finding carries code, target, severity, category, message, confidence and non-empty evidence; narrative cues are low-confidence verification prompts with exact quote offsets; negated mentions skipped.
- Synthetic core fixtures: `synthetic.py` (26 cases: 8 clean + 18 variants), `evaluate.py` exact-match evaluation.
- Optional LLM semantic layer in `semantic.py`: OpenAI-compatible `/chat/completions` provider configured only via env (`CASESENTRY_LLM_BASE_URL`, `CASESENTRY_LLM_MODEL`, `CASESENTRY_LLM_API_KEY`, `CASESENTRY_LLM_TIMEOUT_S`); strict JSON `findings` validation (allowed code/target/severity, confidence >= 0.7, max 12), exact narrative quote re-grounding with offsets, structured field-path resolution, dedupe, rejection audit; provider/JSON failures captured without crashing case review. No auto-correction.
- Semantic fixtures: `semantic_synthetic.py` (10 narrative-only hidden-contradiction cases; 10 gold findings) + scripted test-double provider with 8 adversarial invalid proposals; `semantic_eval.py` replay evaluation. Replay validates gates/grounding only, not live LLM accuracy.
- Reviewer UI + JSON API (`web.py` + `static/index.html`): `make demo` at `http://127.0.0.1:8000`; case queue/filters, narrative evidence highlighting, findings accept/dismiss/reopen, audit log, review-report export. Runs semantic layer when configured; reports `semantic_review` + errors in export; in-memory synthetic demo state only.
- **Outbound clarification email (2026-12-23 19:07:24 IST):** from `anuragkrishnavennela@gmail.com` to `support+NEST3@hack2skill.com`, subject "Follow-up: NEST 3.0 abstract slide count (template 7 slides vs 5-slide guideline)" — asks whether the 5-slide limit means the five content slides in the official 7-slide template (title + 5 content + thank-you) or a total of 5 incl. title/thank-you. Verified in Work / Sent Mail; raw subject header PASS; question wording exact. An earlier 19:02:47 message landed with a blank subject / lightly auto-edited wording; the 19:07 follow-up is the clean request. **Awaiting reply.**
- **Official-brief gap:** current prototype covers structured fields + narrative deterministic/semantic checks only. It does NOT yet implement source documents, follow-ups, version history, label versions, comparable cases, timeline/unusual-pattern signals, or the safety-DB read-only sidecar performance benchmark.
- **Official-template abstract deck (draft):** `deliverables/NEST3_AbstractSubmission_PS01_CaseSentry.pptx` (7 slides, 3,536,670 bytes) + `.pdf` (7 pages, 1,301,563 bytes) — preserves Novartis/H2S branding/logos/right gradient strip/thank-you slide; title fields filled (Team Name CaseSentry, Team Leader Anurag Krishna Vennela, PS 01, Detect hidden quality issues in safety case data); notes on all 5 content slides. Generator `scripts/build_abstract_deck.py` fills the user-provided template via `--template`; old custom v0.2 deck retired/removed.
- DevOps: `Makefile` (`make setup`, `test`, `eval` = core + semantic replay, `demo`, `check`, `ci`), `.githooks/pre-commit` -> `make check`, GitHub Actions `.github/workflows/ci.yml`, version `0.5.0` in `pyproject.toml` / `__init__.py`, `CHANGELOG.md`, tags `v0.1.0`–`v0.5.0`.
- Remote: `origin` → https://github.com/overtough/casesentry.git; `main` tracks `origin/main`; pushed through v0.4.2 (commit 890078a) with tags `v0.1.0`–`v0.4.2`; v0.5.0 release pushed after this update.
- GitHub Actions CI verified green through v0.4.2: run https://github.com/overtough/casesentry/actions/runs/51336694815 (commit 890078a, completed success).
- Verified (2026-12-22):
  - `make check` -> 27 tests OK (7 engine + 7 web + 13 semantic); core eval 26 cases, 16 expected/predicted, TP 16, FP 0, FN 0, P/R/F1 1.0 (synthetic fixtures only).
  - Semantic replay: 10 cases, 10 expected/predicted, TP 10, FP 0, FN 0, P/R/F1 1.0; 8 adversarial proposals rejected (2 invalid_target, duplicate_finding, invalid_severity, invalid_target_for_code, low_confidence, quote_not_in_narrative, unknown_code). **Scripted replay only.**
  - Default CLI smoke: `python3 -m casesentry.web --port 8765` -> `/api/cases` HTTP 200, 26 cases, 16 open, `semantic_enabled: false`; inline JS `node --check` OK.
  - Official-template abstract deck: PPTX slides=7, PDF pages=7, no `[Placeholder]` remains; title fields present; thank-you slide intact; slides 1 & 7 shape counts match template; notes on content slides 2–6 (470/459/504/577/738 chars); all 7 slides rendered at 108 DPI and visually inspected after filling (no overflow/overlap; branding preserved).

## Decisions
- PS 01 primary; PS 04 optional hedge only if team bandwidth allows.
- Python stdlib only; semantic layer stays optional and provider-agnostic (OpenAI-compatible HTTP); never commit API keys/.env.
- Every finding requires evidence; LLM output is untrusted until quote/path/confidence validation passes; rejected proposals stay audited; never auto-correct or auto-submit — human reviewer decides.
- Scripted semantic replay is labeled as validation/grounding check, never presented as live model or real-world accuracy.
- Rules/memory live as concise Markdown in `.agents/`; README is human onboarding only; memory updated in place every turn.
- GitHub repo About: "CaseSentry: catches hidden quality issues in pharmacovigilance safety cases with quote-grounded findings and human-in-the-loop review. NEST 3.0 PS 01." Topics: pharmacovigilance, drug-safety, safety-cases, clinical-trials, quality-assurance, evidence-grounding, llm, human-in-the-loop, python, hackathon, nest3.
- **Every new build MUST be a commit** (code + tests + docs together); DevOps cycle plan -> change -> `make check` -> CHANGELOG/version -> commit -> tag -> CI. `main` stays green.
- Reviewer UI is a zero-dependency stdlib server + single HTML file; in-memory demo state; synthetic data only.
- Official-template deck is explicitly a draft aligned to the 23 Dec 2026 briefing: figures remain synthetic/scripted from 22 Dec 2026 checks; no official-data, live-LLM or safety-DB performance claims; title fields filled as draft assumptions (Team Name "CaseSentry", Team Leader "Anurag Krishna Vennela") pending confirmation; team/faculty mentor details remain pending.
- Abstract deliverables MUST be built from the official NEST 3.0 template (title + five content + thank-you), preserving Novartis/H2S branding and layout; template source is user-provided in Downloads and is not committed; generator reads it via `--template`.
- Official-brief build order: all-case pre-lock coverage; read-only async sidecar without blocking safety-DB writes; traceable evidence + uncertainty across all 8 dimensions; qualified human decides; benchmark added latency/throughput/availability vs baseline.

## Next Steps
1. **User ask:** register for NEST 3.0 (team + faculty mentor for Build stage) and share/unlock PS 01 full brief + data schema; confirm team/mentor status.
2. **User ask:** provide LLM access for live semantic evaluation/demo (env vars above, any OpenAI-compatible endpoint/model/key) or confirm preferred provider.
3. Build official-brief extensions: ingest/retrieve source documents, follow-ups, version history, label versions and comparable cases; add timeline/version inconsistency + unusual-pattern signals with document/version/location evidence pointers.
4. Design/benchmark read-only asynchronous sidecar against safety-DB baseline: added latency, throughput, availability; never block writes.
5. Run live LLM semantic evaluation + official-data held-out defect benchmark: precision/recall/F1, citation/grounding accuracy, clean-case FP rate, reviewer time, rejection reasons; real report formats if required.
6. Confirm team name/leader/faculty mentor; finalize official-template abstract with official-brief data/live results when available, confirm dates, proofread and submit before 24 Jan 2027 (extension 31 Jan for teams registered by 24 Jan); keep CI green and tags pushed on `origin`.
7. Await Hack2skill clarification on the abstract slide count; if a total of 5 slides is required, adapt the official-template deck before submission.

## Open Questions / Blockers
- Full brief/data locked behind NEST registration (user/team action required).
- LLM provider not configured yet; live model evaluation/demo pending credentials.
- NEST team + faculty mentor for Build stage not confirmed.
- Official dataset/schema/labels received only via briefing slides (not yet the full data package); certification/registration status unconfirmed.
- No official-data, live-LLM or safety-DB performance measurements yet.
- Title fields are draft assumptions: Team Name "CaseSentry", Team Leader "Anurag Krishna Vennela"; confirm official team name/members/leader (template source not committed).
- Awaiting Hack2skill reply: does the "5-slide abstract" limit refer to the five content slides inside the 7-slide official template (title + content + thank-you), or a total of 5 including title/thank-you?
