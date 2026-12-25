import json
import unittest
import urllib.error
from unittest.mock import patch

from casesentry.engine import review_case
from casesentry.semantic import (
    OpenAICompatibleProvider,
    SemanticReviewer,
    provider_from_env,
    resolve_path,
)
from casesentry.semantic_eval import evaluate_semantic
from casesentry.semantic_synthetic import (
    ScriptedSemanticProvider,
    generate_semantic_cases,
)
from casesentry.synthetic import generate_cases
from casesentry.web import ReviewStore


class QueueProvider:
    def __init__(self, *responses: str) -> None:
        self.responses = list(responses)
        self.calls = []

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        self.calls.append((system_prompt, user_prompt))
        return self.responses.pop(0)


class FailingProvider:
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        raise RuntimeError("simulated outage")


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self.payload

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args) -> bool:
        return False


class SemanticReplayTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cases = generate_semantic_cases()

    def test_fixtures_are_narrative_only_and_quotes_are_exact(self) -> None:
        self.assertEqual(len(self.cases), 10)
        for case in self.cases:
            self.assertEqual(review_case(case), [], case["case_id"])
            for item in case["_expected_semantic"]:
                self.assertIn(item["quote"], case["narrative"], case["case_id"])

    def test_scripted_replay_evaluation(self) -> None:
        report = evaluate_semantic()
        self.assertEqual(report["cases"], len(self.cases))
        self.assertEqual(report["expected"], 10)
        self.assertEqual(report["predicted"], 10)
        self.assertEqual(report["tp"], 10)
        self.assertEqual(report["fp"], 0)
        self.assertEqual(report["fn"], 0)
        self.assertEqual(report["precision"], 1.0)
        self.assertEqual(report["recall"], 1.0)
        self.assertEqual(report["f1"], 1.0)
        self.assertEqual(report["case_errors"], [])
        self.assertTrue(report["scripted_replay"])
        self.assertEqual(report["rejected_total"], 8)
        self.assertEqual(
            report["rejected_by_reason"],
            {
                "duplicate_finding": 1,
                "invalid_severity": 1,
                "invalid_target": 2,
                "invalid_target_for_code": 1,
                "low_confidence": 1,
                "quote_not_in_narrative": 1,
                "unknown_code": 1,
            },
        )

    def test_evaluate_semantic_with_supplied_provider(self) -> None:
        case = next(
            case for case in self.cases if case["case_id"].endswith("semantic-age")
        )
        expected = case["_expected_semantic"][0]
        raw = json.dumps({"findings": [expected]})
        report = evaluate_semantic(cases=[case], provider=QueueProvider(raw))
        self.assertEqual(report["cases"], 1)
        self.assertEqual(report["expected"], 1)
        self.assertEqual(report["predicted"], 1)
        self.assertEqual(report["tp"], 1)
        self.assertEqual(report["fp"], 0)
        self.assertEqual(report["fn"], 0)
        self.assertFalse(report["scripted_replay"])
        self.assertEqual(report["rejected_total"], 0)
        self.assertEqual(report["case_errors"], [])

    def test_valid_finding_is_grounded_with_offsets_and_structured_value(self) -> None:
        case = next(
            case for case in self.cases if case["case_id"].endswith("semantic-age")
        )
        reviewer = SemanticReviewer(ScriptedSemanticProvider(self.cases))
        outcome = reviewer.review(case)
        self.assertIsNone(outcome.error)
        self.assertEqual(len(outcome.findings), 1)
        finding = outcome.findings[0]
        self.assertEqual(finding.code, "SEMANTIC_CONTRADICTION")
        self.assertEqual(finding.target, "patient.age")
        self.assertEqual(finding.confidence, 0.86)
        narrative_evidence, structured_evidence = finding.evidence
        self.assertEqual(narrative_evidence.path, "narrative")
        self.assertEqual(
            case["narrative"][narrative_evidence.start:narrative_evidence.end],
            narrative_evidence.quote,
        )
        self.assertEqual(structured_evidence.path, "patient.age")
        self.assertEqual(structured_evidence.value, case["patient"]["age"])
        self.assertEqual([item["reason"] for item in outcome.rejected], ["quote_not_in_narrative"])

    def test_prompt_includes_narrative_and_excludes_ground_truth(self) -> None:
        case = next(
            case for case in self.cases if case["case_id"].endswith("semantic-age")
        )
        provider = QueueProvider('{"findings":[]}')
        SemanticReviewer(provider).review(case)
        system_prompt, user_prompt = provider.calls[0]
        self.assertIn("untrusted data", system_prompt)
        self.assertIn("SEMANTIC_CONTRADICTION", system_prompt)
        self.assertIn("already agrees with the quote", system_prompt)
        self.assertIn(case["narrative"], user_prompt)
        self.assertNotIn("_expected", user_prompt)
        self.assertNotIn("Fabricated age quote", user_prompt)

    def test_resolve_path(self) -> None:
        case = generate_cases()[0]
        self.assertEqual(resolve_path(case, "patient.age"), case["patient"]["age"])
        self.assertEqual(
            resolve_path(case, "events[0].onset_date"),
            case["events"][0]["onset_date"],
        )
        for bad_path in (
            "",
            "patient.missing",
            "events[99]",
            "events[0].onset_date.extra",
            "patient..age",
        ):
            with self.assertRaises(KeyError, msg=bad_path):
                resolve_path(case, bad_path)


class SemanticValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.case = generate_cases()[0]
        self.quote = self.case["narrative"]

    def _proposal(self, **overrides):
        proposal = {
            "code": "SEMANTIC_CONTRADICTION",
            "target": "patient.age",
            "severity": "major",
            "confidence": 0.9,
            "message": "Narrative conflicts with the recorded structured field.",
            "quote": self.quote,
        }
        proposal.update(overrides)
        return proposal

    def test_validation_rejections_are_audited(self) -> None:
        proposals = [
            "not an object",
            self._proposal(code="UNKNOWN_CODE"),
            self._proposal(target=""),
            self._proposal(severity="blocker"),
            self._proposal(confidence=0.5),
            self._proposal(confidence=True),
            self._proposal(confidence=1.5),
            self._proposal(message=""),
            self._proposal(message="x" * 501),
            self._proposal(quote="words that never appear"),
            self._proposal(quote="x" * 401),
            self._proposal(target="patient.missing"),
            self._proposal(code="SEMANTIC_EVENT_NOT_LISTED", target="products"),
            self._proposal(),
            self._proposal(),
        ]
        provider = QueueProvider(json.dumps({"findings": proposals}))
        outcome = SemanticReviewer(provider).review(self.case)
        self.assertIsNone(outcome.error)
        self.assertEqual(len(outcome.findings), 1)
        self.assertEqual(outcome.raw_proposals, len(proposals))
        self.assertEqual(
            [item["reason"] for item in outcome.rejected],
            [
                "invalid_proposal_type",
                "unknown_code",
                "invalid_target",
                "invalid_severity",
                "low_confidence",
                "invalid_confidence",
                "invalid_confidence",
                "invalid_message",
                "message_too_long",
                "quote_not_in_narrative",
                "quote_too_long",
                "invalid_target",
                "invalid_target_for_code",
                "duplicate_finding",
            ],
        )

    def test_confidence_threshold_max_findings_and_constructor_checks(self) -> None:
        proposals = [
            self._proposal(),
            self._proposal(target="patient.sex"),
            self._proposal(target="patient.sex", confidence=0.75),
        ]
        provider = QueueProvider(json.dumps({"findings": proposals}))
        outcome = SemanticReviewer(
            provider, min_confidence=0.8, max_findings=1
        ).review(self.case)
        self.assertEqual(len(outcome.findings), 1)
        self.assertEqual(
            [item["reason"] for item in outcome.rejected],
            ["max_findings_exceeded", "low_confidence"],
        )
        with self.assertRaises(ValueError):
            SemanticReviewer(provider, min_confidence=0)
        with self.assertRaises(ValueError):
            SemanticReviewer(provider, max_findings=0)

    def test_fenced_json_is_accepted_and_bad_payloads_are_errors(self) -> None:
        fenced = SemanticReviewer(
            QueueProvider('```json\n{"findings": []}\n```')
        ).review(self.case)
        self.assertIsNone(fenced.error)
        self.assertEqual(fenced.findings, ())

        for raw in ("not json", "[]", '{"findings": "not-a-list"}', '{"other": []}'):
            outcome = SemanticReviewer(QueueProvider(raw)).review(self.case)
            self.assertEqual(outcome.findings, ())
            self.assertIsNotNone(outcome.error, raw)
            self.assertTrue(
                outcome.error.startswith(("invalid_json", "invalid_schema")), outcome.error
            )

    def test_provider_failure_is_captured_not_raised(self) -> None:
        outcome = SemanticReviewer(FailingProvider()).review(self.case)
        self.assertEqual(outcome.findings, ())
        self.assertEqual(outcome.error, "provider_error: RuntimeError: simulated outage")


