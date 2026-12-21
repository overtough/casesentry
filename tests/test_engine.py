import json
import unittest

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


if __name__ == "__main__":
    unittest.main()
