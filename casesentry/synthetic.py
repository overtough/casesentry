"""Seeded synthetic safety-case fixtures with injected defects.

These fixtures verify rule plumbing and guard against false positives on clean
cases. They are not a substitute for the official NEST data or clinical data.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date, timedelta
import random
from typing import Any, Callable

DRUGS = ["Amlodipine", "Metformin", "Atorvastatin", "Ibuprofen", "Amoxicillin", "Sertraline", "Losartan"]
EVENTS = ["Headache", "Nausea", "Rash", "Dizziness", "Elevated liver enzymes", "Abdominal pain", "Fatigue"]
ROUTES = ["oral", "oral", "subcutaneous", "intravenous"]
INDICATIONS = ["Hypertension", "Type 2 diabetes", "Hyperlipidaemia", "Pain", "Infection"]
SEXES = ["female", "male", "other"]


def _iso(day: date) -> str:
    return day.isoformat()


def _shift(value: str, days: int) -> str:
    return _iso(date.fromisoformat(value) + timedelta(days=days))


def _make_clean(index: int, rng: random.Random) -> dict[str, Any]:
    base = date(2026, 1, 5) + timedelta(days=index * 3)
    term = EVENTS[index % len(EVENTS)]
    return {
        "case_id": f"SYN-{index + 1:03d}",
        "report_type": "initial",
        "received_date": _iso(base + timedelta(days=14)),
        "patient": {
            "age": rng.randint(21, 75),
            "sex": rng.choice(SEXES),
            "weight_kg": round(rng.uniform(45, 95), 1),
        },
        "products": [
            {
                "name": DRUGS[index % len(DRUGS)],
                "dose_mg": rng.choice([5, 10, 20, 50, 100]),
                "route": rng.choice(ROUTES),
                "indication": rng.choice(INDICATIONS),
                "start_date": _iso(base),
                "end_date": None,
                "suspect": True,
                "label_version": 1,
            },
            {
                "name": DRUGS[(index + 2) % len(DRUGS)],
                "dose_mg": rng.choice([5, 10, 20, 50, 100]),
                "route": "oral",
                "indication": rng.choice(INDICATIONS),
                "start_date": _iso(base + timedelta(days=1)),
                "end_date": None,
                "suspect": False,
                "label_version": 1,
            },
        ],
        "label_versions": [
            {
                "product": DRUGS[index % len(DRUGS)],
                "version": 1,
                "effective_date": _iso(base - timedelta(days=30)),
            },
            {
                "product": DRUGS[(index + 2) % len(DRUGS)],
                "version": 1,
                "effective_date": _iso(base - timedelta(days=20)),
            },
        ],
        "events": [
            {
                "term": term,
                "onset_date": _iso(base + timedelta(days=5)),
                "resolution_date": _iso(base + timedelta(days=9)),
                "serious": True,
                "seriousness_criteria": ["hospitalization"],
                "outcome": "recovered",
                "causality": "possibly related",
            },
            {
                "term": "Mild fatigue",
                "onset_date": _iso(base + timedelta(days=6)),
                "resolution_date": None,
                "serious": False,
                "seriousness_criteria": [],
                "outcome": "recovering",
                "causality": "not related",
            },
        ],
        "narrative": f"Patient developed {term} after starting study drug and recovered. Mild fatigue was also reported.",
        "versions": [
            {"version": 1, "date": _iso(base + timedelta(days=12)), "summary": "Initial case entry"},
            {"version": 2, "date": _iso(base + timedelta(days=14)), "summary": "Follow-up review"},
        ],
        "documents": [
            {
                "document_id": f"DOC-{index + 1:03d}",
                "type": "source_summary",
                "version": 1,
                "received_date": _iso(base + timedelta(days=10)),
                "text": f"Source summary: {term} reported after starting study drug. Mild fatigue also recorded.",
            },
            {
                "document_id": f"DOC-{index + 1:03d}",
                "type": "source_summary",
                "version": 2,
                "received_date": _iso(base + timedelta(days=12)),
                "text": f"Updated source summary: {term} resolved; mild fatigue reported.",
            },
            {
                "document_id": f"DOC-{index + 1:03d}-FU",
                "type": "follow_up",
                "version": 1,
                "received_date": _iso(base + timedelta(days=15)),
                "text": "Follow-up: patient reported ongoing mild fatigue; no hospitalization required.",
            },
        ],
        "follow_ups": [
            {
                "follow_up_id": f"FU-{index + 1:03d}",
                "received_date": _iso(base + timedelta(days=15)),
                "document_id": f"DOC-{index + 1:03d}-FU",
                "summary": "Patient reported ongoing mild fatigue.",
            }
        ],
        "_expected": [],
    }


def generate_cases(seed: int = 7) -> list[dict[str, Any]]:
    """Return deterministic clean cases plus defect-injection variants."""
    rng = random.Random(seed)
    clean = [_make_clean(index, rng) for index in range(8)]
    cases: list[dict[str, Any]] = [deepcopy(case) for case in clean]

    def add_variant(
        base_index: int,
        suffix: str,
        mutate: Callable[[dict[str, Any]], None],
        issues: list[tuple[str, str]],
    ) -> None:
        case = deepcopy(clean[base_index])
        case["case_id"] = f"{case['case_id']}-{suffix}"
        mutate(case)
        case["_expected"] = [{"code": code, "target": target} for code, target in issues]
        cases.append(case)

    def missing_age(case: dict[str, Any]) -> None:
        del case["patient"]["age"]

    def invalid_date(case: dict[str, Any]) -> None:
        case["events"][0]["onset_date"] = "2026-02-30"

    def implausible_age(case: dict[str, Any]) -> None:
        case["patient"]["age"] = 154

    def event_date_order(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["resolution_date"] = _shift(event["onset_date"], -3)

    def product_date_order(case: dict[str, Any]) -> None:
        product = case["products"][0]
        start = date.fromisoformat(product["start_date"])
        product["start_date"] = _iso(start + timedelta(days=4))
        product["end_date"] = _iso(start + timedelta(days=1))

    def serious_without_criteria(case: dict[str, Any]) -> None:
        case["events"][0]["seriousness_criteria"] = []

    def fatal_not_serious(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        event["outcome"] = "fatal"

    def death_criterion_missing(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = True
        event["seriousness_criteria"] = ["hospitalization"]
        event["outcome"] = "fatal"

    def resolved_without_date(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["outcome"] = "recovered"
        event["resolution_date"] = None

    def onset_after_receipt(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["onset_date"] = _shift(case["received_date"], 2)
        event["resolution_date"] = _shift(event["onset_date"], 4)

    def narrative_hospitalization(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        case["narrative"] += " The patient was hospitalized overnight for observation."

    def narrative_death(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        event["outcome"] = "recovered"
        case["narrative"] += " The patient died later."

    def criteria_without_serious(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = ["hospitalization"]

    def multi_issue(case: dict[str, Any]) -> None:
        del case["patient"]["sex"]
        product = case["products"][0]
        start = date.fromisoformat(product["start_date"])
        product["start_date"] = _iso(start + timedelta(days=4))
        product["end_date"] = _iso(start + timedelta(days=1))
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        case["narrative"] += " The patient was hospitalized overnight for observation."

    def negated_hospitalization(case: dict[str, Any]) -> None:
        case["narrative"] += " The patient was not hospitalized."

    def negated_death(case: dict[str, Any]) -> None:
        case["narrative"] += " No death occurred."

    def clean_fatal_recorded(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = True
        event["seriousness_criteria"] = ["death"]
        event["outcome"] = "fatal"
        event["resolution_date"] = None
        case["narrative"] = "Patient died after the event. The event was recorded as fatal."

    def clean_hospitalization_recorded(case: dict[str, Any]) -> None:
        case["narrative"] += " The patient was hospitalized overnight for observation."

    def document_hospitalization_unrecorded(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        case["documents"][1]["text"] = "Discharge summary: patient was hospitalized overnight for observation."

    def document_death_unrecorded(case: dict[str, Any]) -> None:
        case["documents"][1]["text"] = "Discharge summary addendum: the patient died during follow-up."

    def document_version_order(case: dict[str, Any]) -> None:
        case["documents"][1]["received_date"] = _shift(
            case["documents"][0]["received_date"], -2
        )

    def version_date_order(case: dict[str, Any]) -> None:
        case["versions"][1]["date"] = _shift(case["versions"][0]["date"], -2)

    def followup_before_receipt(case: dict[str, Any]) -> None:
        case["follow_ups"][0]["received_date"] = _shift(case["received_date"], -1)

    def clean_superseded_document_cue(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        case["documents"][0]["text"] = "Earlier draft: patient was hospitalized overnight for observation."
        case["documents"][1]["text"] = "Corrected summary: no hospitalization occurred; patient discharged home."

    def clean_negated_document_death(case: dict[str, Any]) -> None:
        event = case["events"][0]
        event["serious"] = False
        event["seriousness_criteria"] = []
        case["documents"][1]["text"] = "Follow-up note: no death occurred; patient recovered."

    def onset_before_suspect_product(case: dict[str, Any]) -> None:
        event = case["events"][0]
        case["products"][0]["start_date"] = _shift(event["onset_date"], 1)

    def label_version_stale(case: dict[str, Any]) -> None:
        product_name = case["products"][0]["name"]
        latest = next(
            label for label in case["label_versions"] if label["product"] == product_name
        )
        latest["version"] = 2
        latest["effective_date"] = _shift(case["received_date"], -3)

    add_variant(0, "missing-age", missing_age, [("MISSING_FIELD", "patient.age")])
    add_variant(0, "invalid-date", invalid_date, [("INVALID_DATE", "events[0].onset_date")])
    add_variant(1, "implausible-age", implausible_age, [("IMPLAUSIBLE_AGE", "patient.age")])
    add_variant(1, "event-date-order", event_date_order, [("EVENT_DATE_ORDER", "events[0]")])
    add_variant(2, "product-date-order", product_date_order, [("PRODUCT_DATE_ORDER", "products[0]")])
    add_variant(2, "serious-without-criteria", serious_without_criteria, [("SERIOUS_WITHOUT_CRITERIA", "events[0]")])
    add_variant(3, "fatal-not-serious", fatal_not_serious, [("FATAL_OUTCOME_NOT_SERIOUS", "events[0]")])
    add_variant(3, "death-criterion-missing", death_criterion_missing, [("DEATH_CRITERION_MISSING", "events[0]")])
    add_variant(4, "resolved-without-date", resolved_without_date, [("RESOLVED_WITHOUT_RESOLUTION_DATE", "events[0]")])
    add_variant(4, "onset-after-receipt", onset_after_receipt, [("ONSET_AFTER_RECEIPT", "events[0]")])
    add_variant(5, "narrative-hospitalization-unrecorded", narrative_hospitalization, [("NARRATIVE_HOSPITALIZATION_UNRECORDED", "narrative")])
    add_variant(5, "narrative-death-unrecorded", narrative_death, [("NARRATIVE_DEATH_UNRECORDED", "narrative")])
    add_variant(6, "criteria-without-serious", criteria_without_serious, [("CRITERIA_WITHOUT_SERIOUS", "events[0]")])
    add_variant(6, "multi-issue", multi_issue, [
        ("MISSING_FIELD", "patient.sex"),
        ("PRODUCT_DATE_ORDER", "products[0]"),
        ("NARRATIVE_HOSPITALIZATION_UNRECORDED", "narrative"),
    ])
    add_variant(7, "clean-negated-hospitalization", negated_hospitalization, [])
    add_variant(7, "clean-negated-death", negated_death, [])
    add_variant(2, "clean-fatal-recorded", clean_fatal_recorded, [])
    add_variant(1, "clean-hospitalization-recorded", clean_hospitalization_recorded, [])
    add_variant(
        0,
        "document-hospitalization-unrecorded",
        document_hospitalization_unrecorded,
        [("DOCUMENT_HOSPITALIZATION_UNRECORDED", "documents[1].text")],
    )
    add_variant(
        0,
        "document-death-unrecorded",
        document_death_unrecorded,
        [("DOCUMENT_DEATH_UNRECORDED", "documents[1].text")],
    )
    add_variant(
        1,
        "document-version-order",
        document_version_order,
        [("DOCUMENT_VERSION_ORDER", "documents[1]")],
    )
    add_variant(
        2,
        "version-date-order",
        version_date_order,
        [("VERSION_DATE_ORDER", "versions[1]")],
    )
    add_variant(
        3,
        "followup-before-receipt",
        followup_before_receipt,
        [("FOLLOWUP_BEFORE_INITIAL_RECEIPT", "follow_ups[0]")],
    )
    add_variant(4, "clean-superseded-document-cue", clean_superseded_document_cue, [])
    add_variant(5, "clean-negated-document-death", clean_negated_document_death, [])
    add_variant(
        1,
        "onset-before-suspect-product",
        onset_before_suspect_product,
        [("ONSET_BEFORE_PRODUCT_START", "events[0]")],
    )
    add_variant(
        2,
        "label-version-stale",
        label_version_stale,
        [("LABEL_VERSION_STALE", "products[0]")],
    )

    return cases
