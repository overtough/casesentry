import json
import threading
import unittest
import urllib.error
import urllib.request

from casesentry.synthetic import generate_cases
from casesentry.web import ReviewStore, create_server


class ReviewStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cases = generate_cases()
        self.store = ReviewStore(self.cases)

    def test_lists_all_cases_without_expected_ground_truth(self) -> None:
        summaries = self.store.list_cases()
        self.assertEqual(len(summaries), len(self.cases))
        self.assertNotIn("_expected", json.dumps(summaries))
        self.assertEqual(self.store.get_case("SYN-001")["findings"], [])
        self.assertEqual(self.store.get_case("SYN-001")["summary"]["status"], "clean")

    def test_case_detail_hides_ground_truth(self) -> None:
        detail = self.store.get_case("SYN-001")
        self.assertIsNotNone(detail)
        self.assertNotIn("_expected", json.dumps(detail))
        self.assertEqual(detail["case"]["case_id"], "SYN-001")

    def test_action_accept_dismiss_reopen_and_audit(self) -> None:
        case_id = next(
            case["case_id"] for case in self.cases if case["case_id"].endswith("multi-issue")
        )
        detail = self.store.get_case(case_id)
        self.assertEqual(len(detail["findings"]), 3)
        self.assertEqual(detail["summary"]["status"], "needs_review")
        first = detail["findings"][0]

        updated = self.store.apply_action(
            case_id, first["code"], first["target"], "accepted"
        )
        self.assertEqual(updated["summary"]["accepted_count"], 1)
        self.assertEqual(updated["summary"]["open_count"], 2)

        self.store.apply_action(case_id, first["code"], first["target"], "dismissed")
        updated = self.store.apply_action(
            case_id,
            detail["findings"][1]["code"],
            detail["findings"][1]["target"],
            "accepted",
        )
        self.assertEqual(updated["summary"]["dismissed_count"], 1)
        self.assertEqual(updated["summary"]["accepted_count"], 1)

        reopened = self.store.apply_action(case_id, first["code"], first["target"], "open")
        self.assertEqual(reopened["summary"]["open_count"], 2)
        report = self.store.report()
        self.assertEqual(report["tool"], "CaseSentry")
        self.assertEqual(report["totals"]["accepted"], 1)
        self.assertEqual(report["totals"]["dismissed"], 0)
        self.assertEqual(len(report["cases"]), len(self.cases))
        self.assertEqual(len(report["audit_log"]), 4)

    def test_invalid_action_and_unknown_targets_are_rejected(self) -> None:
        case_id = next(
            case["case_id"] for case in self.cases if case["case_id"].endswith("multi-issue")
        )
        finding = self.store.get_case(case_id)["findings"][0]
        with self.assertRaises(ValueError):
            self.store.apply_action(case_id, finding["code"], finding["target"], "bogus")
        with self.assertRaises(KeyError):
            self.store.apply_action("NOPE", "X", "y", "accepted")
        with self.assertRaises(KeyError):
            self.store.apply_action(case_id, "X", "y", "accepted")
        self.assertIsNone(self.store.get_case("NOPE"))


class ReviewApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.server = create_server("127.0.0.1", 0, ReviewStore(generate_cases()))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def _request(self, path: str, method: str = "GET", payload: dict | None = None):
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            self.base + path, data=data, headers=headers, method=method
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()

    def test_home_page_and_case_list(self) -> None:
        status, content_type, body = self._request("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", content_type)
        self.assertIn(b"CaseSentry", body)

        status, content_type, body = self._request("/api/cases")
        self.assertEqual(status, 200)
        self.assertIn("application/json", content_type)
        payload = json.loads(body)
        self.assertEqual(len(payload["cases"]), len(generate_cases()))
        self.assertGreater(payload["totals"]["open"], 0)

    def test_case_detail_and_action_endpoint(self) -> None:
        _, _, body = self._request("/api/cases")
        cases = json.loads(body)["cases"]
        case_id = next(case["case_id"] for case in cases if case["status"] == "needs_review")
        detail = json.loads(self._request(f"/api/cases/{case_id}")[2])
        finding = detail["findings"][0]
        status, _, body = self._request(
            f"/api/cases/{case_id}/actions",
            method="POST",
            payload={
                "code": finding["code"],
                "target": finding["target"],
                "action": "accepted",
            },
        )
        self.assertEqual(status, 200)
        updated = json.loads(body)
        self.assertEqual(updated["summary"]["accepted_count"], 1)
        report = json.loads(self._request("/api/report")[2])
        self.assertEqual(report["totals"]["accepted"], 1)
        self.assertEqual(len(report["audit_log"]), 1)

    def test_unknown_paths_and_bad_payloads(self) -> None:
        with self.assertRaises(urllib.error.HTTPError) as error:
            self._request("/api/cases/NOPE")
        self.assertEqual(error.exception.code, 404)
        error.exception.close()
        with self.assertRaises(urllib.error.HTTPError) as error:
            self._request(
                "/api/cases/SYN-001/actions",
                method="POST",
                payload={"code": "X", "target": "y", "action": "bogus"},
            )
        self.assertEqual(error.exception.code, 400)
        error.exception.close()


if __name__ == "__main__":
    unittest.main()
