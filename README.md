# CaseSentry — NEST 3.0 (PS 01)

**Pre-finalisation QA copilot for pharmacovigilance safety cases.** CaseSentry catches hidden quality issues that standard safety-case checks miss, attaches evidence to every flag, and leaves correction decisions to a human reviewer.

> Status: local reviewer demo on synthetic fixtures. Full brief/data unlock after team registration with NEST 3.0.

## What exists now

- `casesentry/engine.py` — deterministic QC layer for one safety case:
  - completeness, date validity/order, age plausibility
  - seriousness/criteria consistency, fatal-outcome consistency, resolved-without-date
  - two conservative narrative cues (hospitalisation/death mentioned but not recorded) with exact quote offsets
- Every finding has a stable code, target, severity, category, confidence and evidence.
- `casesentry/synthetic.py` — seeded synthetic fixture generator (8 clean cases + defect-injection variants with expected findings).
- `casesentry/evaluate.py` — exact-match evaluation of predicted findings against expected synthetic findings.
- `casesentry/web.py` + `casesentry/static/index.html` — local reviewer UI and JSON API: case queue/filters, narrative evidence highlighting, findings with accept/dismiss/reopen, audit log and review-report export. **Synthetic fixtures only; deterministic layer only.**

## Run

```sh
make setup   # once: enables the local pre-commit verification hook
make check   # unit tests + synthetic evaluation
make test    # unit tests only
make eval    # synthetic evaluation summary only
make demo    # local reviewer UI at http://127.0.0.1:8000
```

No third-party dependencies yet (Python 3.10+ standard library only). Override the demo port with `python3 -m casesentry.web --port 8765`.

## DevOps workflow

1. Read `.agents/memory.md`; write the build increment there first.
2. Change code + tests; run `make check` (same gate as the pre-commit hook).
3. Commit **every new build** as one commit (`main` always green). Tag verified milestones `vX.Y.Z`.
4. Update `CHANGELOG.md` and bump the version for release-worthy builds.
5. Push/PR: GitHub Actions [CI](.github/workflows/ci.yml) reruns tests + synthetic evaluation.

Rollback: `git revert <commit>` or checkout the previous release tag.

## Planned slices

1. LLM semantic review layer: narrative-vs-structured contradictions with quote validation, schema validation and abstention.
2. Real evaluation after the full brief unlocks: held-out defect benchmark, citation accuracy and clean-case false-positive rate.

## Rules & memory

- `.agents/rules/rules.md` — project rules.
- `.agents/memory.md` — current state and next steps.
