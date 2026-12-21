"""Exact-match evaluation of CaseSentry findings on synthetic fixtures."""

from __future__ import annotations

from collections import Counter
import json
import sys
from typing import Any

from .engine import review_case
from .synthetic import generate_cases


def _ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def evaluate(cases: list[dict[str, Any]]) -> dict[str, Any]:
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    tp_by_code: Counter[str] = Counter()
    fp_by_code: Counter[str] = Counter()
    fn_by_code: Counter[str] = Counter()
    case_errors: list[dict[str, Any]] = []

    for case in cases:
        predicted = Counter((finding.code, finding.target) for finding in review_case(case))
        expected = Counter(
            (item["code"], item["target"]) for item in case.get("_expected", [])
        )
        matched = predicted & expected
        unexpected = predicted - expected
        missed = expected - predicted

        true_positives += sum(matched.values())
        false_positives += sum(unexpected.values())
        false_negatives += sum(missed.values())

        for (code, _), count in matched.items():
            tp_by_code[code] += count
        for (code, _), count in unexpected.items():
            fp_by_code[code] += count
        for (code, _), count in missed.items():
            fn_by_code[code] += count

        if unexpected or missed:
            case_errors.append(
                {
                    "case_id": case.get("case_id"),
                    "unexpected": [list(key) for key in sorted(unexpected.elements())],
                    "missed": [list(key) for key in sorted(missed.elements())],
                }
            )

    precision = _ratio(true_positives, true_positives + false_positives)
    recall = _ratio(true_positives, true_positives + false_negatives)
    f1 = _ratio(2 * precision * recall, precision + recall)

    codes = sorted(set(tp_by_code) | set(fp_by_code) | set(fn_by_code))
    by_code: dict[str, dict[str, Any]] = {}
    for code in codes:
        tp = tp_by_code[code]
        fp = fp_by_code[code]
        fn = fn_by_code[code]
        code_precision = _ratio(tp, tp + fp)
        code_recall = _ratio(tp, tp + fn)
        by_code[code] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(code_precision, 4),
            "recall": round(code_recall, 4),
            "f1": round(
                _ratio(2 * code_precision * code_recall, code_precision + code_recall), 4
            ),
        }

    return {
        "cases": len(cases),
        "expected": true_positives + false_negatives,
        "predicted": true_positives + false_positives,
        "tp": true_positives,
        "fp": false_positives,
        "fn": false_negatives,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "by_code": by_code,
        "case_errors": case_errors,
    }


if __name__ == "__main__":
    report = evaluate(generate_cases())
    if "--summary" in sys.argv:
        print(
            f"cases={report['cases']} expected={report['expected']} predicted={report['predicted']} "
            f"tp={report['tp']} fp={report['fp']} fn={report['fn']} "
            f"precision={report['precision']} recall={report['recall']} f1={report['f1']}"
        )
    else:
        print(json.dumps(report, indent=2))
    if report["fp"] or report["fn"]:
        raise SystemExit(1)