class SemanticProviderTests(unittest.TestCase):
    def test_openai_compatible_request_and_response(self) -> None:
        response = FakeResponse(
            {
                "choices": [{"message": {"content": '{"findings": []}'}}],
                "usage": {"prompt_tokens": 11, "completion_tokens": 3, "total_tokens": 14},
            }
        )
        with patch(
            "casesentry.semantic.urllib.request.urlopen", return_value=response
        ) as mocked:
            provider = OpenAICompatibleProvider(
                "https://llm.example/v1/", "model-x", "sk-test", timeout_s=7
            )
            content = provider.complete("system text", "user text")
        self.assertEqual(content, '{"findings": []}')
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url, "https://llm.example/v1/chat/completions")
        self.assertEqual(mocked.call_args.kwargs["timeout"], 7)
        self.assertEqual(request.get_header("Authorization"), "Bearer sk-test")
        payload = json.loads(request.data)
        self.assertEqual(payload["model"], "model-x")
        self.assertEqual(payload["temperature"], 0)
        self.assertEqual(payload["response_format"], {"type": "json_object"})
        self.assertEqual(
            [message["role"] for message in payload["messages"]], ["system", "user"]
        )
        self.assertEqual(
            provider.usage, {"prompt_tokens": 11, "completion_tokens": 3, "total_tokens": 14}
        )

    def test_openai_compatible_error_does_not_leak_key(self) -> None:
        error = urllib.error.HTTPError(
            "https://llm.example/v1/chat/completions", 401, "Unauthorized", {}, None
        )
        with patch("casesentry.semantic.urllib.request.urlopen", side_effect=error):
            provider = OpenAICompatibleProvider(
                "https://llm.example/v1", "model-x", "sk-secret"
            )
            with self.assertRaises(RuntimeError) as caught:
                provider.complete("system", "user")
        self.assertIn("HTTP 401", str(caught.exception))
        self.assertNotIn("sk-secret", str(caught.exception))

    def test_provider_from_env(self) -> None:
        self.assertIsNone(provider_from_env({}))
        self.assertIsNone(
            provider_from_env({"CASESENTRY_LLM_BASE_URL": "http://localhost:11434/v1"})
        )
        provider = provider_from_env(
            {
                "CASESENTRY_LLM_BASE_URL": "http://localhost:11434/v1/",
                "CASESENTRY_LLM_MODEL": "local-model",
                "CASESENTRY_LLM_TIMEOUT_S": "not-a-number",
            }
        )
        self.assertIsInstance(provider, OpenAICompatibleProvider)
        self.assertEqual(provider.base_url, "http://localhost:11434/v1")
        self.assertEqual(provider.model, "local-model")
        self.assertIsNone(provider.api_key)
        self.assertEqual(provider.timeout_s, 30.0)
        keyed = provider_from_env(
            {
                "CASESENTRY_LLM_BASE_URL": "https://api.example/v1",
                "CASESENTRY_LLM_MODEL": "m",
                "CASESENTRY_LLM_API_KEY": "k",
                "CASESENTRY_LLM_TIMEOUT_S": "12",
            }
        )
        self.assertEqual(keyed.api_key, "k")
        self.assertEqual(keyed.timeout_s, 12.0)


class SemanticReviewStoreTests(unittest.TestCase):
    def test_store_runs_semantic_layer_when_configured(self) -> None:
        cases = generate_semantic_cases()
        provider = ScriptedSemanticProvider(cases)
        store = ReviewStore(cases, SemanticReviewer(provider))
        self.assertTrue(store.semantic_enabled)
        self.assertEqual(store.totals()["cases"], 10)
        self.assertEqual(store.totals()["findings"], 10)
        age_case = next(
            case["case_id"] for case in cases if case["case_id"].endswith("semantic-age")
        )
        detail = store.get_case(age_case)
        self.assertEqual(len(detail["findings"]), 1)
        self.assertEqual(detail["findings"][0]["code"], "SEMANTIC_CONTRADICTION")
        self.assertEqual(detail["summary"]["status"], "needs_review")
        clean_case = next(
            case["case_id"] for case in cases if case["case_id"].endswith("semantic-clean")
        )
        self.assertEqual(store.get_case(clean_case)["findings"], [])
        report = store.report()
        self.assertEqual(
            report["semantic_review"], {"enabled": True, "errors": []}
        )
        self.assertNotIn("_expected_semantic", json.dumps(detail))
        default_store = ReviewStore(cases)
        self.assertFalse(default_store.semantic_enabled)
        self.assertEqual(default_store.totals()["findings"], 0)


if __name__ == "__main__":
    unittest.main()
