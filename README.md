# CaseSentry — NEST 3.0 (PS 01)

**Pre-finalisation QA copilot for pharmacovigilance safety cases.** CaseSentry catches hidden quality issues that standard safety-case checks miss, attaches evidence to every flag, and leaves correction decisions to a human reviewer.

> Status: **aligned to the official NEST 3.0 PS 01 briefing (23 Dec 2026) and official abstract template** — local reviewer demo + optional LLM semantic layer + filled official-template abstract on synthetic fixtures. Deterministic slice adds latest-version supporting-document cues, document/case version date ordering, follow-up-vs-receipt checks, onset-before-suspect-product timeline cue and stale label-version checks. **Live semantic evaluation (25 Dec 2026):** gpt-5.4 via OpenAI API scored 10/10, P/R/F1 1.00 on 10 synthetic semantic cases (2 duplicate proposals rejected; ~$0.045/run). Official dataset/schema, held-out evaluation and title-field confirmation pending registration.

## Official PS 01 brief alignment (23 Dec 2026)

Distilled brief: [docs/ps01_brief.md](docs/ps01_brief.md).

- **Today's baseline:** quality review runs after lock/submission on **~10% of cases**; found errors lead to a new version; most cases get no second reading against their source.
- **PS 01 asks for:** every-case, pre-lock identification of conflicts, unusual patterns and inconsistencies across structured fields, narrative, timelines, supporting documents, follow-ups, version history, label versions and comparable cases.
- **Hard requirements:** traceable evidence + uncertainty; qualified human reviewer stays the decision-maker; **no reduction in safety database speed, availability or response times**.
- **Current prototype covers:** structured fields + narrative deterministic/semantic checks with quote/path validation, latest-version supporting-document hospitalization/death cues, document/case version date ordering, follow-up-before-receipt checks, onset-before-suspect-product timeline cue, stale label-version checks, reviewer accept/dismiss/reopen and audit/export. **Live semantic evaluation (25 Dec 2026):** gpt-5.4 via OpenAI API, 10/10, P/R/F1 1.00 on 10 synthetic semantic cases; scripted replay remains separate. **Next build slices:** full source-doc/follow-up/version retrieval, comparable cases, label-expectedness checks, broader timeline/unusual-pattern signals, official-data evaluation, and a read-only sidecar performance benchmark against the safety-DB baseline.

## What exists now

- `casesentry/engine.py` — deterministic QC layer for one safety case:
  - completeness, date validity/order, age plausibility
  - seriousness/criteria consistency, fatal-outcome consistency, resolved-without-date
  - two conservative narrative cues (hospitalisation/death mentioned but not recorded) with exact quote offsets
  - latest source-document versions for hospitalisation/death cues (superseded versions ignored; document ID/version/location + exact quote offsets in evidence)
  - document revision and case version date ordering; follow-up dated before initial case receipt
  - onset-before-suspect-product-start timeline cue (confidence 0.7; both dates in evidence)
  - stale label version vs latest `label_versions` entry for a product (product label_version + latest version/effective date in evidence)
- Every finding has a stable code, target, severity, category, confidence and evidence.
- `casesentry/synthetic.py` — seeded synthetic fixture generator (8 clean cases + defect-injection variants with expected findings).
- `casesentry/evaluate.py` — exact-match evaluation of predicted findings against expected synthetic findings.
- `casesentry/web.py` + `casesentry/static/index.html` — local reviewer UI and JSON API: case queue/filters, narrative evidence highlighting, document/version metadata on evidence, findings with accept/dismiss/reopen, audit log and review-report export. **Synthetic fixtures only; deterministic layer by default, optional semantic layer when configured.**
- `casesentry/semantic.py` — optional LLM semantic review via any OpenAI-compatible `/chat/completions` endpoint: strict JSON proposals, exact narrative-quote re-grounding with offsets, structured field-path resolution, code/target/severity/confidence validation, dedupe, rejection audit and abstention; accumulates observed API token usage when returned. Configured only through environment variables; no key committed.
- `casesentry/semantic_synthetic.py` + `casesentry/semantic_eval.py` — scripted replay benchmark: narrative-only contradictions plus adversarial invalid proposals; validates quote/path/confidence gates (not live model accuracy). `make eval-live` runs the same 10 synthetic cases against an OpenAI-compatible endpoint and reports model/token usage (spends API credit).

## PS 01 abstract — official NEST 3.0 template

