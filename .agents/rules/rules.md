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
4. **Commit every new build:** every new build increment MUST be a commit before the turn ends — no verified build is left uncommitted. Stage only this turn's files and use a natural-language commit message (no robotic prefixes). Never commit secrets, `.env`, real patient data or temporary artifacts.

## DevOps Build Cycle

Every build follows the same path, no shortcuts:

1. **Plan:** update `.agents/memory.md` with the build increment and acceptance check.
2. **Change:** make the smallest working change plus its test/fixture in a short-lived branch `build/<slug>` for non-trivial work; small fixes may go straight to `main`.
3. **Verify:** run `make check` (unit tests + synthetic evaluation). The local pre-commit hook enforces the same gate; enable it once with `make setup`.
4. **Record:** bump `version` in `pyproject.toml` and `casesentry/__init__.py` for release-worthy builds; update `CHANGELOG.md` and `README.md` when commands or capabilities change.
5. **Commit:** each new build MUST be one commit with its code, tests and docs together. `main` stays green.
6. **Tag:** tag each verified build milestone `vMAJOR.MINOR.PATCH` (SemVer). The rollout tag is the rollback point.
7. **CI:** `.github/workflows/ci.yml` reruns tests + synthetic evaluation on every push/PR; never merge with a red check.

Rollback with `git revert <commit>` or the previous release tag; never rewrite shared history. If a build fails its check, fix it or revert before making the next build commit.

## Official PS 01 Scope & Constraints

- **Core question (PS 01 briefing, 23 Dec 2026):** how can quality issues in ICSRs that pass standard validation checks — conflicting information, unusual patterns and inconsistencies across case data, narratives, timelines, supporting documents, label versions and comparable cases — be identified and corrected **before the case is locked, for every case, without reducing safety database speed, availability or response times**?
- **Today:** quality review follows lock/submission on ~10% of cases; a found error leads to a new version; most cases get no second reading against their source.
- **Any solution MUST:** apply to **every case**; surface issues while the case is open; show **traceable evidence and uncertainty**; keep qualified human judgment as the decision-maker; **not reduce safety database speed, availability or response times**.
- **Evidence dimensions:** structured fields, narrative, timelines, supporting documents, follow-ups, version history, label versions, comparable cases; issues include conflicts, unusual patterns and inconsistencies.
- Official dataset/schema/labels are still pending after registration. Distinguish implemented capabilities from planned brief-alignment gaps; mark assumptions.
- Decision support only: **never auto-correct, auto-lock or auto-submit**; a reviewer accepts, edits or dismisses every finding.
- Do not build a full eDMS/QMS/regulatory submission system; build the review layer as a read-only, non-blocking sidecar.

## Evidence & Safety Rules

- Every finding MUST carry: `code`, `target`, `severity`, `category`, `message`, `confidence`, and non-empty `evidence`.
- Evidence must point to a structured field path/value, an exact narrative quote with character offsets, or (for future document/version layers) exact source document + version + location. No flag without evidence.
- Narrative heuristics are verification cues at lower confidence; do not present them as facts. Prefer abstention over guessing.
- LLM proposals MUST pass `semantic.py` validation: exact narrative quote with offsets, resolvable target, allowed code/severity, confidence at or above threshold. Rejected proposals stay in the rejection audit and never appear as findings.
- Use synthetic data only in this repo. No real patient data, PII, credentials or private company data. `.env` is gitignored.
- Never make clinical or regulatory effectiveness claims; describe what the software checks and what the evaluation actually measured.

## Engineering Rules

- Surgical, minimal diffs over rewrites. Fewest files and simplest working design; standard library first, new dependencies only when clearly needed.
- Human-readable, descriptive names. Validate external inputs at boundaries; malformed cases should produce findings, never crashes.
- Keep rules deterministic, isolated and named by stable codes. A new rule needs at least one positive test, one clean/negative case, and an entry in the synthetic fixture set.
- Update `README.md` when run commands or capabilities change. Keep docs short and honest.
- Performance guardrail: read-only sidecar, async/incremental where possible, no blocking writes to the safety database; benchmark added latency, throughput and availability against baseline for any new check or retrieval path.
- Adding an entry to `.gitignore` MUST NOT untrack, delete or push removal of already-tracked files; only `git rm --cached`/untracking with explicit user approval, because ignore rules do not apply to tracked files.
- Abstract deliverable MUST use the official NEST 3.0 template structure (title slide + five content slides + THANK YOU slide), preserve Novartis/H2S logos, layout and branding, fill the title fields, and label synthetic/scripted figures and pending gaps. The user-provided template file is read-only and not committed to the repo.
- Docs format: keep rules and memory as concise Markdown in `.agents/` (`rules/rules.md`, `memory.md`). `README.md` is human onboarding only; YAML is limited to small machine-readable frontmatter/config, never prose.
- Scope lock: touch only files under this NEST repo; never modify other projects or their `.agents/` files.

## Scientific Rigor

- Distinguish synthetic fixture checks from real-world performance. State sample sizes and metric definitions.
- No marketing language or unverified numbers. Report exact committed outputs; keep conclusions narrower than the evidence.
- Any LLM/RAG layer must require verified quotes, structured output validation and explicit abstention. Measure precision, recall/F1, citation accuracy and clean-case false-positive rate; distinguish scripted replay validation from live model detection accuracy.

## Verification Gate

Run after any code or fixture change:

```sh
python3 -m unittest discover -s tests -v
python3 -m casesentry.evaluate
```

Both must pass before claiming the slice works.
