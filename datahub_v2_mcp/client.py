"""Stdlib-only HTTP client for the Data Hub v2 search API (Worker v2.1.1 / Turso)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .config import Config

MAX_PAGE_SIZE = 100  # API caps limit at 100
RETRY_STATUSES = {429, 500, 502, 503, 504}


class DataHubError(RuntimeError):
    def __init__(self, message: str, *, status: int | None = None, code: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code


def _clean_params(params: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, bool):
            out[key] = "1" if value else "0"
        else:
            text = str(value).strip()
            if text != "":
                out[key] = text
    return out


class DataHubClient:
    def __init__(self, config: Config):
        self.config = config

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "User-Agent": "datahub-v2-mcp/0.1 (+https://github.com/big-storage)",
        }
        key = self.config.api_key
        if self.config.style == "rapidapi":
            headers["X-RapidAPI-Key"] = key
            headers["X-RapidAPI-Host"] = self.config.rapidapi_host
        elif self.config.style == "x-zyla-secret":
            headers["X-Zyla-Secret"] = key
        else:
            headers["Authorization"] = "Bearer " + key
        return headers

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict:
        if not self.config.api_key:
            raise DataHubError(
                "DATAHUB_API_KEY is not set. Get a key at "
                + self.config.subscribe_url,
                code="missing_api_key",
            )
        url = self.config.base_url + path
        if params:
            query = urllib.parse.urlencode(_clean_params(params))
            if query:
                url += "?" + query
        request = urllib.request.Request(url, headers=self._headers(), method="GET")
        attempts = 3
        last_error: Exception | None = None
        for attempt in range(1, attempts + 1):
            try:
                with urllib.request.urlopen(request, timeout=self.config.timeout) as response:
                    raw = response.read().decode("utf-8", errors="replace")
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as err:
                status = err.code
                body: dict = {}
                try:
                    body = json.loads(err.read().decode("utf-8", errors="replace") or "{}")
                except Exception:  # noqa: BLE001
                    body = {}
                error = body.get("error") if isinstance(body, dict) else None
                error = error if isinstance(error, dict) else {}
                last_error = DataHubError(
                    str(error.get("message") or f"HTTP {status} from {path}"),
                    status=status,
                    code=error.get("code"),
                )
                if status in RETRY_STATUSES and attempt < attempts:
                    time.sleep(1.0 * attempt)
                    continue
                raise last_error from None
            except (urllib.error.URLError, TimeoutError, OSError) as err:
                last_error = DataHubError(f"Network error calling {path}: {err}")
                if attempt < attempts:
                    time.sleep(1.0 * attempt)
                    continue
                raise last_error from None
        raise last_error or DataHubError("Unknown Data Hub API error")

    def search(
        self,
        dataset: str,
        *,
        q: str | None = None,
        since: str | None = None,
        until: str | None = None,
        category: str | None = None,
        severity: str | None = None,
        limit: int = 20,
        offset: int = 0,
        count: bool = True,
    ) -> dict:
        limit = max(1, min(int(limit), MAX_PAGE_SIZE))
        offset = max(0, min(int(offset), 100000))
        return self._get(
            f"/v2/{dataset}/search",
            {
                "q": q,
                "since": since,
                "until": until,
                "category": category,
                "severity": severity,
                "limit": limit,
                "offset": offset,
                "count": "1" if count else "0",
            },
        )

    def search_all(
        self,
        dataset: str,
        *,
        q: str | None = None,
        since: str | None = None,
        until: str | None = None,
        category: str | None = None,
        severity: str | None = None,
        limit: int = 10,
        offset: int = 0,
    ) -> tuple[list[dict], dict]:
        limit = max(1, int(limit))
        offset = max(0, min(int(offset), 100000))
        items: list[dict] = []
        total: int | None = None
        total_capped = False
        has_more = False
        cursor = offset
        remaining = limit
        first = True
        while remaining > 0:
            page_size = min(MAX_PAGE_SIZE, remaining)
            body = self.search(
                dataset,
                q=q,
                since=since,
                until=until,
                category=category,
                severity=severity,
                limit=page_size,
                offset=cursor,
                count=first,
            )
            page_items = body.get("items") or []
            if first:
                total = body.get("total")
                total_capped = bool(body.get("total_capped"))
                first = False
            items.extend(page_items)
            has_more = bool(body.get("has_more"))
            cursor += len(page_items)
            remaining -= len(page_items)
            if not page_items or not has_more or len(page_items) < page_size:
                break
        meta = {
            "dataset": dataset,
            "total": total,
            "total_capped": total_capped,
            "returned": len(items),
            "has_more": has_more,
        }
        return items, meta

    def get_item(self, dataset: str, item_id: str) -> dict | None:
        quoted = urllib.parse.quote(str(item_id), safe="")
        try:
            body = self._get(f"/v2/{dataset}/items/{quoted}")
        except DataHubError as err:
            if err.status == 404:
                return None
            raise
        item = body.get("item")
        return item if isinstance(item, dict) else None

    def stats(self) -> dict:
        return self._get("/v2/stats")
