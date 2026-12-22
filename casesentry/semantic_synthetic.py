"""Synthetic hidden semantic contradictions and a scripted replay provider.

These fixtures contain narrative-only mismatches that the deterministic layer
does not catch. The scripted provider is a test double, not a live LLM; it
verifies the semantic validator/grounding path, not real model detection.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date, timedelta
import json
import re
from typing import Any

from .synthetic import generate_cases


def _expect(
    case: dict[str, Any],
    code: str,
    target: str,
    severity: str,
    confidence: float,
    message: str,
    quote: str,
) -> dict[str, Any]:
    return {
        "code": code,
        "target": target,
        "severity": severity,
        "confidence": confidence,
        "message": message,
        "quote": quote,
    }


def generate_semantic_cases() -> list[dict[str, Any]]:
    """Return base clean cases with narrative-only contradictions."""
    base = {case["case_id"]: case for case in generate_cases() if case["case_id"] in {f"SYN-{i:03d}" for i in range(1, 9)}}
    cases: list[dict[str, Any]] = []

    def add(base_id: str, suffix: str, mutate) -> None:
        case = deepcopy(base[base_id])
        case["case_id"] = f"{base_id}-{suffix}"
        case["_expected_semantic"] = []
        mutate(case)
        cases.append(case)

    add("SYN-001", "semantic-clean", lambda case: None)

    def age_mismatch(case: dict[str, Any]) -> None:
        recorded = case["patient"]["age"]
        wrong = recorded + 17
        quote = f"The patient is {wrong} years old."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_CONTRADICTION",
                "patient.age",
                "major",
                0.86,
                f"Narrative states age {wrong}, but patient.age is {recorded}.",
                quote,
            )
        ]

    add("SYN-001", "semantic-age", age_mismatch)

    def sex_mismatch(case: dict[str, Any]) -> None:
        recorded = case["patient"]["sex"]
        wrong = "male" if recorded != "male" else "female"
        quote = f"The patient is {wrong}."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_CONTRADICTION",
                "patient.sex",
                "major",
                0.84,
                f"Narrative states sex '{wrong}', but patient.sex is '{recorded}'.",
                quote,
            )
        ]

    add("SYN-002", "semantic-sex", sex_mismatch)

    def weight_mismatch(case: dict[str, Any]) -> None:
        recorded = case["patient"]["weight_kg"]
        wrong = round(recorded + 28.0, 1)
        quote = f"The patient weighs {wrong} kg."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_CONTRADICTION",
                "patient.weight_kg",
                "major",
                0.82,
                f"Narrative states weight {wrong} kg, but patient.weight_kg is {recorded}.",
                quote,
            )
        ]

    add("SYN-003", "semantic-weight", weight_mismatch)

    def onset_mismatch(case: dict[str, Any]) -> None:
        recorded = case["events"][0]["onset_date"]
        wrong = (date.fromisoformat(recorded) - timedelta(days=18)).isoformat()
        quote = f"The adverse event began on {wrong}."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_CONTRADICTION",
                "events[0].onset_date",
                "major",
                0.85,
                f"Narrative states onset {wrong}, but events[0].onset_date is {recorded}.",
                quote,
            )
        ]

    add("SYN-004", "semantic-onset", onset_mismatch)

    def outcome_mismatch(case: dict[str, Any]) -> None:
        quote = "The event had not yet resolved by the last follow-up."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_CONTRADICTION",
                "events[0].outcome",
                "major",
                0.83,
                "Narrative says the event had not resolved, but events[0].outcome is 'recovered'.",
                quote,
            )
        ]

    add("SYN-005", "semantic-outcome", outcome_mismatch)

    def event_not_listed(case: dict[str, Any]) -> None:
        quote = "The patient also developed double vision and blurred vision."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_EVENT_NOT_LISTED",
                "events",
                "major",
                0.82,
                "Narrative describes double vision and blurred vision, which are absent from structured events.",
                quote,
            )
        ]

    add("SYN-006", "semantic-event-not-listed", event_not_listed)

    def product_not_listed(case: dict[str, Any]) -> None:
        quote = "The patient was also taking warfarin and aspirin."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_PRODUCT_NOT_LISTED",
                "products",
                "major",
                0.8,
                "Narrative names warfarin and aspirin, which are absent from structured products.",
                quote,
            )
        ]

    add("SYN-007", "semantic-product-not-listed", product_not_listed)

    def seriousness_mismatch(case: dict[str, Any]) -> None:
        quote = "The reaction was life-threatening and resulted in permanent disability."
        case["narrative"] += " " + quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_SERIOUSNESS_MISMATCH",
                "events",
                "critical",
                0.88,
                "Narrative reports a life-threatening reaction and permanent disability, but structured criteria record only hospitalization.",
                quote,
            )
        ]

    add("SYN-008", "semantic-seriousness-mismatch", seriousness_mismatch)

    def multi(case: dict[str, Any]) -> None:
        recorded = case["patient"]["age"]
        wrong = recorded + 11
        age_quote = f"The patient is {wrong} years old."
        product_quote = "The patient was also taking warfarin and aspirin."
        case["narrative"] += " " + age_quote + " " + product_quote
        case["_expected_semantic"] = [
            _expect(
                case,
                "SEMANTIC_CONTRADICTION",
                "patient.age",
                "major",
                0.86,
                f"Narrative states age {wrong}, but patient.age is {recorded}.",
                age_quote,
            ),
            _expect(
                case,
                "SEMANTIC_PRODUCT_NOT_LISTED",
                "products",
                "major",
                0.8,
                "Narrative names warfarin and aspirin, which are absent from structured products.",
                product_quote,
            ),
        ]

    add("SYN-006", "semantic-multi", multi)

    return cases


def scripted_response(case: dict[str, Any]) -> str:
    """Build a scripted model response: gold proposals plus adversarial extras."""
    case_id = case["case_id"]
    expected = case.get("_expected_semantic", [])
    proposals = [deepcopy(item) for item in expected]
    if expected:
        first = expected[0]
        if case_id.endswith("semantic-age"):
            proposals.append(
                {
                    "code": "SEMANTIC_CONTRADICTION",
                    "target": "patient.age",
                    "severity": "major",
                    "confidence": 0.9,
                    "message": "Fabricated age quote.",
                    "quote": "The patient is 999 years old.",
                }
            )
        elif case_id.endswith("semantic-sex"):
            proposals.append(
                {
                    "code": "SEMANTIC_CONTRADICTION",
                    "target": "patient.sex",
                    "severity": "major",
                    "confidence": 0.2,
                    "message": "Low-confidence duplicate candidate.",
                    "quote": first["quote"],
                }
            )
        elif case_id.endswith("semantic-weight"):
            proposals.append(
                {
                    "code": "SEMANTIC_CONTRADICTION",
                    "target": "patient.height",
                    "severity": "major",
                    "confidence": 0.8,
                    "message": "Nonexistent target path.",
                    "quote": first["quote"],
                }
            )
        elif case_id.endswith("semantic-onset"):
            proposals.append(deepcopy(first))
        elif case_id.endswith("semantic-outcome"):
            proposals.append(
                {
                    "code": "SEMANTIC_CONTRADICTION",
                    "target": "events[0].outcome",
                    "severity": "blocker",
                    "confidence": 0.8,
                    "message": "Invalid severity value.",
                    "quote": first["quote"],
                }
            )
        elif case_id.endswith("semantic-event-not-listed"):
            proposals.append(
                {
                    "code": "SEMANTIC_CONTRADICTION",
                    "target": "events[99]",
                    "severity": "major",
                    "confidence": 0.8,
                    "message": "Nonexistent event index.",
                    "quote": first["quote"],
                }
            )
        elif case_id.endswith("semantic-product-not-listed"):
            proposals.append(
                {
                    "code": "SEMANTIC_UNKNOWN",
                    "target": "products",
                    "severity": "major",
                    "confidence": 0.8,
                    "message": "Unknown semantic code.",
                    "quote": first["quote"],
                }
            )
        elif case_id.endswith("semantic-seriousness-mismatch"):
            proposals.append(
                {
                    "code": "SEMANTIC_SERIOUSNESS_MISMATCH",
                    "target": "events[0]",
                    "severity": "major",
                    "confidence": 0.85,
                    "message": "Wrong target for seriousness mismatch.",
                    "quote": first["quote"],
                }
            )
    return json.dumps({"findings": proposals}, ensure_ascii=False)


class ScriptedSemanticProvider:
    """Test double: returns scripted JSON selected by case_id in the prompt."""

    def __init__(self, cases: list[dict[str, Any]]) -> None:
        self.responses = {case["case_id"]: scripted_response(case) for case in cases}
        self.calls = 0

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        self.calls += 1
        match = re.search(r'"case_id"\s*:\s*"([^"]+)"', user_prompt)
        if not match or match.group(1) not in self.responses:
            return '{"findings":[]}'
        return self.responses[match.group(1)]
