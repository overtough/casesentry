"""Local reviewer UI and JSON API for CaseSentry (standard library only)."""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from typing import Any
from urllib.parse import unquote, urlparse

from .engine import review_case
from .semantic import SemanticReviewer, provider_from_env
from .synthetic import generate_cases

_INDEX = Path(__file__).with_name("static") / "index.html"
_SEVERITY_RANK = {"critical": 3, "major": 2, "minor": 1}
_VALID_ACTIONS = {"accepted", "dismissed", "open"}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class ReviewStore:
    """In-memory review state for the synthetic demo cases."""

    def __init__(
        self,
        cases: list[dict[str, Any]] | None = None,
        semantic_reviewer: SemanticReviewer | None = None,
    ) -> None:
        source = cases if cases is not None else generate_cases()
        self.semantic_reviewer = semantic_reviewer
        self._lock = threading.RLock()
        self._order: list[str] = []
        self._cases: dict[str, dict[str, Any]] = {}
        self._findings: dict[str, list[dict[str, Any]]] = {}
        self._decisions: dict[str, dict[str, str]] = {}
        self._audit: list[dict[str, str]] = []
        self._semantic_errors: dict[str, str] = {}

        for case in source:
            case_id = str(case.get("case_id", ""))
            if not case_id:
                continue
            self._order.append(case_id)
            public_case = deepcopy(case)
            public_case.pop("_expected", None)
            public_case.pop("_expected_semantic", None)
            self._cases[case_id] = public_case
            findings = [finding.to_dict() for finding in review_case(case)]
            if semantic_reviewer is not None:
                outcome = semantic_reviewer.review(case)
                findings.extend(finding.to_dict() for finding in outcome.findings)
                if outcome.error:
                    self._semantic_errors[case_id] = outcome.error
            self._findings[case_id] = findings
            self._decisions[case_id] = {}

    @property
    def semantic_enabled(self) -> bool:
        return self.semantic_reviewer is not None

    @staticmethod
    def _key(code: str, target: str) -> str:
        return f"{code}|{target}"

    @staticmethod
    def _severity_rank(severity: str) -> int:
        return _SEVERITY_RANK.get(severity, 0)

    def _summary(self, case_id: str) -> dict[str, Any]:
        findings = self._findings[case_id]
        decisions = self._decisions[case_id]
        accepted = dismissed = open_count = 0
        highest = ""
        for finding in findings:
            status = decisions.get(self._key(finding["code"], finding["target"]), "open")
            if status == "accepted":
                accepted += 1
            elif status == "dismissed":
                dismissed += 1
            else:
                open_count += 1
            if self._severity_rank(finding["severity"]) > self._severity_rank(highest):
                highest = finding["severity"]

        if not findings:
            status = "clean"
        elif open_count:
            status = "needs_review"
        else:
            status = "resolved"

        case = self._cases[case_id]
        patient = case.get("patient") if isinstance(case.get("patient"), dict) else {}
        events = case.get("events") if isinstance(case.get("events"), list) else []
        terms = [
            str(event.get("term"))
            for event in events
            if isinstance(event, dict) and event.get("term")
        ]
        return {
            "case_id": case_id,
            "age": patient.get("age"),
            "sex": patient.get("sex"),
            "event_terms": terms,
            "received_date": case.get("received_date"),
            "finding_count": len(findings),
            "open_count": open_count,
            "accepted_count": accepted,
            "dismissed_count": dismissed,
            "status": status,
            "highest_severity": highest,
        }

    def list_cases(self) -> list[dict[str, Any]]:
        with self._lock:
            return [self._summary(case_id) for case_id in self._order]

    def totals(self) -> dict[str, Any]:
        with self._lock:
            summaries = [self._summary(case_id) for case_id in self._order]
        return {
            "cases": len(summaries),
            "findings": sum(item["finding_count"] for item in summaries),
            "open": sum(item["open_count"] for item in summaries),
            "accepted": sum(item["accepted_count"] for item in summaries),
            "dismissed": sum(item["dismissed_count"] for item in summaries),
            "clean_cases": sum(1 for item in summaries if item["status"] == "clean"),
        }

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        with self._lock:
            if case_id not in self._cases:
                return None
            decisions = self._decisions[case_id]
            findings: list[dict[str, Any]] = []
            for finding in self._findings[case_id]:
                key = self._key(finding["code"], finding["target"])
                decorated = deepcopy(finding)
                decorated["decision_key"] = key
                decorated["decision"] = decisions.get(key, "open")
                findings.append(decorated)
            return {
                "case": deepcopy(self._cases[case_id]),
                "findings": findings,
                "summary": self._summary(case_id),
            }

    def apply_action(
        self, case_id: str, code: str, target: str, action: str
    ) -> dict[str, Any]:
        """Record a reviewer decision. Raises ValueError/KeyError on bad input."""
        if action not in _VALID_ACTIONS:
            raise ValueError(f"Unsupported action: {action}")
        with self._lock:
            if case_id not in self._cases:
                raise KeyError(case_id)
            if not any(
                finding["code"] == code and finding["target"] == target
                for finding in self._findings[case_id]
            ):
                raise KeyError(f"{code}|{target}")
            key = self._key(code, target)
            if action == "open":
                self._decisions[case_id].pop(key, None)
            else:
                self._decisions[case_id][key] = action
            self._audit.append(
                {
                    "at": _utc_now(),
                    "case_id": case_id,
                    "code": code,
                    "target": target,
                    "action": action,
                }
            )
            detail = self.get_case(case_id)
        assert detail is not None
        return detail

    def report(self) -> dict[str, Any]:
        with self._lock:
            cases: list[dict[str, Any]] = []
            for case_id in self._order:
                detail = self.get_case(case_id)
                if detail is None:
                    continue
                cases.append(
                    {
                        "case_id": case_id,
                        "summary": detail["summary"],
                        "case": detail["case"],
                        "findings": detail["findings"],
                    }
                )
            return {
                "tool": "CaseSentry",
                "report_version": 1,
                "generated_at": _utc_now(),
                "fixture": "synthetic",
                "note": "Synthetic fixture review. Decision support only; not for clinical use.",
                "totals": self.totals(),
                "semantic_review": {
                    "enabled": self.semantic_enabled,
                    "errors": [
                        {"case_id": case_id, "error": error}
                        for case_id, error in sorted(self._semantic_errors.items())
                    ],
                },
                "cases": cases,
                "audit_log": list(self._audit),
            }


