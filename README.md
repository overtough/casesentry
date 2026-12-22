# CaseSentry — NEST 3.0 (PS 01)

**Pre-finalisation QA copilot for pharmacovigilance safety cases.** CaseSentry catches hidden quality issues that standard safety-case checks miss, attaches evidence to every flag, and leaves correction decisions to a human reviewer.

> Status: local reviewer demo + optional LLM semantic layer + 5-slide PS 01 abstract draft on synthetic fixtures. Full brief/data unlock after team registration with NEST 3.0.

## What exists now

- `casesentry/engine.py` — deterministic QC layer for one safety case:
  - completeness, date validity/order, age plausibility
  - seriousness/criteria consistency, fatal-outcome consistency, resolved-without-date
  - two conservative narrative cues (hospitalisation/death mentioned but not recorded) with exact quote offsets
- Every finding has a stable code, target, severity, category, confidence and evidence.
- `casesentry/synthetic.py` — seeded synthetic fixture generator (8 clean cases + defect-injection variants with expected findings).
- `casesentry/evaluate.py` — exact-match evaluation of predicted findings against expected synthetic findings.
- `casesentry/web.py` + `casesentry/static/index.html` — local reviewer UI and JSON API: case queue/filters, narrative evidence highlighting, findings with accept/dismiss/reopen, audit log and review-report export. **Synthetic fixtures only; deterministic layer by default, optional semantic layer when configured.**
- `casesentry/semantic.py` — optional LLM semantic review via any OpenAI-compatible `/chat/completions` endpoint: strict JSON proposals, exact narrative-quote re-grounding with offsets, structured field-path resolution, code/target/severity/confidence validation, dedupe, rejection audit and abstention. Configured only through environment variables; no key committed.
- `casesentry/semantic_synthetic.py` + `casesentry/semantic_eval.py` — scripted replay benchmark: narrative-only contradictions plus adversarial invalid proposals; validates quote/path/confidence gates (not live model accuracy).

## PS 01 5-slide abstract — draft v0.1

- [PPTX](deliverables/PS01_CaseSentry_5Slide_Abstract.pptx) · [PDF](deliverables/PS01_CaseSentry_5Slide_Abstract.pdf) — five slides covering problem & thesis, approach & methodology, model choice/setup & evaluation protocol, verified synthetic/scripted results & visualisation, and challenges/next steps. Speaker notes are included.
- [build_abstract_deck.py](scripts/build_abstract_deck.py) regenerates the deck with python-pptx.
- Draft labels: public PS 01 summary + synthetic fixtures/scripted replay only; team & faculty mentor details and official brief/data pending registration.

## Run

```sh
make setup   # once: enables the local pre-commit verification hook
make check   # unit tests + synthetic evaluation + scripted semantic replay
make test    # unit tests only
make eval    # both evaluation summaries
make demo    # local reviewer UI at http://127.0.0.1:8000
```

The application and checks use only the Python standard library (Python 3.10+). The abstract generator additionally requires `python-pptx` (`scripts/build_abstract_deck.py`). Override the demo port with `python3 -m casesentry.web --port 8765`.

Optional LLM semantic layer (OpenAI-compatible endpoint):

```sh
export CASESENTRY_LLM_BASE_URL="https://api.openai.com/v1"
export CASESENTRY_LLM_MODEL="your-model-id"
export CASESENTRY_LLM_API_KEY="your-key"   # never commit this
make demo
```

Without `CASESENTRY_LLM_BASE_URL` + `CASESENTRY_LLM_MODEL`, the UI runs the deterministic layer only and reports `semantic_enabled: false`.

## DevOps workflow

1. Read `.agents/memory.md`; write the build increment there first.
2. Change code + tests; run `make check` (same gate as the pre-commit hook).
3. Commit **every new build** as one commit (`main` always green). Tag verified milestones `vX.Y.Z`.
4. Update `CHANGELOG.md` and bump the version for release-worthy builds.
5. Push/PR: GitHub Actions [CI](.github/workflows/ci.yml) reruns tests + synthetic evaluation.

Rollback: `git revert <commit>` or checkout the previous release tag.

## Planned slices

1. Live LLM semantic evaluation with real credentials on the replay fixtures and held-out semantic cases (not yet measured).
2. Real evaluation after the full brief unlocks: held-out defect benchmark, citation accuracy and clean-case false-positive rate, plus PDF/DOCX report export if required.
3. Finalise the abstract with team/faculty mentor details, official brief alignment, any live semantic results, and proofreading before submission.

## Rules & memory

- `.agents/rules/rules.md` — project rules.
- `.agents/memory.md` — current state and next steps.
