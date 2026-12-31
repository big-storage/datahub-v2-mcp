#!/usr/bin/env python3
"""Protocol + unit tests for the Data Hub v2 MCP server (datahub-v2-mcp).

Run with the MCP venv (work/monetization-v2/.venvs/mcp):
    ../.venvs/mcp/bin/python tests/test_mcp.py            # offline (mock API) + demo mode
    DATAHUB_API_KEY=... ../.venvs/mcp/bin/python tests/test_mcp.py --live   # plus live Worker calls

Live tests read DATAHUB_API_KEY from the environment only; no key is stored in files.
"""

from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import sys
import tomllib
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

TESTS_DIR = Path(__file__).resolve().parent
PKG_ROOT = TESTS_DIR.parent                      # package root (datahub-v2-mcp)
MCP_DIR = PKG_ROOT / "datahub_v2_mcp"
RUN_LIVE = "--live" in sys.argv and bool(os.environ.get("DATAHUB_API_KEY"))

# mock_datahub.py + fixtures/ ship inside tests/ (repo layout); fall back to the
# monorepo location when run from work/monetization-v2/mcp-server.
MOCK_DIR = TESTS_DIR if (TESTS_DIR / "mock_datahub.py").is_file() else PKG_ROOT.parent / "apify" / "tests"
sys.path.insert(0, str(MOCK_DIR))
sys.path.insert(0, str(PKG_ROOT))

from datahub_v2_mcp import catalog  # noqa: E402
from datahub_v2_mcp import config as mcp_config  # noqa: E402
from datahub_v2_mcp.client import DataHubClient, DataHubError  # noqa: E402
from mock_datahub import MockDataHub  # noqa: E402

TOOLS = [
    "cybersecurity_intel_search",
    "clinical_trials_search",
    "sec_filings_search",
    "federal_register_search",
    "safety_recalls_shortages_search",
    "datahub_get_record",
    "datahub_list_datasets",
]


class Results:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def check(self, name: str, condition: bool, detail: str = ""):
        ok = bool(condition)
        self.passed += ok
        self.failed += 0 if ok else 1
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
        return ok


def payload(res) -> dict:
    sc = getattr(res, "structured_content", None)
    if isinstance(sc, dict):
        return sc
    if getattr(res, "content", None):
        return json.loads(res.content[0].text)
    return {}


def server_env(extra: dict | None = None) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("DATAHUB_") and k != "APIFY_TOKEN"}
    env["PYTHONPATH"] = str(PKG_ROOT)
    env.update(extra or {})
    return env


class McpClient:
    """Async context manager: spawns `python -m datahub_v2_mcp` over stdio."""

    def __init__(self, env_extra: dict | None = None):
        self.env_extra = env_extra or {}

    async def __aenter__(self):
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "datahub_v2_mcp"],
            env=server_env(self.env_extra),
            cwd=str(PKG_ROOT),
        )
        self._stdio = stdio_client(params)
        read_stream, write_stream = await self._stdio.__aenter__()
        self._session_cm = ClientSession(read_stream, write_stream)
        self._session = await self._session_cm.__aenter__()
        self.init = await self._session.initialize()
        return self._session  # callers treat this as the ClientSession

    async def __aexit__(self, *exc):
        # mcp 2.x: cancel the session's task group synchronously, then close the
        # stdio transport (its __aexit__ ends the server process).
        session = self._session_cm
        try:
            task_group = getattr(session, "_task_group", None)
            if task_group is not None:
                task_group.cancel_scope.cancel()
                await task_group.__aexit__(*exc)
        except Exception:
            pass
        try:
            await self._stdio.__aexit__(*exc)
        except Exception:
            pass
        return False


