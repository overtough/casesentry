import json
import unittest
from copy import deepcopy

from casesentry.engine import review_case
from casesentry.evaluate import evaluate
from casesentry.synthetic import generate_cases


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cases = generate_cases()

    @staticmethod
    def keys(findings):
        return {(finding.code, finding.target) for finding in findings}

    def test_clean_cases_have_no_findings(self) -> None:
        for index in range(1, 9):
            case = next(case for case in self.cases if case["case_id"] == f"SYN-{index:03d}")
            self.assertEqual(review_case(case), [], case["case_id"])

    def test_each_injected_defect_is_caught(self) -> None:
        report = evaluate(self.cases)
        self.assertEqual(report["fp"], 0, report["case_errors"])
        self.assertEqual(report["fn"], 0, report["case_errors"])
        self.assertEqual(report["precision"], 1.0)
        self.assertEqual(report["recall"], 1.0)
        self.assertEqual(report["f1"], 1.0)
        self.assertGreater(report["expected"], 0)

    def test_multi_issue_case_has_three_findings(self) -> None:
        case = next(case for case in self.cases if case["case_id"].endswith("multi-issue"))
        self.assertEqual(
            self.keys(review_case(case)),
            {
                ("MISSING_FIELD", "patient.sex"),
                ("PRODUCT_DATE_ORDER", "products[0]"),
                ("NARRATIVE_HOSPITALIZATION_UNRECORDED", "narrative"),
            },
        )

    def test_narrative_evidence_has_exact_offsets(self) -> None:
        case = next(
            case
            for case in self.cases
            if case["case_id"].endswith("narrative-hospitalization-unrecorded")
        )
        finding = next(
            finding
            for finding in review_case(case)
            if finding.code == "NARRATIVE_HOSPITALIZATION_UNRECORDED"
        )
        self.assertEqual(finding.confidence, 0.6)
        self.assertEqual(len(finding.evidence), 1)
        evidence = finding.evidence[0]
        self.assertIsNotNone(evidence.start)
        self.assertIsNotNone(evidence.end)
        self.assertEqual(case["narrative"][evidence.start:evidence.end], evidence.quote)
        self.assertEqual(evidence.quote.lower(), "hospitalized")

    def test_every_finding_has_evidence_and_confidence(self) -> None:
        for case in self.cases:
            for finding in review_case(case):
                self.assertTrue(finding.evidence, finding.code)
                self.assertGreater(finding.confidence, 0.0, finding.code)
                self.assertLessEqual(finding.confidence, 1.0, finding.code)
                json.dumps(finding.to_dict())

    def test_invalid_date_is_flagged_without_crashing(self) -> None:
        case = next(case for case in self.cases if case["case_id"].endswith("invalid-date"))
        self.assertEqual(
            self.keys(review_case(case)),
            {("INVALID_DATE", "events[0].onset_date")},
        )

    def test_negated_narrative_cues_not_flagged(self) -> None:
        for suffix in ("clean-negated-hospitalization", "clean-negated-death"):
            case = next(case for case in self.cases if case["case_id"].endswith(suffix))
            self.assertEqual(review_case(case), [], suffix)

    def test_document_cue_evidence_has_document_version_location_and_offsets(self) -> None:
        case = next(
            case
            for case in self.cases
            if case["case_id"].endswith("document-hospitalization-unrecorded")
        )
        findings = review_case(case)
        self.assertEqual(
            self.keys(findings),
            {("DOCUMENT_HOSPITALIZATION_UNRECORDED", "documents[1].text")},
        )
        finding = findings[0]
        self.assertEqual(finding.confidence, 0.6)
        evidence = finding.evidence[0]
        document = case["documents"][1]
        self.assertEqual(evidence.document_id, document["document_id"])
        self.assertEqual(evidence.version, 2)
        self.assertEqual(evidence.location, "text")
        self.assertEqual(evidence.quote, "hospitalized")
        self.assertEqual(document["text"][evidence.start:evidence.end], evidence.quote)

    def test_superseded_and_negated_document_cues_are_not_flagged(self) -> None:
        for suffix in ("clean-superseded-document-cue", "clean-negated-document-death"):
            case = next(case for case in self.cases if case["case_id"].endswith(suffix))
            self.assertEqual(review_case(case), [], suffix)

    def test_version_and_followup_order_findings_carry_two_sided_evidence(self) -> None:
        expectations = [
            (
                "document-version-order",
                "DOCUMENT_VERSION_ORDER",
                "documents[1]",
                {"documents[0].version", "documents[0].received_date", "documents[1].version", "documents[1].received_date"},
            ),
            (
                "version-date-order",
                "VERSION_DATE_ORDER",
                "versions[1]",
                {"versions[0].version", "versions[0].date", "versions[1].version", "versions[1].date"},
            ),
            (
                "followup-before-receipt",
                "FOLLOWUP_BEFORE_INITIAL_RECEIPT",
                "follow_ups[0]",
                {"follow_ups[0].received_date", "received_date"},
            ),
        ]
        for suffix, code, target, paths in expectations:
            case = next(case for case in self.cases if case["case_id"].endswith(suffix))
            findings = review_case(case)
            self.assertEqual(self.keys(findings), {(code, target)}, suffix)
            self.assertEqual({evidence.path for evidence in findings[0].evidence}, paths)

    def test_malformed_document_sections_do_not_crash_or_create_flags(self) -> None:
        case = deepcopy(next(case for case in self.cases if case["case_id"] == "SYN-001"))
        case["documents"] = [
            None,
            {"document_id": "DOC-X", "version": "bad", "text": "hospitalized"},
            {"document_id": "DOC-Y", "version": True, "received_date": "not-a-date", "text": "died"},
        ]
        case["versions"] = [None, {"version": "1", "date": "not-a-date"}]
        case["follow_ups"] = [None, {"follow_up_id": "FU-X", "received_date": "not-a-date"}]
        self.assertEqual(review_case(case), [])

    def test_timeline_and_label_checks_carry_two_sided_evidence(self) -> None:
        onset_case = next(
            case for case in self.cases if case["case_id"].endswith("onset-before-suspect-product")
        )
        findings = review_case(onset_case)
        self.assertEqual(
            self.keys(findings),
            {("ONSET_BEFORE_PRODUCT_START", "events[0]")},
        )
        self.assertEqual(findings[0].confidence, 0.7)
        self.assertEqual(
            {evidence.path for evidence in findings[0].evidence},
            {"events[0].onset_date", "products[0].start_date"},
        )

        label_case = next(
            case for case in self.cases if case["case_id"].endswith("label-version-stale")
        )
        findings = review_case(label_case)
        self.assertEqual(self.keys(findings), {("LABEL_VERSION_STALE", "products[0]")})
        self.assertEqual(
            {evidence.path for evidence in findings[0].evidence},
            {
                "products[0].label_version",
                "label_versions[0].version",
                "label_versions[0].effective_date",
            },
        )


if __name__ == "__main__":
    unittest.main()
