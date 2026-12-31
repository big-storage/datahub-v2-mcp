"""Data Hub v2 MCP server — 5 domains, 7 tools, stdio transport.

Live mode needs the DATAHUB_API_KEY environment variable (RapidAPI key by default).
Without a key the server answers from a small built-in demo sample and shows the
subscription link, so clients can try the tools before subscribing.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Annotated, Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from . import __version__
from .catalog import COVERAGE, DATASETS, DOMAINS, FRESHNESS, TOOL_NAMES, TOTAL_RECORDS
from .client import DataHubClient, DataHubError
from .config import Config, load_config
from .demo_data import DEMO_SAMPLES

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_LIMIT = 50
MIN_LIMIT = 1

READ_ONLY = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=True,
)

SERVER_INSTRUCTIONS = (
    "Data Hub v2 MCP — full-text search over 860,620 US public records (2024-01-01..2026-12-29, "
    "updated daily) in 10 datasets across 5 domains: cybersecurity-intel (CISA KEV + NVD CVE), "
    "clinical-trials, sec-filings (EDGAR 8-K + Form D), federal-register, and "
    "safety-recalls-shortages (openFDA recalls & drug shortages, CPSC recalls, EU Safety Gate). "
    "Call datahub_list_datasets first to see dataset fields, example ids and filters. "
    "Live queries need the DATAHUB_API_KEY environment variable; without it every search returns "
    "a small built-in demo sample plus the subscription link."
)


# ---------------------------------------------------------------------------
# validation / helpers
# ---------------------------------------------------------------------------
def _check_limit_offset(limit: int, offset: int) -> tuple[int, int]:
    if not isinstance(limit, int) or isinstance(limit, bool) or not (MIN_LIMIT <= limit <= MAX_LIMIT):
        raise ValueError(f'"limit" must be an integer between {MIN_LIMIT} and {MAX_LIMIT}.')
    if not isinstance(offset, int) or isinstance(offset, bool) or not (0 <= offset <= 100000):
        raise ValueError('"offset" must be an integer between 0 and 100000.')
    return limit, offset


def _validate_dates(since: str | None, until: str | None) -> tuple[str | None, str | None]:
    out: list[str | None] = []
    for field, value in (("since", since), ("until", until)):
        if value is None:
            out.append(None)
            continue
        text = str(value).strip()
        if not text:
            out.append(None)
            continue
        if not DATE_RE.match(text):
            raise ValueError(f'Invalid "{field}" value "{text}". Expected YYYY-MM-DD.')
        try:
            datetime.strptime(text, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f'Invalid "{field}" date "{text}". Expected a real calendar date YYYY-MM-DD.')
        out.append(text)
    if out[0] and out[1] and out[0] > out[1]:
        raise ValueError(f'"since" ({out[0]}) must be on or before "until" ({out[1]}).')
    return out[0], out[1]


def _validate_dataset(dataset: str, allowed: list[str], field: str = "dataset") -> str:
    value = str(dataset or "").strip()
    if value not in allowed:
        raise ValueError(f'Invalid "{field}" value "{dataset}". Allowed: {", ".join(allowed)}.')
    return value


def _error_response(err: Exception, *, mode: str = "live", extra: dict | None = None) -> dict[str, Any]:
    body: dict[str, Any] = {"ok": False, "mode": mode, "error": {"code": "invalid_parameter", "message": str(err)}}
    if extra:
        body.update(extra)
    return body


def _api_error_response(err: DataHubError, subscribe_url: str) -> dict[str, Any]:
    hint = {
        401: "The API key was rejected or missing. Check DATAHUB_API_KEY (and DATAHUB_API_STYLE).",
        403: "The subscription may not include this endpoint. Check the plan on the listing page.",
        429: "Rate limit reached — retry shortly.",
    }.get(err.status or 0, "The Data Hub API is temporarily unavailable — retry shortly.")
    return {
        "ok": False,
        "mode": "live",
        "error": {"code": err.code or "api_error", "status": err.status, "message": str(err)},
        "hint": hint,
        "subscribe_url": subscribe_url,
    }


def _demo_search(
    datasets: list[str],
    *,
    config: Config,
    q: str | None,
    since: str | None,
    until: str | None,
    category: str | None,
    severity: str | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    tokens = [t.lower() for t in str(q or "").split() if t.strip()]
    matched: list[dict] = []
    for ds in datasets:
        for rec in DEMO_SAMPLES.get(ds, []):
            haystack = " ".join(
                str(rec.get(k) or "") for k in ("title", "summary_short", "category", "severity_or_status")
            ).lower()
            if tokens and not all(tok in haystack for tok in tokens):
                continue
            if since and (rec.get("published_at") or "") < since:
                continue
            if until and (rec.get("published_at") or "") > until:
                continue
            if category and category.lower() not in str(rec.get("category") or "").lower():
                continue
            if severity and severity.lower() not in str(rec.get("severity_or_status") or "").lower():
                continue
            matched.append(rec)
    page = matched[offset : offset + limit]
    body: dict[str, Any] = {
        "ok": False,
        "mode": "demo",
        "notice": (
            "DATAHUB_API_KEY is not set — live search is disabled and this response contains only "
            f"built-in demo records ({sum(len(v) for v in DEMO_SAMPLES.values())} total across 10 datasets). "
            f"Set DATAHUB_API_KEY to query {TOTAL_RECORDS:,} live records (3-year coverage)."
        ),
        "subscribe_url": config.subscribe_url,
        "env": "DATAHUB_API_KEY",
        "datasets": datasets,
        "query": {"q": q, "since": since, "until": until, "category": category, "severity": severity, "limit": limit, "offset": offset},
        "count": len(page),
        "total": len(matched),
        "has_more": offset + len(page) < len(matched),
        "items": page,
    }
    if not page:
        body["hint"] = "No demo record matched. Demo mode only ships 20 sample records; set DATAHUB_API_KEY for live search."
    return body


def _run_search(
    datasets: list[str],
    *,
    q: str | None,
    since: str | None,
    until: str | None,
    category: str | None,
    severity: str | None,
    limit: int,
    offset: int,
    category_per_dataset: dict[str, str | None] | None = None,
    severity_per_dataset: dict[str, str | None] | None = None,
) -> dict[str, Any]:
    try:
        limit, offset = _check_limit_offset(limit, offset)
        since_v, until_v = _validate_dates(since, until)
    except ValueError as err:
        return _error_response(err)
    q_v = str(q).strip() if q is not None and str(q).strip() else None
    if q_v and len(q_v) > 200:
        return _error_response(ValueError('"query" must be 200 characters or fewer.'))
    cat_v = str(category).strip() if category is not None and str(category).strip() else None
    sev_v = str(severity).strip() if severity is not None and str(severity).strip() else None

    config = load_config()
    if not config.has_key:
        return _demo_search(
            datasets,
            config=config,
            q=q_v,
            since=since_v,
            until=until_v,
            category=cat_v,
            severity=sev_v,
            limit=limit,
            offset=offset,
        )

    client = DataHubClient(config)
    per_dataset: dict[str, dict] = {}
    merged: list[dict] = []
    try:
        for ds in datasets:
            ds_category = (category_per_dataset or {}).get(ds, cat_v)
            ds_severity = (severity_per_dataset or {}).get(ds, sev_v)
            rows, meta = client.search_all(
                ds,
                q=q_v,
                since=since_v,
                until=until_v,
                category=ds_category,
                severity=ds_severity,
                limit=limit,
                offset=offset,
            )
            per_dataset[ds] = meta
            merged.extend(rows)
    except DataHubError as err:
        return _api_error_response(err, config.subscribe_url)

    if len(datasets) > 1:
        merged.sort(key=lambda r: (str(r.get("published_at") or ""), str(r.get("id") or "")), reverse=True)
        merged = merged[:limit]

    totals = [m.get("total") for m in per_dataset.values() if isinstance(m.get("total"), (int, float))]
    total: int | None = sum(totals) if len(datasets) > 1 else per_dataset[datasets[0]].get("total")
    return {
        "ok": True,
        "mode": "live",
        "datasets": datasets,
        "query": {
            "q": q_v,
            "since": since_v,
            "until": until_v,
            "category": cat_v,
            "severity": sev_v,
            "limit": limit,
            "offset": offset,
        },
        "count": len(merged),
        "total": total,
        "total_capped": any(bool(m.get("total_capped")) for m in per_dataset.values()),
        "has_more": any(bool(m.get("has_more")) for m in per_dataset.values()),
        "per_dataset": per_dataset,
        "items": merged,
        "source": "Data Hub v2 API (Turso full-text index, Worker v2.1.1)",
    }


# ---------------------------------------------------------------------------
# server factory
# ---------------------------------------------------------------------------
def build_server() -> MCPServer:
    mcp = MCPServer(
        name="datahub-v2",
        title="Data Hub v2 — US Public Data Search",
        description=(
            "Search 860,620 US public records from 10 datasets in 5 domains (cybersecurity intel, "
            "clinical trials, SEC filings, Federal Register, safety recalls & drug shortages)."
        ),
        instructions=SERVER_INSTRUCTIONS,
        version=__version__,
    )

    # -- Domain 1: cybersecurity intel ------------------------------------
    @mcp.tool(name="cybersecurity_intel_search", annotations=READ_ONLY)
    def cybersecurity_intel_search(
        query: Annotated[str | None, Field(description="Full-text keywords (AND across up to 8 prefix terms), e.g. 'windows', 'chrome zero-day'.")] = None,
        dataset: Annotated[str, Field(description="'cisa-kev' (CISA Known Exploited Vulnerabilities, 821 records), 'nvd-cve' (NVD 2.0, 221k records) or 'all' (default).")] = "all",
        since: Annotated[str | None, Field(description="Inclusive lower bound on published_at (YYYY-MM-DD).")] = None,
        until: Annotated[str | None, Field(description="Inclusive upper bound on published_at (YYYY-MM-DD).")] = None,
        severity: Annotated[str | None, Field(description="Substring filter on severity/status. nvd-cve: CRITICAL, HIGH, MEDIUM, LOW. cisa-kev: 'Ransomware: Known' or 'Ransomware: Unknown'.")] = None,
        category: Annotated[str | None, Field(description="Substring filter on category. nvd-cve: CWE id (e.g. CWE-79). cisa-kev: vendor (e.g. Microsoft).")] = None,
        limit: Annotated[int, Field(ge=MIN_LIMIT, le=MAX_LIMIT, description="Max records to return (1-50).")] = 10,
        offset: Annotated[int, Field(ge=0, le=100000, description="Records to skip for pagination.")] = 0,
    ) -> dict[str, Any]:
        """Search 3 years of CISA KEV (exploited in the wild) and NVD CVE 2.0 vulnerability records.

        Returns records with id (CVE), title, published_at, category (vendor or CWE), severity_or_status,
        summary_short. Use datahub_get_record for the full record (KEV due date, ransomware flag, CWE list,
        required action, CVSS vector, status). 'all' queries cisa-kev and nvd-cve and merges by date.
        """
        try:
            ds = _validate_dataset(dataset, ["all", "cisa-kev", "nvd-cve"], "dataset")
        except ValueError as err:
            return _error_response(err)
        datasets = ["cisa-kev", "nvd-cve"] if ds == "all" else [ds]
        return _run_search(
            datasets, q=query, since=since, until=until, category=category, severity=severity, limit=limit, offset=offset
        )

    # -- Domain 2: clinical trials -----------------------------------------
    @mcp.tool(name="clinical_trials_search", annotations=READ_ONLY)
    def clinical_trials_search(
        query: Annotated[str | None, Field(description="Full-text keywords (AND prefix match), e.g. 'tourette', 'immunotherapy'.")] = None,
        since: Annotated[str | None, Field(description="Inclusive lower bound on first-posted date (YYYY-MM-DD).")] = None,
        until: Annotated[str | None, Field(description="Inclusive upper bound on first-posted date (YYYY-MM-DD).")] = None,
        status: Annotated[str | None, Field(description="Overall study status substring: RECRUITING, NOT_YET_RECRUITING, ACTIVE_NOT_RECRUITING, COMPLETED, ENROLLING_BY_INVITATION, SUSPENDED, TERMINATED, WITHDRAWN.")] = None,
        condition: Annotated[str | None, Field(description="Condition substring, e.g. 'Tourette', 'breast cancer'.")] = None,
        limit: Annotated[int, Field(ge=MIN_LIMIT, le=MAX_LIMIT, description="Max records to return (1-50).")] = 10,
        offset: Annotated[int, Field(ge=0, le=100000, description="Records to skip for pagination.")] = 0,
    ) -> dict[str, Any]:
        """Search 140,841 new ClinicalTrials.gov studies (2024-01-02..2026-12-29).

        Returns records with id (NCT id), title, published_at, category (condition), severity_or_status
        (study status), summary_short. Use datahub_get_record for sponsor, phases, interventions, enrollment
        and dates.
        """
        return _run_search(
            ["clinicaltrials"],
            q=query,
            since=since,
            until=until,
            category=condition,
            severity=status,
            limit=limit,
            offset=offset,
        )

    # -- Domain 3: SEC filings ---------------------------------------------
    @mcp.tool(name="sec_filings_search", annotations=READ_ONLY)
    def sec_filings_search(
        query: Annotated[str | None, Field(description="Full-text keywords (AND prefix match), e.g. 'bankruptcy', 'cybersecurity incident', 'merger agreement', or a company name.")] = None,
        form_type: Annotated[str, Field(description="'8-K' (current reports, 200,857), 'D' (Form D exempt offerings, 175,561) or 'both' (default '8-K').")] = "8-K",
        since: Annotated[str | None, Field(description="Inclusive lower bound on filing date (YYYY-MM-DD).")] = None,
        until: Annotated[str | None, Field(description="Inclusive upper bound on filing date (YYYY-MM-DD).")] = None,
        category: Annotated[str | None, Field(description="Substring filter: 8-K item code (e.g. 1.01, 2.01, 2.02, 5.02, 7.01, 8.01) or Form D city/state (e.g. DE, New York). Ignored for Form D when form_type='both'.")] = None,
        limit: Annotated[int, Field(ge=MIN_LIMIT, le=MAX_LIMIT, description="Max records to return (1-50).")] = 10,
        offset: Annotated[int, Field(ge=0, le=100000, description="Records to skip for pagination.")] = 0,
    ) -> dict[str, Any]:
        """Search 3 years of SEC EDGAR Form 8-K current reports and Form D exempt-offering notices.

        Returns records with id (accession number), published_at (filed date), title (company — form info),
        category (8-K item codes or Form D city/state), summary_short. Use datahub_get_record for CIK, SIC,
        item list, period and business location.
        """
        key = str(form_type or "8-K").strip()
        if key.upper() == "BOTH":
            key = "both"
        mapping = {"8-K": ["sec-8k"], "D": ["sec-form-d"], "both": ["sec-8k", "sec-form-d"]}
        if key not in mapping:
            return _error_response(ValueError('Invalid "form_type". Use "8-K", "D" or "both".'))
        datasets = mapping[key]
        # The category filter only makes sense for 8-K item codes.
        category_per_dataset = {ds: (category if ds == "sec-8k" else None) for ds in datasets}
        return _run_search(
            datasets,
            q=query,
            since=since,
            until=until,
            category=category,
            severity=None,
            limit=limit,
            offset=offset,
            category_per_dataset=category_per_dataset,
        )

    # -- Domain 4: Federal Register ----------------------------------------
    @mcp.tool(name="federal_register_search", annotations=READ_ONLY)
    def federal_register_search(
        query: Annotated[str | None, Field(description="Full-text keywords (AND prefix match), e.g. 'privacy', 'drone', 'emissions'.")] = None,
        since: Annotated[str | None, Field(description="Inclusive lower bound on publication date (YYYY-MM-DD).")] = None,
        until: Annotated[str | None, Field(description="Inclusive upper bound on publication date (YYYY-MM-DD).")] = None,
        document_type: Annotated[str | None, Field(description="Document type substring: Rule, Proposed Rule, Notice, Presidential Document, ...")] = None,
        agency: Annotated[str | None, Field(description="Agency substring, e.g. 'Federal Communications Commission', 'SEC'.")] = None,
        limit: Annotated[int, Field(ge=MIN_LIMIT, le=MAX_LIMIT, description="Max records to return (1-50).")] = 10,
        offset: Annotated[int, Field(ge=0, le=100000, description="Records to skip for pagination.")] = 0,
    ) -> dict[str, Any]:
        """Search 80,198 Federal Register documents (2024-01-02..2026-12-28).

        Returns records with id (FR document number), published_at, title, category (agency),
        severity_or_status (document type), summary_short. Use datahub_get_record for citation, docket ids,
        comment-close date, effective date and page range.
        """
        return _run_search(
            ["federal-register"],
            q=query,
            since=since,
            until=until,
            category=agency,
            severity=document_type,
            limit=limit,
            offset=offset,
        )

    # -- Domain 5: safety recalls & shortages ------------------------------
    @mcp.tool(name="safety_recalls_shortages_search", annotations=READ_ONLY)
    def safety_recalls_shortages_search(
        query: Annotated[str | None, Field(description="Full-text keywords (AND prefix match), e.g. 'bicycle', 'lead', 'recall'.")] = None,
        dataset: Annotated[str, Field(description="'openfda-recalls' (25,244), 'openfda-drug-shortages' (1,588), 'cpsc-recalls' (1,301), 'eu-safety-gate' (12,778) or 'all' (default).")] = "all",
        since: Annotated[str | None, Field(description="Inclusive lower bound on published_at (YYYY-MM-DD).")] = None,
        until: Annotated[str | None, Field(description="Inclusive upper bound on published_at (YYYY-MM-DD).")] = None,
        status: Annotated[str | None, Field(description="Substring filter on status / risk / remedy: e.g. 'Open, Classified', 'To Be Discontinued', 'Serious risk', 'Repair'.")] = None,
        category: Annotated[str | None, Field(description="Substring filter on category: product area (Devices, Drugs, Food), therapeutic category, product category.")] = None,
        limit: Annotated[int, Field(ge=MIN_LIMIT, le=MAX_LIMIT, description="Max records to return (1-50).")] = 10,
        offset: Annotated[int, Field(ge=0, le=100000, description="Records to skip for pagination.")] = 0,
    ) -> dict[str, Any]:
        """Search product recalls and drug shortages across openFDA, CPSC and EU Safety Gate.

        Datasets: openFDA recalls/enforcement, openFDA drug shortages, CPSC consumer-product recalls,
        EU Safety Gate alerts. Use datahub_get_record for hazard, firm, units, remedy, measure, NDC and
        brand/model details.
        """
        allowed = ["all", "openfda-recalls", "openfda-drug-shortages", "cpsc-recalls", "eu-safety-gate"]
        try:
            ds = _validate_dataset(dataset, allowed, "dataset")
        except ValueError as err:
            return _error_response(err)
        datasets = allowed[1:] if ds == "all" else [ds]
        return _run_search(
            datasets, q=query, since=since, until=until, category=category, severity=status, limit=limit, offset=offset
        )

    # -- Record lookup ------------------------------------------------------
    @mcp.tool(name="datahub_get_record", annotations=READ_ONLY)
    def datahub_get_record(
        dataset: Annotated[str, Field(description="Dataset slug, e.g. 'cisa-kev', 'nvd-cve', 'clinicaltrials', 'sec-8k', 'sec-form-d', 'federal-register', 'openfda-recalls', 'openfda-drug-shortages', 'cpsc-recalls', 'eu-safety-gate'.")],
        record_id: Annotated[str, Field(description="Record id, e.g. CVE-2026-20805 (KEV/NVD), NCT08018543 (trial), 0001999371-26-028663 (SEC accession), 2026-26380 (FR document), SR/03947/26 (EU alert).")],
    ) -> dict[str, Any]:
        """Fetch one full record (including the nested meta block) by dataset + id."""
        if dataset not in DATASETS:
            return _error_response(ValueError(f'Unknown dataset "{dataset}". Known: {", ".join(DATASETS)}.'))
        rid = str(record_id or "").strip()
        if not rid or len(rid) > 200:
            return _error_response(ValueError('"record_id" must be a non-empty id of 200 characters or fewer.'))
        config = load_config()
        if not config.has_key:
            for rec in DEMO_SAMPLES.get(dataset, []):
                if rec.get("id") == rid:
                    return {
                        "ok": False,
                        "mode": "demo",
                        "dataset": dataset,
                        "found": True,
                        "item": rec,
                        "notice": "Demo record from the built-in sample. Set DATAHUB_API_KEY for live lookups.",
                        "subscribe_url": config.subscribe_url,
                    }
            return {
                "ok": False,
                "mode": "demo",
                "dataset": dataset,
                "found": False,
                "item": None,
                "notice": "DATAHUB_API_KEY is not set — live lookup is disabled. Demo mode only has 20 sample records.",
                "subscribe_url": config.subscribe_url,
            }
        client = DataHubClient(config)
        try:
            item = client.get_item(dataset, rid)
        except DataHubError as err:
            return _api_error_response(err, config.subscribe_url)
        if item is None:
            return {
                "ok": True,
                "mode": "live",
                "dataset": dataset,
                "found": False,
                "item": None,
                "message": f'No record "{rid}" in dataset "{dataset}".',
            }
        return {"ok": True, "mode": "live", "dataset": dataset, "found": True, "item": item}

    # -- Catalog ------------------------------------------------------------
    @mcp.tool(name="datahub_list_datasets", annotations=READ_ONLY)
    def datahub_list_datasets() -> dict[str, Any]:
        """List the 5 domains and 10 datasets (record counts, coverage, fields, filters, example ids).

        Works with or without an API key. Call this first to learn which dataset and filters to use.
        """
        config = load_config()
        body: dict[str, Any] = {
            "ok": True,
            "live_mode": config.has_key,
            "service": "Data Hub v2 API — 3-year US public datasets (Turso full-text search, Worker v2.1.1)",
            "total_records": TOTAL_RECORDS,
            "coverage": COVERAGE,
            "freshness": FRESHNESS,
            "tools": TOOL_NAMES,
            "domains": DOMAINS,
            "datasets": DATASETS,
        }
        if not config.has_key:
            body["notice"] = (
                "DATAHUB_API_KEY is not set: search tools return a small built-in demo sample. "
                "Set DATAHUB_API_KEY to query live data."
            )
            body["subscribe_url"] = config.subscribe_url
        return body

    return mcp


def main() -> None:
    build_server().run("stdio")


if __name__ == "__main__":
    main()
