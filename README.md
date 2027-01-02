# datahub-v2-mcp

<!-- mcp-name: io.github.big-storage/datahub-v2-mcp -->

> **Start free (200 calls/mo, no credit card) → Upgrade to RapidAPI PRO ($19.99/mo)**
>
> Pick the RapidAPI v2 listing for the domain you need — every listing has a free **BASIC** plan (200 calls/month, 10 requests/min) and the same **PRO** plan at **$19.99/month** (20,000 calls/month, 60 requests/min): [Cybersecurity & Exploits](https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/cybersecurity-vulnerabilities-and-exploits-api) · [Clinical Trials](https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/clinical-trials-search-api) · [SEC Filings](https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/us-sec-filings-api-form-d-and-8-k) · [Federal Register](https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/us-federal-register-api) · [Recalls & Drug Shortages](https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/product-recalls-and-drug-shortages-api)

A [Model Context Protocol](https://modelcontextprotocol.io) server for the **Data Hub v2 API**: full-text search over **860,620 US public records** (2024-01-01 .. 2026-12-29, updated daily) across **10 datasets in 5 domains**.

| Domain | Datasets | Records |
| --- | --- | ---: |
| `cybersecurity-intel` | `cisa-kev` (821), `nvd-cve` (221,431) | 222,252 |
| `clinical-trials` | `clinicaltrials` (140,841) | 140,841 |
| `sec-filings` | `sec-8k` (200,857), `sec-form-d` (175,561) | 376,418 |
| `federal-register` | `federal-register` (80,198) | 80,198 |
| `safety-recalls-shortages` | `openfda-recalls` (25,244), `openfda-drug-shortages` (1,588), `cpsc-recalls` (1,301), `eu-safety-gate` (12,778) | 40,911 |

Works with Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, Zed and any other MCP client.

- **PyPI**: <https://pypi.org/project/datahub-v2-mcp/> (`datahub-v2-mcp` 0.1.0, MIT)
- **Source**: <https://github.com/big-storage/datahub-v2-mcp>

## Try it on Glama

[![datahub-v2-mcp MCP server on Glama](https://glama.ai/mcp/servers/big-storage/datahub-v2-mcp/badges/score.svg)](https://glama.ai/mcp/servers/big-storage/datahub-v2-mcp)

On the [Glama listing](https://glama.ai/mcp/servers/big-storage/datahub-v2-mcp) you can browse the server's tools and check its quality score, or test it online with [MCP Inspector](https://glama.ai/mcp/inspector).

## Listed on mcpservers.org

[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/big-storage/datahub-v2-mcp)

Also listed in the [mcpservers.org directory](https://mcpservers.org/servers/big-storage/datahub-v2-mcp).

## Tools

| Tool | What it does |
| --- | --- |
| `cybersecurity_intel_search` | Search CISA KEV (known exploited vulnerabilities) and/or NVD CVE 2.0 by keyword, date, severity (CRITICAL/HIGH/…), CWE or vendor |
| `clinical_trials_search` | Search 140k new ClinicalTrials.gov studies by keyword, condition, status (RECRUITING, COMPLETED, …) or date |
| `sec_filings_search` | Search SEC EDGAR Form 8-K (item codes like 5.02, 1.01, 2.01) and Form D (city/state) filings |
| `federal_register_search` | Search Federal Register documents by keyword, agency, document type (Rule, Proposed Rule, Notice) or date |
| `safety_recalls_shortages_search` | Search openFDA recalls, openFDA drug shortages, CPSC recalls and EU Safety Gate alerts |
| `datahub_get_record` | Fetch one full record (with nested `meta`: CVSS vector, KEV due date, CIK, docket ids, hazard, …) by dataset + id |
| `datahub_list_datasets` | List domains/datasets with record counts, coverage, fields, filters and example ids (works without a key) |

All tools are read-only, accept `limit` (1–50) and `offset`, and return structured JSON.

## Quick start

```bash
# from PyPI (published 2026-12-31)
pip install datahub-v2-mcp
# or run without installing
uvx datahub-v2-mcp
# or from a clone of the repo
pip install .
datahub-v2-mcp
```

### Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "datahub-v2": {
      "command": "uvx",
      "args": ["datahub-v2-mcp"],
      "env": {
        "DATAHUB_API_KEY": "YOUR_RAPIDAPI_KEY"
      }
    }
  }
}
```

### Cursor (`~/.cursor/mcp.json` or `.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "datahub-v2": {
      "command": "datahub-v2-mcp",
      "args": [],
      "env": {
        "DATAHUB_API_KEY": "YOUR_RAPIDAPI_KEY"
      }
    }
  }
}
```

### Claude Code

```bash
claude mcp add datahub-v2 --env DATAHUB_API_KEY=YOUR_RAPIDAPI_KEY -- datahub-v2-mcp
```

### Local development (without installing)

```json
{
  "mcpServers": {
    "datahub-v2": {
      "command": "python",
      "args": ["-m", "datahub_v2_mcp"],
      "cwd": "/path/to/datahub-v2-mcp",
      "env": { "DATAHUB_API_KEY": "YOUR_RAPIDAPI_KEY" }
    }
  }
}
```

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `DATAHUB_API_KEY` | — | Paid API key (RapidAPI subscription key for a Data Hub v2 theme listing, or a direct Worker/Zyla secret). **Without it the server runs in demo mode.** |
| `DATAHUB_API_STYLE` | `rapidapi` | `rapidapi` (X-RapidAPI-Key + X-RapidAPI-Host) or `bearer` / `x-zyla-secret` for the direct Worker |
| `DATAHUB_BASE_URL` | `https://cybersecurity-vulnerabilities-and-exploits-api.p.rapidapi.com` | Override API base URL. Use `https://<theme host>` for another RapidAPI listing (see below); a non-RapidAPI URL automatically selects `bearer` style |
| `DATAHUB_SUBSCRIBE_URL` | RapidAPI pricing page | Pricing/subscribe link shown in demo mode |
| `DATAHUB_TIMEOUT` | `30` | HTTP timeout in seconds |

