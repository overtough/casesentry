# CaseSentry — NEST 3.0 (PS 01)

**Pre-finalisation QA copilot for pharmacovigilance safety cases.** CaseSentry catches hidden quality issues that standard safety-case checks miss, attaches evidence to every flag, and leaves correction decisions to a human reviewer.

> Status: foundation slice. Built from public PS 01 summary; full brief/data unlock after team registration with NEST 3.0.

## What exists now

- `casesentry/engine.py` — deterministic QC layer for one safety case:
  - completeness, date validity/order, age plausibility
  - seriousness/criteria consistency, fatal-outcome consistency, resolved-without-date
  - two conservative narrative cues (hospitalisation/death mentioned but not recorded) with exact quote offsets
- Every finding has a stable code, target, severity, category, confidence and evidence.
- `casesentry/synthetic.py` — seeded synthetic fixture generator (8 clean cases + defect-injection variants with expected findings).
- `casesentry/evaluate.py` — exact-match evaluation of predicted findings against expected synthetic findings.

## Run

```sh
python3 -m unittest discover -s tests -v
python3 -m casesentry.evaluate
```

No third-party dependencies yet (Python 3.10+ standard library only).

## Planned slices

1. LLM semantic review layer: narrative-vs-structured contradictions with quote validation, schema validation and abstention.
2. Reviewer UI: case queue, evidence-highlighted findings, accept/dismiss/approve workflow, report export.
3. Real evaluation after the full brief unlocks: held-out defect benchmark, citation accuracy and clean-case false-positive rate.

## Rules & memory

- `.agents/rules/rules.md` — project rules.
- `.agents/memory.md` — current state and next steps.
