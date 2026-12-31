"""Offline mock of the Data Hub v2 Worker (/v2/search, /v2/items) for tests.

Replays the live response fixtures captured from Worker v2.1.1
(work/api-monetization/v2-market-specs/_live, copied into tests/fixtures).

Optional behaviours for edge-case tests:
  extra_rows={dataset: n}   add n synthetic rows (for pagination tests)
  fail_first=1              first search request answers 503 then recovers
  auth_mode="bearer"        require the matching auth header (401 otherwise)
"""

from __future__ import annotations

import json
import threading
import urllib.parse
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def load_fixtures() -> tuple[dict[str, list[dict]], dict[str, dict]]:
    searches: dict[str, list[dict]] = {}
    items: dict[str, dict] = {}
    for path in sorted(FIXTURES.glob("search_*_limit2.json")):
        body = json.loads(path.read_text(encoding="utf-8"))
        searches[body["dataset"]] = body.get("items") or []
    for path in sorted(FIXTURES.glob("item_*.json")):
        body = json.loads(path.read_text(encoding="utf-8"))
        item = body.get("item")
        if item:
            items[f"{body['dataset']}::{item['id']}"] = item
    return searches, items


def _synthetic_row(dataset: str, index: int) -> dict:
    day = date(2026, 12, 29) - timedelta(days=index % 60)
    return {
        "id": f"SYN-{dataset}-{index:05d}",
        "dataset": dataset,
        "published_at": day.isoformat(),
        "updated_at": None,
        "title": f"Synthetic {dataset} record {index} — merger agreement update",
        "category": "5.02" if dataset == "sec-8k" else "DE",
        "severity_or_status": "8-K" if dataset == "sec-8k" else "D",
        "source_key": f"SYN-{index:05d}",
        "archive_key": f"archives/{dataset}/2026-12.jsonl.gz",
        "summary_short": f"Synthetic {dataset} record {index} used for pagination tests.",
    }


def _synthetic_item(dataset: str, item_id: str) -> dict | None:
    if not item_id.startswith(f"SYN-{dataset}-"):
        return None
    row = _synthetic_row(dataset, int(item_id.rsplit("-", 1)[-1]))
    row["meta"] = {"test": True}
    return row


class MockState:
    def __init__(self, extra_rows: dict[str, int] | None = None, fail_first: int = 0, auth_mode: str = "bearer"):
        self.searches, self.items = load_fixtures()
        self.extra_rows = dict(extra_rows or {})
        self.fail_first = fail_first
        self.auth_mode = auth_mode
        self.request_log: list[dict] = []
        self.lock = threading.Lock()
        for dataset, count in self.extra_rows.items():
            self.searches.setdefault(dataset, [])
            self.searches[dataset] = list(self.searches[dataset]) + [
                _synthetic_row(dataset, i) for i in range(count)
            ]

    def rows_for(self, dataset: str) -> list[dict]:
        return list(self.searches.get(dataset) or [])

    def item_for(self, dataset: str, item_id: str) -> dict | None:
        item = self.items.get(f"{dataset}::{item_id}")
        if item is None:
            item = _synthetic_item(dataset, item_id)
        return item


def _make_handler(state: MockState):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silence
            pass

        def _send(self, status: int, body: dict):
            payload = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("content-length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _error(self, status: int, code: str, message: str):
            self._send(status, {"ok": False, "error": {"code": code, "message": message, "status": status}})

        def _auth_ok(self) -> bool:
            if state.auth_mode == "none":
                return True
            if state.auth_mode == "bearer":
                return self.headers.get("Authorization", "").startswith("Bearer ")
            if state.auth_mode == "x-zyla-secret":
                return bool(self.headers.get("X-Zyla-Secret"))
            if state.auth_mode == "rapidapi":
                return bool(self.headers.get("X-RapidAPI-Key")) and bool(self.headers.get("X-RapidAPI-Host"))
            return False

        def do_GET(self):  # noqa: N802
            parsed = urllib.parse.urlsplit(self.path)
            path = parsed.path
            query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            if path == "/__log":
                with state.lock:
                    self._send(200, {"ok": True, "requests": state.request_log})
                return
            with state.lock:
                state.request_log.append({"path": path, "query": {k: v[0] for k, v in query.items()}})
                if state.fail_first > 0 and "/search" in path:
                    state.fail_first -= 1
                    self._error(503, "v2_store_busy", "The search database is busy. Please retry shortly.")
                    return
            if not self._auth_ok():
                self._error(401, "unauthorized", "Missing or invalid proxy secret.")
                return

            parts = [p for p in path.split("/") if p]
            if len(parts) == 3 and parts[0] == "v2" and parts[2] == "search":
                dataset = parts[1]
                rows = state.rows_for(dataset)
                tokens = (query.get("q", [""])[0] or "").lower().split()
                since = query.get("since", [None])[0]
                until = query.get("until", [None])[0]
                category = (query.get("category", [""])[0] or "").lower()
                severity = (query.get("severity", [""])[0] or "").lower()
                filtered = []
                for row in rows:
                    haystack = " ".join(
                        str(row.get(k) or "") for k in ("title", "summary_short", "category", "severity_or_status")
                    ).lower()
                    if tokens and not all(tok in haystack for tok in tokens):
                        continue
                    if since and (row.get("published_at") or "") < since:
                        continue
                    if until and (row.get("published_at") or "") > until:
                        continue
                    if category and category not in str(row.get("category") or "").lower():
                        continue
                    if severity and severity not in str(row.get("severity_or_status") or "").lower():
                        continue
                    filtered.append(row)
                limit = max(1, min(int(query.get("limit", ["20"])[0]), 100))
                offset = max(0, int(query.get("offset", ["0"])[0]))
                page = filtered[offset : offset + limit]
                has_more = offset + len(page) < len(filtered)
                total = None
                total_capped = False
                if query.get("count", ["1"])[0] != "0":
                    n = len(filtered)
                    total_capped = n > 1000
                    total = 1000 if total_capped else n
                self._send(
                    200,
                    {
                        "ok": True,
                        "dataset": dataset,
                        "query": {"q": query.get("q", [None])[0], "limit": limit, "offset": offset},
                        "count": len(page),
                        "total": total,
                        "total_capped": total_capped,
                        "has_more": has_more,
                        "pagination": {
                            "total": total,
                            "total_capped": total_capped,
                            "limit": limit,
                            "offset": offset,
                            "returned": len(page),
                            "has_more": has_more,
                        },
                        "items": page,
                    },
                )
                return

            if len(parts) >= 4 and parts[0] == "v2" and parts[2] == "items":
                dataset = parts[1]
                item_id = urllib.parse.unquote("/".join(parts[3:]))
                item = state.item_for(dataset, item_id)
                if item is None:
                    self._error(404, "item_not_found", f'No item "{item_id}" in dataset "{dataset}".')
                    return
                self._send(200, {"ok": True, "dataset": dataset, "item": item})
                return

            self._error(404, "not_found", f"No mock route for {path}")

    return Handler


class MockDataHub:
    """Context manager that runs the mock server on 127.0.0.1."""

    def __init__(self, **kwargs):
        self.state = MockState(**kwargs)
        self.httpd: ThreadingHTTPServer | None = None
        self.thread: threading.Thread | None = None

    @property
    def base_url(self) -> str:
        host, port = self.httpd.server_address[:2]
        return f"http://{host}:{port}"

    def __enter__(self):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(self.state))
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *exc):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
        return False