### Paid API — RapidAPI (5 single-theme listings, Public since 2026-12-31)

Each listing has its own gateway host and its own subscription key. Set `DATAHUB_BASE_URL=https://<host>` and `DATAHUB_API_KEY=<that listing's key>` for the theme you use. Plans on every listing: **BASIC $0 (200 req/month, 10/min)** · PRO $19.99 (20,000/month) · ULTRA $49.99 (100,000/month) · MEGA $99.99 (300,000/month).

| Theme | Datasets | RapidAPI listing | Gateway host |
| --- | --- | --- | --- |
| `cybersecurity-intel` (default) | `cisa-kev`, `nvd-cve` | <https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/cybersecurity-vulnerabilities-and-exploits-api> | `cybersecurity-vulnerabilities-and-exploits-api.p.rapidapi.com` |
| `clinical-trials` | `clinicaltrials` | <https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/clinical-trials-search-api> | `clinical-trials-search-api.p.rapidapi.com` |
| `sec-filings` | `sec-8k`, `sec-form-d` | <https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/us-sec-filings-api-form-d-and-8-k> | `us-sec-filings-api-form-d-and-8-k.p.rapidapi.com` |
| `federal-register` | `federal-register` | <https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/us-federal-register-api> | `us-federal-register-api.p.rapidapi.com` |
| `safety-recalls-shortages` | `openfda-recalls`, `openfda-drug-shortages`, `cpsc-recalls`, `eu-safety-gate` | <https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/product-recalls-and-drug-shortages-api> | `product-recalls-and-drug-shortages-api.p.rapidapi.com` |

Example — clinical trials via RapidAPI:

```bash
export DATAHUB_API_KEY="<your Clinical Trials listing key>"
export DATAHUB_BASE_URL="https://clinical-trials-search-api.p.rapidapi.com"
datahub-v2-mcp
```

### Also on Zyla API Hub

