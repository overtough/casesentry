"""Scripted replay evaluation of the semantic validation/grounding layer.

This is not live LLM detection accuracy: the provider is a deterministic test
double that replays gold proposals plus deliberately invalid proposals.
"""

from __future__ import annotations

from collections import Counter
import json
import sys
import time
from typing import Any

from .semantic import SemanticProvider, SemanticReviewer, provider_from_env
from .semantic_synthetic import ScriptedSemanticProvider, generate_semantic_cases


def _rules(keys: list[tuple[str, str, str]]) -> list[list[str]]:
    return [list(key) for key in sorted(keys)]


def evaluate_semantic(
    cases: list[dict[str, Any]] | None = None,
    provider: SemanticProvider | None = None,
) -> dict[str, Any]:
    cases = cases if cases is not None else generate_semantic_cases()
    scripted_replay = provider is None
    if provider is None:
        provider = ScriptedSemanticProvider(cases)
    reviewer = SemanticReviewer(provider)
    tp = fp = fn = 0
    rejected_total = 0
    rejected_by_reason: Counter[str] = Counter()
    case_errors: list[dict[str, Any]] = []

    for case in cases:
        outcome = reviewer.review(case)
        if outcome.error:
            case_errors.append({"case_id": case["case_id"], "error": outcome.error})
        predicted = Counter(
            (finding.code, finding.target, finding.evidence[0].quote or "")
            for finding in outcome.findings
        )
        expected = Counter(
            (item["code"], item["target"], item["quote"])
            for item in case.get("_expected_semantic", [])
        )
        matched = predicted & expected
        unexpected = predicted - expected
        missed = expected - predicted
        tp += sum(matched.values())
        fp += sum(unexpected.values())
        fn += sum(missed.values())
        rejected_total += len(outcome.rejected)
        for rejection in outcome.rejected:
            rejected_by_reason[rejection["reason"]] += 1
        if unexpected or missed:
            case_errors.append(
                {
                    "case_id": case["case_id"],
                    "unexpected": _rules(list(unexpected.elements())),
                    "missed": _rules(list(missed.elements())),
                }
            )

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "cases": len(cases),
        "expected": tp + fn,
        "predicted": tp + fp,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "rejected_total": rejected_total,
        "rejected_by_reason": dict(sorted(rejected_by_reason.items())),
        "case_errors": case_errors,
        "scripted_replay": scripted_replay,
        "note": (
            "Scripted replay validates quote/path/confidence gates only; not live model detection accuracy."
            if scripted_replay
            else "Live model proposals on synthetic fixtures only; not official-data or clinical accuracy."
        ),
    }


if __name__ == "__main__":
    live = "--live" in sys.argv
    provider = None
    started = None
    if live:
        provider = provider_from_env()
        if provider is None:
            raise SystemExit(
                "Live eval requires CASESENTRY_LLM_BASE_URL and CASESENTRY_LLM_MODEL "
                "(optional CASESENTRY_LLM_API_KEY)."
            )
        started = time.perf_counter()
    report = evaluate_semantic(provider=provider)
    if live:
        assert provider is not None and started is not None
        report["live_model"] = provider.model
        report["elapsed_s"] = round(time.perf_counter() - started, 3)
        report["token_usage"] = dict(provider.usage)
    if "--summary" in sys.argv:
        print(json.dumps(report, ensure_ascii=False))
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    if report["fp"] or report["fn"] or report["case_errors"]:
        raise SystemExit(1)
