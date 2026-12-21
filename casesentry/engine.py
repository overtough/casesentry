"""Deterministic QC layer for one safety case.

Every finding carries a stable rule code, a target path, severity, confidence
and evidence. Narrative checks are conservative lexical cues for human review,
not conclusions.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
import re
from typing import Any

FATAL_OUTCOMES = frozenset({"fatal", "death", "died", "deceased"})
RESOLVED_OUTCOMES = frozenset({"recovered", "resolved"})

_HOSPITALIZATION_CUE = re.compile(
    r"\b(?:hospitali[sz](?:ed|ation)|admitted to (?:the )?hospital)\b",
    re.IGNORECASE,
)
_DEATH_CUE = re.compile(r"\b(?:died|death|fatal|deceased)\b", re.IGNORECASE)
_NEGATION_CUE = re.compile(
    r"\b(?:no|not|non|never|denies|denied|without|ruled out)\b|n't\b",
    re.IGNORECASE,
)
_NEGATION_WINDOW = 32


@dataclass(frozen=True)
class Evidence:
    path: str
    value: Any = None
    quote: str | None = None
    start: int | None = None
    end: int | None = None


@dataclass(frozen=True)
class Finding:
    case_id: str
    code: str
    target: str
    severity: str
    category: str
    message: str
    confidence: float
    evidence: tuple[Evidence, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _norm(value: Any) -> str:
    return " ".join(_text(value).lower().split())


def _parse_date(value: Any) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def _criteria(event: dict[str, Any]) -> list[str]:
    return [_norm(item) for item in _as_list(event.get("seriousness_criteria")) if _norm(item)]


def _first_unnegated(pattern: re.Pattern[str], text: str) -> re.Match[str] | None:
    for match in pattern.finditer(text):
        prefix = text[max(0, match.start() - _NEGATION_WINDOW):match.start()]
        if _NEGATION_CUE.search(prefix):
            continue
        return match
    return None


def review_case(case: dict[str, Any]) -> list[Finding]:
    """Run the deterministic QC layer on one safety case."""
    case_id = _text(case.get("case_id")) or "<unknown>"
    patient = _as_dict(case.get("patient"))
    products = _as_list(case.get("products"))
    events = _as_list(case.get("events"))
    findings: list[Finding] = []

    def add(
        code: str,
        target: str,
        severity: str,
        category: str,
        message: str,
        confidence: float = 1.0,
        evidence: tuple[Evidence, ...] = (),
    ) -> None:
        findings.append(
            Finding(case_id, code, target, severity, category, message, confidence, evidence)
        )

    def missing(path: str, value: Any) -> None:
        if _missing(value):
            add(
                "MISSING_FIELD",
                path,
                "major",
                "completeness",
                f"Required field `{path}` is missing.",
                1.0,
                (Evidence(path=path, value=value),),
            )

    def bad_date(path: str, value: Any) -> None:
        if not _missing(value) and _parse_date(value) is None:
            add(
                "INVALID_DATE",
                path,
                "major",
                "format_validity",
                f"`{path}` must be an ISO date (YYYY-MM-DD).",
                1.0,
                (Evidence(path=path, value=value),),
            )

    missing("case_id", case.get("case_id"))
    missing("received_date", case.get("received_date"))
    bad_date("received_date", case.get("received_date"))
    missing("patient.age", patient.get("age"))
    missing("patient.sex", patient.get("sex"))

    age = patient.get("age")
    if isinstance(age, (int, float)) and not isinstance(age, bool):
        if not 0 <= age <= 120:
            add(
                "IMPLAUSIBLE_AGE",
                "patient.age",
                "major",
                "plausibility",
                f"Patient age {age} is outside the plausible range 0-120.",
                0.95,
                (Evidence(path="patient.age", value=age),),
            )

    if not products:
        add(
            "MISSING_FIELD",
            "products",
            "major",
            "completeness",
            "Required section `products` is missing or empty.",
            1.0,
            (Evidence(path="products", value=case.get("products")),),
        )
    for index, raw_product in enumerate(products):
        product = _as_dict(raw_product)
        path = f"products[{index}]"
        missing(f"{path}.name", product.get("name"))
        for field in ("start_date", "end_date"):
            bad_date(f"{path}.{field}", product.get(field))
        start = _parse_date(product.get("start_date"))
        end = _parse_date(product.get("end_date"))
        if start and end and end < start:
            label = _text(product.get("name")) or f"product {index + 1}"
            add(
                "PRODUCT_DATE_ORDER",
                path,
                "major",
                "temporal_consistency",
                f"{label}: end date is before start date.",
                1.0,
                (
                    Evidence(path=f"{path}.start_date", value=product.get("start_date")),
                    Evidence(path=f"{path}.end_date", value=product.get("end_date")),
                ),
            )

    if not events:
        add(
            "MISSING_FIELD",
            "events",
            "major",
            "completeness",
            "Required section `events` is missing or empty.",
            1.0,
            (Evidence(path="events", value=case.get("events")),),
        )

    received = _parse_date(case.get("received_date"))
    criteria_all: list[str] = []
    death_recorded = False

    for index, raw_event in enumerate(events):
        event = _as_dict(raw_event)
        path = f"events[{index}]"
        term = _text(event.get("term")) or f"event {index + 1}"
        missing(f"{path}.term", event.get("term"))
        missing(f"{path}.onset_date", event.get("onset_date"))
        missing(f"{path}.outcome", event.get("outcome"))
        if not isinstance(event.get("serious"), bool):
            add(
                "MISSING_FIELD",
                f"{path}.serious",
                "major",
                "completeness",
                f"Required field `{path}.serious` is missing or not a boolean.",
                1.0,
                (Evidence(path=f"{path}.serious", value=event.get("serious")),),
            )
        for field in ("onset_date", "resolution_date"):
            bad_date(f"{path}.{field}", event.get(field))

        onset = _parse_date(event.get("onset_date"))
        resolution = _parse_date(event.get("resolution_date"))
        serious = event.get("serious")
        criteria = _criteria(event)
        criteria_all.extend(criteria)
        outcome = _norm(event.get("outcome"))

        if outcome in FATAL_OUTCOMES or any("death" in criterion for criterion in criteria):
            death_recorded = True

        if onset and resolution and resolution < onset:
            add(
                "EVENT_DATE_ORDER",
                path,
                "major",
                "temporal_consistency",
                f"{term}: resolution date is before onset date.",
                1.0,
                (
                    Evidence(path=f"{path}.onset_date", value=event.get("onset_date")),
                    Evidence(path=f"{path}.resolution_date", value=event.get("resolution_date")),
                ),
            )

        if onset and received and onset > received:
            add(
                "ONSET_AFTER_RECEIPT",
                path,
                "major",
                "temporal_consistency",
                f"{term}: onset date is after case receipt date.",
                1.0,
                (
                    Evidence(path=f"{path}.onset_date", value=event.get("onset_date")),
                    Evidence(path="received_date", value=case.get("received_date")),
                ),
            )

        if serious is True and not criteria:
            add(
                "SERIOUS_WITHOUT_CRITERIA",
                path,
                "major",
                "seriousness_consistency",
                f"{term}: event is marked serious but has no seriousness criterion.",
                1.0,
                (
                    Evidence(path=f"{path}.serious", value=serious),
                    Evidence(
                        path=f"{path}.seriousness_criteria",
                        value=event.get("seriousness_criteria"),
                    ),
                ),
            )
        if serious is False and criteria:
            add(
                "CRITERIA_WITHOUT_SERIOUS",
                path,
                "major",
                "seriousness_consistency",
                f"{term}: seriousness criteria are recorded but the event is not marked serious.",
                1.0,
                (
                    Evidence(path=f"{path}.serious", value=serious),
                    Evidence(
                        path=f"{path}.seriousness_criteria",
                        value=event.get("seriousness_criteria"),
                    ),
                ),
            )

        if outcome in FATAL_OUTCOMES:
            if serious is not True:
                add(
                    "FATAL_OUTCOME_NOT_SERIOUS",
                    path,
                    "critical",
                    "seriousness_consistency",
                    f"{term}: outcome is '{outcome}' but the event is not marked serious.",
                    1.0,
                    (
                        Evidence(path=f"{path}.outcome", value=event.get("outcome")),
                        Evidence(path=f"{path}.serious", value=serious),
                    ),
                )
            elif not any("death" in criterion for criterion in criteria):
                add(
                    "DEATH_CRITERION_MISSING",
                    path,
                    "critical",
                    "seriousness_consistency",
                    f"{term}: outcome is '{outcome}' but 'death' is not recorded as a seriousness criterion.",
                    1.0,
                    (
                        Evidence(path=f"{path}.outcome", value=event.get("outcome")),
                        Evidence(
                            path=f"{path}.seriousness_criteria",
                            value=event.get("seriousness_criteria"),
                        ),
                    ),
                )

        if outcome in RESOLVED_OUTCOMES and _missing(event.get("resolution_date")):
            add(
                "RESOLVED_WITHOUT_RESOLUTION_DATE",
                path,
                "minor",
                "completeness",
                f"{term}: outcome is '{outcome}' but the resolution date is missing.",
                1.0,
                (
                    Evidence(path=f"{path}.outcome", value=event.get("outcome")),
                    Evidence(path=f"{path}.resolution_date", value=event.get("resolution_date")),
                ),
            )

    hospitalization_recorded = any("hospitali" in item for item in criteria_all)
    narrative = case.get("narrative")
    if isinstance(narrative, str):
        hospitalization_match = _first_unnegated(_HOSPITALIZATION_CUE, narrative)
        if hospitalization_match and not hospitalization_recorded:
            add(
                "NARRATIVE_HOSPITALIZATION_UNRECORDED",
                "narrative",
                "major",
                "narrative_structured_mismatch",
                "Narrative mentions hospitalization, but no structured event records hospitalization as a seriousness criterion — verify.",
                0.6,
                (
                    Evidence(
                        path="narrative",
                        quote=hospitalization_match.group(0),
                        start=hospitalization_match.start(),
                        end=hospitalization_match.end(),
                    ),
                ),
            )

        death_match = _first_unnegated(_DEATH_CUE, narrative)
        if death_match and not death_recorded:
            add(
                "NARRATIVE_DEATH_UNRECORDED",
                "narrative",
                "critical",
                "narrative_structured_mismatch",
                "Narrative mentions death, but no structured event records a fatal outcome or death criterion — verify.",
                0.6,
                (
                    Evidence(
                        path="narrative",
                        quote=death_match.group(0),
                        start=death_match.start(),
                        end=death_match.end(),
                    ),
                ),
            )

    findings.sort(key=lambda item: (item.code, item.target))
    return findings