# ---------------------------------------------------------------------------
# A. Package / metadata checks
# ---------------------------------------------------------------------------
def test_package(r: Results):
    pyproject = tomllib.loads((PKG_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = pyproject["project"]
    r.check("pyproject: name datahub-v2-mcp + version 0.1.0", project["name"] == "datahub-v2-mcp" and project["version"] == "0.1.0")
    r.check("pyproject: console script datahub-v2-mcp", project["scripts"].get("datahub-v2-mcp") == "datahub_v2_mcp.server:main")
    r.check("pyproject: depends on mcp>=2.4,<3", any(d.startswith("mcp>=2.4") for d in project["dependencies"]))

    readme = (PKG_ROOT / "README.md").read_text(encoding="utf-8")
    r.check(
        "README: has mcp-name marker for PyPI ownership",
        "mcp-name: io.github.big-storage/datahub-v2-mcp" in readme,
    )
    r.check(
        "README: Claude Desktop and Cursor config examples present",
        "claude_desktop_config.json" in readme and "mcp.json" in readme,
    )

    server_json = json.loads((PKG_ROOT / "server.json").read_text(encoding="utf-8"))
    r.check(
        "server.json: registry manifest fields",
        server_json.get("name") == "io.github.big-storage/datahub-v2-mcp"
        and server_json.get("version") == project["version"]
        and 0 < len(server_json.get("description", "")) <= 100
        and server_json.get("packages", [{}])[0].get("registryType") == "pypi"
        and server_json["packages"][0].get("identifier") == "datahub-v2-mcp"
        and any(v.get("name") == "DATAHUB_API_KEY" for v in server_json["packages"][0].get("environmentVariables", [])),
        server_json.get("description", ""),
    )
    smithery = (PKG_ROOT / "smithery.yaml").read_text(encoding="utf-8")
    r.check(
        "smithery.yaml: startCommand + configSchema + commandFunction",
        "startCommand:" in smithery and "configSchema:" in smithery and "commandFunction:" in smithery and "DATAHUB_API_KEY" in smithery,
    )
    r.check("MCP-LAUNCH-GUIDE.md exists", (PKG_ROOT / "MCP-LAUNCH-GUIDE.md").is_file())

    # syntax compile + secret scan
    import py_compile

    bad = []
    for path in list(MCP_DIR.glob("*.py")) + list(TESTS_DIR.glob("*.py")):
        try:
            py_compile.compile(str(path), doraise=True)
        except Exception as err:  # noqa: BLE001
            bad.append(f"{path.name}: {err}")
    r.check("all Python files compile", not bad, "; ".join(bad))
    flagged = []
    for path in [PKG_ROOT / f for f in ("pyproject.toml", "README.md", "server.json", "smithery.yaml", "MCP-LAUNCH-GUIDE.md")] + list(MCP_DIR.glob("*.py")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for needle in ("eyJhbGci", "sk-proj-", "ghp_", "xoxb-", "-----BEGIN PRIVATE KEY-----", "ZYLA_SECRET=", "TURSO_AUTH_TOKEN="):
            if needle in text:
                flagged.append(f"{path.name}:{needle}")
    r.check("no secret-like literals in package", not flagged, ", ".join(flagged))

    r.check(
        "catalog: 5 domains / 10 datasets / 860,620 records",
        len(catalog.DOMAINS) == 5
        and len(catalog.DATASETS) == 10
        and sum(d["records"] for d in catalog.DATASETS.values()) == catalog.TOTAL_RECORDS == 860_620,
    )
    dom_datasets = sorted({ds for d in catalog.DOMAINS.values() for ds in d["datasets"]})
    r.check("catalog: domains cover all 10 datasets exactly once", dom_datasets == sorted(catalog.DATASETS) and len(dom_datasets) == 10)

    # config unit tests
    c = mcp_config.load_config({})
    r.check("config: empty env -> demo mode, rapidapi default", (not c.has_key) and c.style == "rapidapi" and c.base_url == mcp_config.DEFAULT_RAPIDAPI_BASE)
    c = mcp_config.load_config({"DATAHUB_API_KEY": "k"})
    r.check("config: key set -> live mode", c.has_key and c.style == "rapidapi")
    c = mcp_config.load_config({"DATAHUB_API_KEY": "k", "DATAHUB_BASE_URL": "http://127.0.0.1:9000"})
    r.check("config: custom non-rapidapi base -> bearer style", c.style == "bearer" and c.base_url == "http://127.0.0.1:9000")
    c = mcp_config.load_config({"DATAHUB_SUBSCRIBE_URL": "https://example.com/sub"})
    r.check("config: subscribe URL override", c.subscribe_url == "https://example.com/sub")
    r.check(
        "config: subscribe URL is a real RapidAPI listing (no placeholder)",
        mcp_config.RAPIDAPI_SUBSCRIBE_URL.startswith("https://rapidapi.com/")
        and "YOUR_RAPIDAPI_USERNAME" not in mcp_config.RAPIDAPI_SUBSCRIBE_URL,
        mcp_config.RAPIDAPI_SUBSCRIBE_URL,
    )
    r.check(
        "config: 5 RapidAPI theme hosts mapped, default = cybersecurity listing",
        len(mcp_config.RAPIDAPI_THEME_HOSTS) == 5
        and all(h.endswith(".p.rapidapi.com") for h in mcp_config.RAPIDAPI_THEME_HOSTS.values())
        and mcp_config.DEFAULT_RAPIDAPI_HOST == "cybersecurity-vulnerabilities-and-exploits-api.p.rapidapi.com",
    )
    try:
        mcp_config.load_config({"DATAHUB_API_STYLE": "nope"})
        r.check("config: rejects unknown style", False)
    except ValueError:
        r.check("config: rejects unknown style", True)
    r.check("config: safe_summary hides key", "secret-key" not in json.dumps(mcp_config.load_config({"DATAHUB_API_KEY": "secret-key"}).safe_summary()))


# ---------------------------------------------------------------------------
# B. Client unit tests against the mock API
# ---------------------------------------------------------------------------
def test_client(r: Results):
    with MockDataHub(auth_mode="rapidapi") as mock:
        cfg = mcp_config.load_config({"DATAHUB_API_KEY": "test-key", "DATAHUB_API_STYLE": "rapidapi", "DATAHUB_BASE_URL": mock.base_url})
        body = DataHubClient(cfg).search("cisa-kev", limit=1)
        r.check("client: rapidapi headers accepted (X-RapidAPI-Key/Host)", body.get("ok") is True and body.get("count") == 1)

    with MockDataHub(auth_mode="bearer") as mock:
        cfg = mcp_config.load_config({"DATAHUB_API_KEY": "test-key", "DATAHUB_BASE_URL": mock.base_url})
        client = DataHubClient(cfg)
        r.check("client: bearer style auto-detected for non-rapidapi base", cfg.style == "bearer" and client.search("cisa-kev", limit=1).get("ok") is True)
        r.check("client: get_item 404 -> None", client.get_item("cisa-kev", "CVE-0000-0000") is None)
        item = client.get_item("cisa-kev", "CVE-2026-52728")
        r.check("client: get_item returns item with meta", bool(item and item.get("meta")))

    with MockDataHub(auth_mode="rapidapi") as mock:
        cfg = mcp_config.load_config({"DATAHUB_API_KEY": "test-key", "DATAHUB_API_STYLE": "bearer", "DATAHUB_BASE_URL": mock.base_url})
        try:
            DataHubClient(cfg).search("cisa-kev", limit=1)
            r.check("client: 401 -> DataHubError(status=401)", False)
        except DataHubError as err:
            r.check("client: 401 -> DataHubError(status=401)", err.status == 401 and err.code == "unauthorized")

    with MockDataHub(fail_first=1) as mock:
        cfg = mcp_config.load_config({"DATAHUB_API_KEY": "test-key", "DATAHUB_BASE_URL": mock.base_url})
        body = DataHubClient(cfg).search("cisa-kev", limit=1)
        r.check("client: retries 503 and recovers", body.get("ok") is True)

    with MockDataHub(extra_rows={"sec-8k": 125}) as mock:
        cfg = mcp_config.load_config({"DATAHUB_API_KEY": "test-key", "DATAHUB_BASE_URL": mock.base_url})
        rows, meta = DataHubClient(cfg).search_all("sec-8k", limit=120)
        r.check("client: search_all pages 100 at a time (limit=120 -> 120 rows)", len(rows) == 120 and meta["total"] == 127 and meta["has_more"] is True)

    missing = mcp_config.load_config({})
    try:
        DataHubClient(missing).search("cisa-kev", limit=1)
        r.check("client: missing key raises missing_api_key", False)
    except DataHubError as err:
        r.check("client: missing key raises missing_api_key", err.code == "missing_api_key")


# ---------------------------------------------------------------------------
# C. MCP protocol — demo mode (no API key)
# ---------------------------------------------------------------------------
async def test_protocol_demo(r: Results):
    client = McpClient({})
    await client.__aenter__()
    try:
        s = client._session
        r.check(
            "demo: initialize -> server datahub-v2 0.1.0",
            client.init.server_info.name == "datahub-v2"
            and client.init.server_info.version == "0.1.0",
        )
        r.check(
            "demo: instructions mention DATAHUB_API_KEY",
            "DATAHUB_API_KEY" in (client.init.instructions or ""),
        )

        tools = (await s.list_tools()).tools
        names = [tool.name for tool in tools]
        r.check("demo: exactly 7 tools with expected names", names == TOOLS, str(names))
        by_name = {tool.name: tool for tool in tools}
        r.check("demo: every tool has description + object input schema", all(tool.description and tool.input_schema.get("type") == "object" for tool in tools))
        cy = by_name["cybersecurity_intel_search"].input_schema["properties"]
        r.check(
            "demo: cybersecurity_intel_search schema (query/dataset/since/until/severity/category/limit/offset)",
            {"query", "dataset", "since", "until", "severity", "category", "limit", "offset"} <= set(cy)
            and cy["limit"]["maximum"] == 50 and cy["limit"]["minimum"] == 1,
        )
        sec = by_name["sec_filings_search"].input_schema["properties"]
        r.check("demo: sec_filings_search schema has form_type", "form_type" in sec and "query" in sec and "category" in sec)
        rec = by_name["datahub_get_record"].input_schema["properties"]
        r.check("demo: datahub_get_record requires dataset + record_id", set(by_name["datahub_get_record"].input_schema.get("required", [])) == {"dataset", "record_id"} and "record_id" in rec)

        res = payload(await s.call_tool("datahub_list_datasets", {}))
        r.check(
            "demo: datahub_list_datasets -> 5 domains, 10 datasets, demo mode + subscribe_url",
            res.get("ok") is True
            and res.get("live_mode") is False
            and len(res.get("domains", {})) == 5
            and len(res.get("datasets", {})) == 10
            and res.get("total_records") == 860_620
            and "rapidapi.com" in res.get("subscribe_url", ""),
        )

        res = payload(await s.call_tool("cybersecurity_intel_search", {"query": "vulnerability", "limit": 3}))
        r.check(
            "demo: cybersecurity_intel_search -> demo sample + notice + subscribe_url",
            res.get("mode") == "demo"
            and res.get("ok") is False
            and "DATAHUB_API_KEY" in res.get("notice", "")
            and res.get("subscribe_url")
            and len(res.get("items", [])) >= 1
            and all("id" in it and "title" in it for it in res["items"]),
            f"items={len(res.get('items', []))}",
        )

        res = payload(await s.call_tool("sec_filings_search", {"query": "acquisition", "form_type": "8-K"}))
        demo_ids = [it["id"] for it in res.get("items", [])]
        r.check(
            "demo: query filter works on demo samples (acquisition -> sec-8k demo row)",
            res.get("mode") == "demo" and "0001104659-24-009481" not in demo_ids,  # fixture 8-K title has no 'acquisition'
        )
        res = payload(await s.call_tool("sec_filings_search", {"form_type": "D", "limit": 1}))
        r.check("demo: Form D demo query returns demo row", res.get("mode") == "demo" and len(res.get("items", [])) == 1)

        res = payload(await s.call_tool("datahub_get_record", {"dataset": "cisa-kev", "record_id": "CVE-2026-52728"}))
        r.check(
            "demo: get_record demo hit returns record with meta",
            res.get("mode") == "demo" and res.get("found") is True and bool(res.get("item", {}).get("meta")),
        )
        res = payload(await s.call_tool("datahub_get_record", {"dataset": "eu-safety-gate", "record_id": "SR/03947/26"}))
        r.check("demo: get_record handles id with slash (SR/03947/26)", res.get("found") is True and res.get("item", {}).get("id") == "SR/03947/26")
        res = payload(await s.call_tool("datahub_get_record", {"dataset": "cisa-kev", "record_id": "CVE-0000-0000"}))
        r.check("demo: get_record miss -> found false", res.get("found") is False and res.get("item") is None)

        res = payload(await s.call_tool("safety_recalls_shortages_search", {"dataset": "all", "limit": 2}))
        r.check("demo: safety_recalls_shortages_search limit respected", res.get("mode") == "demo" and res.get("count") == 2 and len(res.get("items", [])) == 2)
        res = payload(await s.call_tool("clinical_trials_search", {"limit": 1}))
        r.check("demo: clinical_trials_search returns trial sample", res.get("mode") == "demo" and res["items"][0]["dataset"] == "clinicaltrials")
        res = payload(await s.call_tool("federal_register_search", {"limit": 1}))
        r.check("demo: federal_register_search returns FR sample", res.get("mode") == "demo" and res["items"][0]["dataset"] == "federal-register")

        # validation errors (returned as structured errors, not protocol errors).
        # Note: out-of-range int arguments (ge/le in Field) are rejected at the
        # protocol level as isError=True; the rest come back as structured
        # invalid_parameter errors from the tool itself.
        res = await s.call_tool("cybersecurity_intel_search", {"limit": 51})
        r.check(
            "demo: limit out of schema range -> protocol-level error (isError)",
            res.is_error is True and "less than or equal to 50" in (res.content[0].text if res.content else ""),
        )
        for name, args, needle in [
            ("cybersecurity_intel_search", {"since": "2026/01/01"}, "since"),
            ("cybersecurity_intel_search", {"since": "2026-02-31"}, "since"),
            ("cybersecurity_intel_search", {"since": "2026-12-01", "until": "2026-01-01"}, "since"),
            ("cybersecurity_intel_search", {"dataset": "bogus"}, "dataset"),
            ("sec_filings_search", {"form_type": "10-K"}, "form_type"),
            ("safety_recalls_shortages_search", {"dataset": "nvd-cve"}, "dataset"),
            ("datahub_get_record", {"dataset": "nope", "record_id": "x"}, "dataset"),
            ("datahub_get_record", {"dataset": "cisa-kev", "record_id": ""}, "record_id"),
        ]:
            res = payload(await s.call_tool(name, args))
            r.check(
                f"demo: invalid {name} {args} -> structured invalid_parameter",
                res.get("ok") is False and res.get("error", {}).get("code") == "invalid_parameter" and needle in res["error"]["message"],
                res.get("error", {}).get("message", "")[:90],
            )
    finally:
        await client.__aexit__(None, None, None)


# ---------------------------------------------------------------------------
# D. MCP protocol — live API through the mock (bearer, error mapping)
# ---------------------------------------------------------------------------
async def test_protocol_mock(r: Results):
    with MockDataHub(extra_rows={"sec-8k": 125}, auth_mode="bearer") as mock:
        env = {"DATAHUB_API_KEY": "test-key-123", "DATAHUB_API_STYLE": "bearer", "DATAHUB_BASE_URL": mock.base_url}
        async with McpClient(env) as s:
            res = payload(await s.call_tool("datahub_list_datasets", {}))
            r.check("mock-live: list_datasets live_mode true, no notice", res.get("live_mode") is True and "notice" not in res)

            res = payload(await s.call_tool("cybersecurity_intel_search", {"dataset": "cisa-kev", "limit": 1}))
            r.check("mock-live: cybersecurity_intel_search cisa-kev -> 1 live item", res.get("ok") is True and res.get("mode") == "live" and res.get("count") == 1)

            res = payload(await s.call_tool("cybersecurity_intel_search", {"dataset": "all", "limit": 3}))
            r.check(
                "mock-live: dataset=all merges cisa-kev + nvd-cve and trims to limit",
                res.get("ok") is True and res.get("datasets") == ["cisa-kev", "nvd-cve"] and res.get("count") == 3,
                str(res.get("per_dataset")),
            )

            res = payload(await s.call_tool("sec_filings_search", {"form_type": "8-K", "category": "5.02", "limit": 50}))
            r.check(
                "mock-live: sec_filings_search paginates (50 rows from 126 matching)",
                res.get("ok") is True and res.get("count") == 50 and res.get("has_more") is True,
                f"total={res.get('total')}",
            )

            res = payload(await s.call_tool("datahub_get_record", {"dataset": "sec-form-d", "record_id": "0002172501-26-000001"}))
            r.check("mock-live: get_record returns meta detail", res.get("found") is True and res.get("item", {}).get("meta", {}).get("file_num") == "021-610061")

            res = payload(await s.call_tool("datahub_get_record", {"dataset": "sec-8k", "record_id": "0000000000-00-000000"}))
            r.check("mock-live: get_record miss -> ok true, found false", res.get("ok") is True and res.get("found") is False)

            res = payload(await s.call_tool("clinical_trials_search", {"limit": 1}))
            r.check("mock-live: clinical_trials_search hits /v2/clinicaltrials/search", res.get("ok") is True and res.get("datasets") == ["clinicaltrials"])

    # 401 mapping through a strict mock
    with MockDataHub(auth_mode="rapidapi") as mock:
        env = {"DATAHUB_API_KEY": "test-key-123", "DATAHUB_API_STYLE": "bearer", "DATAHUB_BASE_URL": mock.base_url}
        async with McpClient(env) as s:
            res = payload(await s.call_tool("cybersecurity_intel_search", {"limit": 1}))
            r.check(
                "mock-live: 401 -> structured error with hint + subscribe_url",
                res.get("ok") is False and res.get("error", {}).get("status") == 401 and "DATAHUB_API_KEY" in res.get("hint", ""),
            )
            res = payload(await s.call_tool("datahub_get_record", {"dataset": "cisa-kev", "record_id": "CVE-2026-52728"}))
            r.check("mock-live: get_record 401 -> structured error", res.get("ok") is False and res.get("error", {}).get("status") == 401)


# ---------------------------------------------------------------------------
# E. Live Worker v2.1.1 (opt-in with --live + DATAHUB_API_KEY)
# ---------------------------------------------------------------------------
async def test_protocol_live(r: Results):
    env = {"DATAHUB_API_KEY": os.environ["DATAHUB_API_KEY"], "DATAHUB_API_STYLE": "bearer"}
    async with McpClient(env) as s:
        res = payload(await s.call_tool("datahub_list_datasets", {}))
        r.check("LIVE: list_datasets live_mode true", res.get("live_mode") is True and res.get("total_records") == 860_620)

        res = payload(await s.call_tool("cybersecurity_intel_search", {"query": "windows", "dataset": "cisa-kev", "limit": 3}))
        r.check(
            "LIVE: cybersecurity_intel_search(cisa-kev, windows) -> 3 items",
            res.get("ok") is True and res.get("mode") == "live" and res.get("count") == 3 and {"CVE-2026-20805", "CVE-2025-60710"} <= {i["id"] for i in res["items"]},
            f"ids={[i['id'] for i in res['items']]} total={res.get('total')}",
        )

        res = payload(await s.call_tool("cybersecurity_intel_search", {"query": "supply chain", "dataset": "nvd-cve", "severity": "HIGH", "since": "2026-11-01", "limit": 2}))
        r.check(
            "LIVE: cybersecurity_intel_search(nvd-cve, supply chain, HIGH) -> 2 items",
            res.get("ok") is True and res.get("count") == 2 and all(i["severity_or_status"].startswith("HIGH") for i in res["items"]),
            f"total={res.get('total')}",
        )

        res = payload(await s.call_tool("clinical_trials_search", {"query": "tourette", "limit": 2}))
        r.check("LIVE: clinical_trials_search(tourette) -> 2 NCT items", res.get("ok") is True and res.get("count") == 2 and all(i["id"].startswith("NCT") for i in res["items"]))

        res = payload(await s.call_tool("sec_filings_search", {"query": "acquisition", "form_type": "8-K", "category": "2.01", "limit": 2}))
        r.check(
            "LIVE: sec_filings_search(8-K, 2.01, acquisition) -> 2 items",
            res.get("ok") is True and res.get("count") == 2 and all("2.01" in i["title"] for i in res["items"]),
            f"total={res.get('total')}",
        )

        res = payload(await s.call_tool("sec_filings_search", {"form_type": "D", "since": "2026-12-01", "limit": 2}))
        r.check("LIVE: sec_filings_search(Form D, since 2026-12-01) -> 2 items", res.get("ok") is True and res.get("count") == 2 and all(i["severity_or_status"] == "D" for i in res["items"]))

        res = payload(await s.call_tool("federal_register_search", {"document_type": "Proposed Rule", "agency": "Federal Communications Commission", "limit": 2}))
        r.check("LIVE: federal_register_search(Proposed Rule, FCC) -> 2 items", res.get("ok") is True and res.get("count") == 2 and all(i["dataset"] == "federal-register" for i in res["items"]))

        res = payload(await s.call_tool("safety_recalls_shortages_search", {"query": "lead", "limit": 3}))
        r.check(
            "LIVE: safety_recalls_shortages_search(lead, all) -> 3 items",
            res.get("ok") is True and res.get("count") == 3 and all(i["dataset"] in ("openfda-recalls", "openfda-drug-shortages", "cpsc-recalls", "eu-safety-gate") for i in res["items"]),
            str(sorted({i["dataset"] for i in res["items"]})),
        )

        res = payload(await s.call_tool("datahub_get_record", {"dataset": "nvd-cve", "record_id": "CVE-2026-93350"}))
        r.check(
            "LIVE: get_record(nvd-cve CVE-2026-93350) -> meta cvss 6.8 CWE-918",
            res.get("ok") is True and res.get("found") is True and res["item"]["meta"].get("cvss") == 6.8 and res["item"]["meta"].get("cwe") == "CWE-918",
        )

        res = payload(await s.call_tool("datahub_get_record", {"dataset": "eu-safety-gate", "record_id": "SR/03947/26"}))
        r.check("LIVE: get_record(eu-safety-gate SR/03947/26) found", res.get("found") is True and res["item"]["meta"].get("risk") == "Environment")

        res = payload(await s.call_tool("datahub_get_record", {"dataset": "cisa-kev", "record_id": "CVE-0000-0000"}))
        r.check("LIVE: get_record miss -> ok true found false", res.get("ok") is True and res.get("found") is False)


async def main_async(r: Results):
    print("== A. Package / metadata")
    test_package(r)
    print("== B. Client unit tests (mock)")
    test_client(r)
    print("== C. MCP protocol — demo mode")
    await test_protocol_demo(r)
    print("== D. MCP protocol — mock live API")
    await test_protocol_mock(r)
    if RUN_LIVE:
        print("== E. Live Worker v2.1.1")
        await test_protocol_live(r)
    else:
        print("== E. Live tests skipped (pass --live with DATAHUB_API_KEY set)")


def main() -> int:
    r = Results()
    asyncio.run(main_async(r))
    print(f"\nTOTAL: {r.passed} passed, {r.failed} failed")
    return 1 if r.failed else 0


if __name__ == "__main__":
    sys.exit(main())