The same datasets are sold on Zyla API Hub as single-theme listings (**15 live**, e.g. [Cybersecurity Vulnerabilities and Exploits API](https://zylalabs.com/api-marketplace/other/cybersecurity+vulnerabilities+and+exploits+api/17994) and [US SEC Filings API — Form D and 8-K](https://zylalabs.com/api-marketplace/other/us+sec+filings+api+-+form+d+and+8-k/17996); browse all at <https://zylalabs.com/api-marketplace>). RapidAPI is the default gateway for live mode; to use another gateway, point `DATAHUB_BASE_URL` at it and choose the matching `DATAHUB_API_STYLE` (`bearer` or `x-zyla-secret`).

### Demo mode (no key)

Without `DATAHUB_API_KEY` every search tool returns:

```json
{
  "ok": false,
  "mode": "demo",
  "notice": "DATAHUB_API_KEY is not set — live search is disabled ...",
  "subscribe_url": "https://rapidapi.com/.../api/cybersecurity-vulnerabilities-and-exploits-api/pricing",
  "count": 2,
  "items": [{ "...": "built-in sample records (20 across 10 datasets)" }]
}
```

so an AI client can see the exact output shape before subscribing.

### Live mode response

```json
{
  "ok": true,
  "mode": "live",
  "datasets": ["cisa-kev"],
  "query": { "q": "windows", "since": null, "until": null, "category": null, "severity": null, "limit": 3, "offset": 0 },
  "count": 3,
  "total": 78,
  "total_capped": false,
  "has_more": true,
  "per_dataset": { "cisa-kev": { "total": 78, "has_more": true, "returned": 3 } },
  "items": [
    {
      "id": "CVE-2026-20805",
      "dataset": "cisa-kev",
      "published_at": "2026-01-13",
      "title": "Microsoft Windows — Microsoft Windows Information Disclosure Vulnerability",
      "category": "Microsoft",
      "severity_or_status": "Ransomware: Unknown",
      "summary_short": "..."
    }
  ]
}
```

`datahub_get_record` returns the full item including `meta` (e.g. KEV `due`, `ransomware`, `cwes`, `required_action`; NVD `cvss`, `vector`, `cwe`, `status`; SEC `cik`, `items`, `period`; FR `citation`, `docket_ids`, `comments_close_on`).

## More from Data Hub

- **Free public data hub** (static JSON, no key): <https://big-storage.github.io/global-data-hub/>
- **CLI & client for the same data** (`datahub kev|cve|sec|recalls`, zero dependencies):
  PyPI <https://pypi.org/project/datahub-v2-cli/> · npm <https://www.npmjs.com/package/datahub-v2-cli/v/0.1.0>
- **Apify actors** (paid per record, $0.002/record):
  [CISA KEV + NVD CVE Intel](https://apify.com/big-storage/cisa-kev-nvd-intel) · [SEC Filings Search](https://apify.com/big-storage/sec-filings-search)
- **Data packs on Gumroad** (CSV + JSON, one-time purchase):
  [CISA KEV 3-year pack $29](https://datahubpacks.gumroad.com/l/cisa-kev-2026-12) · [CPSC Recalls 3-year pack $29](https://datahubpacks.gumroad.com/l/cpsc-recalls-2026-12) · [FDA Drug Shortages snapshot $19](https://datahubpacks.gumroad.com/l/fda-drug-shortages-2026-12)
- **Weekly newsletter — The Public Data Brief**: <https://buttondown.com/publicdatabrief>
- **Sponsor**: <https://github.com/sponsors/big-storage>

## Notes

- Search is FTS5 prefix matching, AND across up to 8 terms; `severity`/`category` are case-insensitive substring filters mapped per dataset (see `datahub_list_datasets`).
- The API caps counts at 1,000 matches per dataset and returns up to 100 items per request (the MCP server caps `limit` at 50).
- Multi-dataset calls (`dataset="all"`, `form_type="both"`) query each dataset with `limit`, merge by `published_at` descending and trim to `limit`; `total` is the sum of per-dataset totals.
- Data: CISA KEV, NIST NVD 2.0, ClinicalTrials.gov, SEC EDGAR, Federal Register, openFDA, CPSC, EU Safety Gate (public-domain US/EU government data). No personal data.

## Development

```bash
# tests: package checks + client unit tests + MCP protocol tests (demo + mock API)
python tests/test_mcp.py
# with live Worker v2.1.1 calls (key from the environment only)
DATAHUB_API_KEY=... DATAHUB_API_STYLE=bearer python tests/test_mcp.py --live
```

MIT License.
