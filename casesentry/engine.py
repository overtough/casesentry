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
    document_id: str | None = None
    version: int | None = None
    location: str | None = None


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


def _version_number(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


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

    # Versioned source documents and follow-ups: optional case sections.
    documents = _as_list(case.get("documents"))
    parsed_documents: list[tuple[int, str, int, str | None, date | None]] = []
    latest_by_document: dict[str, tuple[int, int]] = {}
    for index, raw_document in enumerate(documents):
        document = _as_dict(raw_document)
        document_id = _text(document.get("document_id"))
        version = _version_number(document.get("version"))
        if not document_id or version is None:
            continue
        raw_received = document.get("received_date")
        received = _parse_date(raw_received)
        parsed_documents.append((index, document_id, version, raw_received, received))
        if document_id not in latest_by_document or version > latest_by_document[document_id][1]:
            latest_by_document[document_id] = (index, version)

    latest_indices = sorted(index for index, _ in latest_by_document.values())
    for index in latest_indices:
        document = _as_dict(documents[index])
        document_id = _text(document.get("document_id"))
        version = _version_number(document.get("version"))
        text = document.get("text")
        if not isinstance(text, str) or version is None:
            continue
        if not hospitalization_recorded:
            hospitalization_match = _first_unnegated(_HOSPITALIZATION_CUE, text)
            if hospitalization_match:
                add(
                    "DOCUMENT_HOSPITALIZATION_UNRECORDED",
                    f"documents[{index}].text",
                    "major",
                    "document_structured_mismatch",
                    f"Supporting document {document_id} v{version} mentions hospitalization, but no structured event records hospitalization as a seriousness criterion — verify.",
                    0.6,
                    (
                        Evidence(
                            path=f"documents[{index}].text",
                            quote=hospitalization_match.group(0),
                            start=hospitalization_match.start(),
                            end=hospitalization_match.end(),
                            document_id=document_id,
                            version=version,
                            location="text",
                        ),
                    ),
                )
        if not death_recorded:
            death_match = _first_unnegated(_DEATH_CUE, text)
            if death_match:
                add(
                    "DOCUMENT_DEATH_UNRECORDED",
                    f"documents[{index}].text",
                    "critical",
                    "document_structured_mismatch",
                    f"Supporting document {document_id} v{version} mentions death, but no structured event records a fatal outcome or death criterion — verify.",
                    0.6,
                    (
                        Evidence(
                            path=f"documents[{index}].text",
                            quote=death_match.group(0),
                            start=death_match.start(),
                            end=death_match.end(),
                            document_id=document_id,
                            version=version,
                            location="text",
                        ),
                    ),
                )

    documents_by_id: dict[str, list[tuple[int, int, date, str]]] = {}
    for index, document_id, version, raw_received, received in parsed_documents:
        if received is not None and raw_received is not None:
            documents_by_id.setdefault(document_id, []).append(
                (version, index, received, raw_received)
            )
    for document_id, rows in sorted(documents_by_id.items()):
        rows.sort(key=lambda row: (row[0], row[1]))
        for older, newer in zip(rows, rows[1:]):
            older_version, older_index, older_date, older_raw = older
            newer_version, newer_index, newer_date, newer_raw = newer
            if newer_version > older_version and newer_date < older_date:
                add(
                    "DOCUMENT_VERSION_ORDER",
                    f"documents[{newer_index}]",
                    "major",
                    "temporal_consistency",
                    f"Document {document_id}: version {newer_version} is received before version {older_version}.",
                    1.0,
                    (
                        Evidence(
                            path=f"documents[{older_index}].version",
                            value=older_version,
                            document_id=document_id,
                            version=older_version,
                            location="version",
                        ),
                        Evidence(
                            path=f"documents[{older_index}].received_date",
                            value=older_raw,
                            document_id=document_id,
                            version=older_version,
                            location="received_date",
                        ),
                        Evidence(
                            path=f"documents[{newer_index}].version",
                            value=newer_version,
                            document_id=document_id,
                            version=newer_version,
                            location="version",
                        ),
                        Evidence(
                            path=f"documents[{newer_index}].received_date",
                            value=newer_raw,
                            document_id=document_id,
                            version=newer_version,
                            location="received_date",
                        ),
                    ),
                )

    parsed_versions: list[tuple[int, int, date, str]] = []
    for index, raw_version in enumerate(_as_list(case.get("versions"))):
        version_entry = _as_dict(raw_version)
        version = _version_number(version_entry.get("version"))
        raw_date = version_entry.get("date")
        version_date = _parse_date(raw_date)
        if version is not None and version_date is not None and isinstance(raw_date, str):
            parsed_versions.append((version, index, version_date, raw_date))
    parsed_versions.sort(key=lambda row: (row[0], row[1]))
    for older, newer in zip(parsed_versions, parsed_versions[1:]):
        older_version, older_index, older_date, older_raw = older
        newer_version, newer_index, newer_date, newer_raw = newer
        if newer_version > older_version and newer_date < older_date:
            add(
                "VERSION_DATE_ORDER",
                f"versions[{newer_index}]",
                "major",
                "temporal_consistency",
                f"Case version {newer_version} is dated before version {older_version}.",
                1.0,
                (
                    Evidence(path=f"versions[{older_index}].version", value=older_version),
                    Evidence(path=f"versions[{older_index}].date", value=older_raw),
                    Evidence(path=f"versions[{newer_index}].version", value=newer_version),
                    Evidence(path=f"versions[{newer_index}].date", value=newer_raw),
                ),
            )

    for index, raw_follow_up in enumerate(_as_list(case.get("follow_ups"))):
        follow_up = _as_dict(raw_follow_up)
        raw_follow_up_date = follow_up.get("received_date")
        follow_up_date = _parse_date(raw_follow_up_date)
        if received is None or follow_up_date is None or follow_up_date >= received:
            continue
        follow_up_id = _text(follow_up.get("follow_up_id")) or f"follow-up {index + 1}"
        add(
            "FOLLOWUP_BEFORE_INITIAL_RECEIPT",
            f"follow_ups[{index}]",
            "major",
            "temporal_consistency",
            f"Follow-up {follow_up_id} is dated before the initial case receipt date.",
            1.0,
            (
                Evidence(
                    path=f"follow_ups[{index}].received_date",
                    value=raw_follow_up_date,
                    document_id=_text(follow_up.get("document_id")) or None,
                    location="received_date",
                ),
                Evidence(path="received_date", value=case.get("received_date")),
            ),
        )

    suspect_products: list[tuple[int, str, date, Any]] = []
    for index, raw_product in enumerate(products):
        product = _as_dict(raw_product)
        if product.get("suspect") is not True:
            continue
        start = _parse_date(product.get("start_date"))
        if start is not None:
            suspect_products.append(
                (
                    index,
                    _text(product.get("name")) or f"product {index + 1}",
                    start,
                    product.get("start_date"),
                )
            )
    for index, raw_event in enumerate(events):
        event = _as_dict(raw_event)
        onset = _parse_date(event.get("onset_date"))
        if onset is None or not suspect_products:
            continue
        conflicts = [item for item in suspect_products if onset < item[2]]
        if not conflicts:
            continue
        product_index, product_name, _, raw_product_start = min(
            conflicts, key=lambda item: (item[2], item[0])
        )
        term = _text(event.get("term")) or f"event {index + 1}"
        add(
            "ONSET_BEFORE_PRODUCT_START",
            f"events[{index}]",
            "major",
            "temporal_consistency",
            f"{term}: onset date is before suspect product {product_name} start date — verify.",
            0.7,
            (
                Evidence(path=f"events[{index}].onset_date", value=event.get("onset_date")),
                Evidence(path=f"products[{product_index}].start_date", value=raw_product_start),
            ),
        )

    latest_labels: dict[str, tuple[int, int, Any]] = {}
    for index, raw_label in enumerate(_as_list(case.get("label_versions"))):
        label = _as_dict(raw_label)
        product_key = _norm(label.get("product"))
        label_version = _version_number(label.get("version"))
        if not product_key or label_version is None:
            continue
        current = latest_labels.get(product_key)
        if current is None or label_version > current[0]:
            latest_labels[product_key] = (label_version, index, label.get("effective_date"))
    for index, raw_product in enumerate(products):
        product = _as_dict(raw_product)
        product_name = _text(product.get("name"))
        declared_version = _version_number(product.get("label_version"))
        product_key = _norm(product_name)
        if not product_name or declared_version is None or product_key not in latest_labels:
            continue
        latest_version, label_index, effective_date = latest_labels[product_key]
        if declared_version < latest_version:
            add(
                "LABEL_VERSION_STALE",
                f"products[{index}]",
                "major",
                "label_version_consistency",
                f"{product_name}: case cites label version {declared_version}, but latest available is version {latest_version} (effective {effective_date}).",
                1.0,
                (
                    Evidence(path=f"products[{index}].label_version", value=product.get("label_version")),
                    Evidence(path=f"label_versions[{label_index}].version", value=latest_version),
                    Evidence(path=f"label_versions[{label_index}].effective_date", value=effective_date),
                ),
            )

    findings.sort(key=lambda item: (item.code, item.target))
    return findings
