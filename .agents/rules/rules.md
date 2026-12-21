---
project: NEST 3.0
file: rules.md
scope: NEST workspace only
---

# NEST 3.0 — CaseSentry Agent Rules

Mission: win **NEST 3.0 PS 01 — Detect hidden quality issues in safety case data** with **CaseSentry**, a pre-finalisation QA copilot that flags evidence-backed quality issues for human review.

## Session Protocol

1. **Read first:** at the start of every turn, read `.agents/memory.md` before planning or editing. Re-read this file when scope or workflow is unclear.
2. **Update last:** at the end of every turn, update `.agents/memory.md`: current state, durable decisions, verified checks, blockers, next steps. Keep it concise (<100 lines); replace stale status instead of appending a diary.
3. **Verify before claiming:** run the relevant checks after code changes; record exact commands and outcomes.
4. **Commit each turn:** when files changed, stage only this turn's files and make one natural-language commit (no robotic prefixes). Never commit secrets, `.env`, real patient data or temporary artifacts.

## Product & Scope

- Public PS line: *Use AI to detect errors in safety case data that standard checks miss.*
- Full brief, data and resources are locked until team registration. Mark every assumption as an assumption; update scope when the brief unlocks.
- Decision support only: **never auto-correct or auto-submit** a case. A human reviewer accepts, edits or dismisses every finding.
- Build the smallest end-to-end slice that demonstrates value: ingest -> review -> evidence-backed findings -> human action -> audit/report.
- Do not build a full eDMS, QMS or regulatory submission system.

## Evidence & Safety Rules

- Every finding MUST carry: `code`, `target`, `severity`, `category`, `message`, `confidence`, and non-empty `evidence`.
- Evidence is either a structured field path/value or an exact narrative quote with character offsets. No flag without evidence.
- Narrative heuristics are verification cues at lower confidence; do not present them as facts. Prefer abstention over guessing.
- Use synthetic data only in this repo. No real patient data, PII, credentials or private company data. `.env` is gitignored.
- Never make clinical or regulatory effectiveness claims; describe what the software checks and what the evaluation actually measured.

## Engineering Rules

- Surgical, minimal diffs over rewrites. Fewest files and simplest working design; standard library first, new dependencies only when clearly needed.
- Human-readable, descriptive names. Validate external inputs at boundaries; malformed cases should produce findings, never crashes.
- Keep rules deterministic, isolated and named by stable codes. A new rule needs at least one positive test, one clean/negative case, and an entry in the synthetic fixture set.
- Update `README.md` when run commands or capabilities change. Keep docs short and honest.
- Scope lock: touch only files under this NEST repo; never modify other projects or their `.agents/` files.

## Scientific Rigor

- Distinguish synthetic fixture checks from real-world performance. State sample sizes and metric definitions.
- No marketing language or unverified numbers. Report exact committed outputs; keep conclusions narrower than the evidence.
- Any future LLM/RAG layer must require verified quotes, structured output validation and explicit abstention. Measure precision, recall/F1, citation accuracy and clean-case false-positive rate on held-out cases.

## Verification Gate

Run after any code or fixture change:

```sh
python3 -m unittest discover -s tests -v
python3 -m casesentry.evaluate
```

Both must pass before claiming the slice works.