- [PPTX](deliverables/NEST3_AbstractSubmission_PS01_CaseSentry.pptx) · [PDF](deliverables/NEST3_AbstractSubmission_PS01_CaseSentry.pdf) — filled official template: title slide + five content slides + THANK YOU slide. Preserves Novartis/H2S branding, right gradient strip, logos and thank-you slide. Speaker notes on the five content slides.
- Content slides: Valid can still be wrong (problem/thesis); Every case, before lock (approach/methodology); Rules + evidence-grounded LLM (model choice/setup/evaluation); Results: core checks pass (synthetic/scripted + live gpt-5.4 on synthetic, rejection chart); Hard constraints & next steps.
- Title fields filled as draft assumptions: **Team Name:** CaseSentry · **Team Leader Name:** Anurag Krishna Vennela · **Problem Statement No.:** 01 · **Problem Statement Name:** Detect hidden quality issues in safety case data. Confirm official team name/leader before submission.
- [build_abstract_deck.py](scripts/build_abstract_deck.py) fills the official template provided by the user (`--template`, default `~/Downloads/NEST3_AbstractSubmission_PS[number]_[TeamName].pptx`) with python-pptx and writes the deliverable. The template file itself is user-provided and not committed.
- Honest labels: figures include deterministic/synthetic fixtures (35 cases), scripted semantic replay (10 cases) and one live gpt-5.4 synthetic development run (10 cases, 25 Dec 2026); no official-data, held-out, clinical/regulatory or safety-DB performance claims; abstract gaps/timeline remain marked.

## Run

```sh
make setup   # once: enables the local pre-commit verification hook
make check   # unit tests + synthetic evaluation + scripted semantic replay
make test    # unit tests only
make eval    # both evaluation summaries
make demo    # local reviewer UI at http://127.0.0.1:8000
```

The application and checks use only the Python standard library (Python 3.10+). The abstract generator additionally requires `python-pptx` and the official template file (`scripts/build_abstract_deck.py --template <path>`). Override the demo port with `python3 -m casesentry.web --port 8765`.

Optional LLM semantic layer (OpenAI-compatible endpoint):

```sh
export CASESENTRY_LLM_BASE_URL="https://api.openai.com/v1"
export CASESENTRY_LLM_MODEL="your-model-id"
export CASESENTRY_LLM_API_KEY="your-key"   # never commit this
make demo
```

Without `CASESENTRY_LLM_BASE_URL` + `CASESENTRY_LLM_MODEL`, the UI runs the deterministic layer only and reports `semantic_enabled: false`.

Live semantic evaluation on the 10 synthetic cases only (optional; spends API credit):

```sh
set -a; . ./.env; set +a   # local .env is gitignored and never auto-loaded
make eval-live             # python3 -m casesentry.semantic_eval --live --summary
```

Measured on 25 Dec 2026 with **gpt-5.4**: 10/10 exact-target, P/R/F1 1.00, 2 duplicate proposals rejected, 17.741 s, 13,471 tokens; estimated **$0.044753** for the 10-case run. **gpt-5.4-mini** was cheaper but scored 9/10 before and after a target-attribution prompt clarification; gpt-5.4 was selected as the best cheap fit within the $1.39 API credit. Total estimated development spend across smoke + mini dev runs + final run: **$0.076139**. Sanitized report: [docs/live_semantic_eval_2026-12-25.json](docs/live_semantic_eval_2026-12-25.json). This is a **10-case synthetic development set** — not official data, not held-out, and not clinical/regulatory or safety-DB performance evidence. On this macOS Python build, `SSL_CERT_FILE=/etc/ssl/cert.pem` resolves CA trust.

## DevOps workflow

1. Read `.agents/memory.md`; write the build increment there first.
2. Change code + tests; run `make check` (same gate as the pre-commit hook).
3. Commit **every new build** as one commit (`main` always green). Tag verified milestones `vX.Y.Z`.
4. Update `CHANGELOG.md` and bump the version for release-worthy builds.
5. Push/PR: GitHub Actions [CI](.github/workflows/ci.yml) reruns tests + synthetic evaluation.

Rollback: `git revert <commit>` or checkout the previous release tag.

## Planned slices

1. Deepen official-brief coverage: full source-document/follow-up/version retrieval, comparable cases and label-expectedness checks; add broader timeline/unusual-pattern signals with document/version/location evidence pointers.
2. Read-only, non-blocking sidecar design + benchmark against safety-database baseline (added latency, throughput, availability guardrails).
3. Live LLM semantic evaluation: measured on 10 synthetic cases with gpt-5.4 (10/10, P/R/F1 1.00, 25 Dec 2026); open — larger/held-out official-data evaluation with approved credentials.
4. Official-data held-out defect benchmark: precision/recall/F1, citation/grounding accuracy, clean-case false-positive rate, reviewer time; PDF/DOCX report export if required.
5. Finalise the official-template abstract: confirm team name/leader/faculty mentor, official-brief data/live results, dates, proofreading before submission.

## Rules & memory

- `.agents/rules/rules.md` — project rules.
- `.agents/memory.md` — current state and next steps.