class CaseSentryHandler(BaseHTTPRequestHandler):
    server_version = "CaseSentry/0.3"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    @property
    def store(self) -> ReviewStore:
        return self.server.store  # type: ignore[attr-defined]

    def _send(self, status: int, payload: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _json(self, status: int, payload: Any) -> None:
        self._send(status, json.dumps(payload).encode("utf-8"), "application/json; charset=utf-8")

    def _read_json(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Invalid Content-Length") from exc
        if length <= 0 or length > 100_000:
            raise ValueError("Request body must be between 1 and 100000 bytes")
        data = json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        return data

    def do_GET(self) -> None:
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path == "/":
            try:
                page = _INDEX.read_bytes()
            except OSError:
                self._json(500, {"error": "Reviewer page not found"})
                return
            self._send(200, page, "text/html; charset=utf-8")
            return
        if path == "/api/cases":
            self._json(
                200,
                {
                    "cases": self.store.list_cases(),
                    "totals": self.store.totals(),
                    "semantic_enabled": self.store.semantic_enabled,
                },
            )
            return
        if path == "/api/report":
            self._json(200, self.store.report())
            return
        prefix = "/api/cases/"
        if path.startswith(prefix):
            case_id = unquote(path[len(prefix):])
            if not case_id or "/" in case_id:
                self._json(404, {"error": "Not found"})
                return
            detail = self.store.get_case(case_id)
            if detail is None:
                self._json(404, {"error": "Case not found"})
                return
            self._json(200, detail)
            return
        self._json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path.rstrip("/")
        prefix = "/api/cases/"
        suffix = "/actions"
        if path.startswith(prefix) and path.endswith(suffix):
            case_id = unquote(path[len(prefix):-len(suffix)])
            if not case_id or "/" in case_id:
                self._json(404, {"error": "Not found"})
                return
            try:
                body = self._read_json()
                code = str(body.get("code", ""))
                target = str(body.get("target", ""))
                action = str(body.get("action", ""))
                if not code or not target:
                    raise ValueError("code and target are required")
                detail = self.store.apply_action(case_id, code, target, action)
            except KeyError as exc:
                self._json(404, {"error": f"Not found: {exc}"})
                return
            except ValueError as exc:
                self._json(400, {"error": str(exc)})
                return
            self._json(200, detail)
            return
        self._json(404, {"error": "Not found"})


def create_server(
    host: str = "127.0.0.1", port: int = 8000, store: ReviewStore | None = None
) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer((host, port), CaseSentryHandler)
    httpd.store = store if store is not None else ReviewStore()  # type: ignore[attr-defined]
    return httpd


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Run the local CaseSentry reviewer UI on synthetic demo cases."
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    provider = provider_from_env()
    semantic_reviewer = SemanticReviewer(provider) if provider is not None else None
    store = ReviewStore(semantic_reviewer=semantic_reviewer)
    server = create_server(args.host, args.port, store=store)
    print(f"CaseSentry reviewer UI: http://{args.host}:{server.server_port}")
    if semantic_reviewer is not None:
        print(f"Semantic layer: enabled ({provider.model})")
    else:
        print(
            "Semantic layer: disabled (set CASESENTRY_LLM_BASE_URL and "
            "CASESENTRY_LLM_MODEL to enable)"
        )
    print("Synthetic fixtures only — decision support; human review required. Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
