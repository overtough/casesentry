# NEST 3.0 — PS 01 Official Brief (distilled)

Source: NEST 3.0 PS 01 briefing slides shared 23 Dec 2026 (user-supplied screenshots). Verify exact wording, dates and data rules against official NEST materials before submission.

## Core question

> How can quality issues in ICSRs that pass standard validation checks, including conflicting information, unusual patterns and inconsistencies across case data, narratives, timelines, supporting documents, label versions and comparable cases, be identified and corrected before the case is locked, for every case, without reducing safety database speed or performance?

## Current state (from briefing)

Adverse event reports move from reporting sources -> intake & processing -> medical assessment per case -> submission/output:

- **Reporting sources:** patients/consumers, healthcare professionals, clinical trials, regulators/partners, published literature, digital/social media.
- **Intake & processing:** receipt/triage, duplicate check (start clock); validity check on four minimum criteria (reporter, patient, drug, event); case processing (coding, narrative, database entry).
- **Medical assessment per case:** seriousness, causality, expectedness, medical assessment comment.
- **Submission/output:** ICSR/case reporting to regulators -> sample QC review; periodic reporting (PSUR, DSUR); signal management.

**Today's quality review is post-lock and sampled:**

1. Case entered; automated checks pass
2. Case locked and submitted
3. Quality review of about **10%** of cases
4. Error found; case corrected
5. New version submitted
6. Other cases are not re-read; errors remain

Context: ICSRs combine structured fields, narrative, source documents, follow-ups and version history. Standard checks confirm completeness, format, date sequence and business rules. Most cases get no second reading against their source.

Problem: a value can be valid and still wrong or inconsistent with the rest of the case. Reviewers reconcile many pieces of evidence under time pressure, with long documents and changing versions.

## What any solution MUST do

- Apply to **every case** (not a sample).
- Surface issues **while the case is open** (before lock).
- Show **traceable evidence and uncertainty**.
- Keep **qualified human judgment as the decision-maker**.
- **Not reduce** safety database speed, availability or response times.

## Evidence dimensions to reconcile

1. Structured case fields
2. Narrative
3. Timelines
4. Supporting/source documents
5. Follow-ups
6. Version history
7. Label versions
8. Comparable cases

Issue types include: conflicting information, unusual patterns, inconsistencies across these sources.

## CaseSentry implications

- **Positioning:** move from ~10% post-lock sample to 100% pre-lock evidence review; do not auto-correct or auto-lock.
- **Current build covers:** structured field checks + narrative-vs-structured semantic review, evidence paths/quote offsets, confidence/abstention, human accept/dismiss/reopen, audit log/report, deterministic + scripted replay tests.
- **Still to build/measure after official data/schema access:**
  - source-document, follow-up, version-history, label-version and comparable-case context/retrieval;
  - timeline/version inconsistency and unusual-pattern signals;
  - read-only, non-blocking sidecar performance benchmark (latency, throughput, availability vs baseline);
  - live-LLM evaluation and official-data held-out defect benchmark.
- **Non-negotiables:** every finding traceable (field value, exact quote + offsets, or document/version/location), uncertainty explicit, qualified human decides, no degradation of safety DB speed/availability/response time.

## Open items

- Registration/team/faculty mentor status.
- Official dataset, schema, labels and evaluation rules.
- Approved LLM access for live semantic evaluation.
