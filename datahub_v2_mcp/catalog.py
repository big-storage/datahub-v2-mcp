"""Static catalog of the Data Hub v2 datasets (counts as of 2026-12-30, Worker v2.1.1)."""

from __future__ import annotations

TOTAL_RECORDS = 860_620
COVERAGE = {"since": "2024-01-01", "until": "2026-12-29"}
FRESHNESS = "Incremental daily update (08:30 KST, last 2-day window); full reload only when needed."

DOMAINS: dict[str, dict] = {
    "cybersecurity-intel": {
        "title": "Cybersecurity Intel — CISA KEV + NVD CVE",
        "datasets": ["cisa-kev", "nvd-cve"],
        "tool": "cybersecurity_intel_search",
        "description": (
            "3 years of CISA Known Exploited Vulnerabilities (821) and NVD 2.0 CVE records (221,431). "
            "Use for exploit-in-the-wild checks, CVE lookups, CVSS/CWE filtering and vulnerability triage."
        ),
    },
    "clinical-trials": {
        "title": "Clinical Trials — ClinicalTrials.gov new studies",
        "datasets": ["clinicaltrials"],
        "tool": "clinical_trials_search",
        "description": (
            "140,841 new ClinicalTrials.gov studies (2024-01-02..2026-12-29) with condition, sponsor, "
            "phase, study type and status filters (RECRUITING, COMPLETED, ...)."
        ),
    },
    "sec-filings": {
        "title": "SEC Filings — EDGAR 8-K + Form D",
        "datasets": ["sec-8k", "sec-form-d"],
        "tool": "sec_filings_search",
        "description": (
            "200,857 Form 8-K current reports (material events by item code) and 175,561 Form D "
            "exempt-offering notices. Use for deal flow, material-event and funding signals."
        ),
    },
    "federal-register": {
        "title": "Federal Register — rules, proposed rules, notices",
        "datasets": ["federal-register"],
        "tool": "federal_register_search",
        "description": (
            "80,198 Federal Register documents (2024-01-02..2026-12-28) with agency, document type, "
            "citation, docket ids and comment-close dates."
        ),
    },
    "safety-recalls-shortages": {
        "title": "Safety Recalls & Drug Shortages",
        "datasets": ["openfda-recalls", "openfda-drug-shortages", "cpsc-recalls", "eu-safety-gate"],
        "tool": "safety_recalls_shortages_search",
        "description": (
            "25,244 openFDA recalls/enforcement reports, 1,588 openFDA drug shortages, 1,301 CPSC "
            "consumer-product recalls and 12,778 EU Safety Gate alerts."
        ),
    },
}

DATASETS: dict[str, dict] = {
    "cisa-kev": {
        "title": "CISA KEV — Known Exploited Vulnerabilities",
        "domain": "cybersecurity-intel",
        "records": 821,
        "coverage": "2024-01-02..2026-12-29",
        "id_example": "CVE-2026-20805",
        "fields": "id (CVE), published_at (date added), title, category (vendor), severity_or_status (Ransomware: Known/Unknown), summary_short; full record adds meta {vendor, product, due, ransomware, cwes, required_action}",
        "filters": "q (keywords), since/until (date added), category (vendor substring), severity ('Ransomware: Known' or 'Ransomware: Unknown')",
    },
    "nvd-cve": {
        "title": "NVD CVE 2.0",
        "domain": "cybersecurity-intel",
        "records": 221_431,
        "coverage": "2024-01-01..2026-12-29",
        "id_example": "CVE-2026-93350",
        "fields": "id (CVE), published_at, updated_at, title, category (CWE id), severity_or_status ('MEDIUM 6.8'), summary_short; full record adds meta {cvss, severity, vector, cvss_version, cwe, status, refs}",
        "filters": "q (keywords), since/until, category (CWE substring, e.g. CWE-79), severity (CRITICAL, HIGH, MEDIUM, LOW)",
    },
    "clinicaltrials": {
        "title": "ClinicalTrials.gov — new studies",
        "domain": "clinical-trials",
        "records": 140_841,
        "coverage": "2024-01-02..2026-12-29",
        "id_example": "NCT08018543",
        "fields": "id (NCT), published_at, title (brief title), category (condition), severity_or_status (overall status), summary_short; full record adds meta {sponsor, study_type, phases, conditions, interventions, enrollment, start, primary_completion, last_update}",
        "filters": "q (keywords), since/until, category (condition substring), severity (status: RECRUITING, NOT_YET_RECRUITING, ACTIVE_NOT_RECRUITING, COMPLETED, ENROLLING_BY_INVITATION, SUSPENDED, TERMINATED, WITHDRAWN)",
    },
    "sec-8k": {
        "title": "SEC EDGAR Form 8-K",
        "domain": "sec-filings",
        "records": 200_857,
        "coverage": "2024-01-02..2026-12-29",
        "id_example": "0001999371-26-028663",
        "fields": "id (accession number), published_at (filed date), title (company — 8-K item codes), category (item codes), severity_or_status ('8-K'), summary_short; full record adds meta {cik, form, items, period, sic, biz}",
        "filters": "q (keywords), since/until, category (8-K item code, e.g. 1.01, 2.01, 2.02, 5.02, 7.01, 8.01), severity ('8-K')",
    },
    "sec-form-d": {
        "title": "SEC EDGAR Form D",
        "domain": "sec-filings",
        "records": 175_561,
        "coverage": "2024-01-02..2026-12-29",
        "id_example": "0002172501-26-000001",
        "fields": "id (accession number), published_at, title (company — Form D), category (city/state), severity_or_status ('D'), summary_short; full record adds meta {cik, form, period, sic, file_num, biz}",
        "filters": "q (keywords), since/until, category (city/state substring, e.g. DE, New York), severity ('D')",
    },
    "federal-register": {
        "title": "Federal Register documents",
        "domain": "federal-register",
        "records": 80_198,
        "coverage": "2024-01-02..2026-12-28",
        "id_example": "2026-26380",
        "fields": "id (FR document number), published_at, title, category (agency), severity_or_status (document type), summary_short; full record adds meta {type, agencies, citation, action, docket_ids, comments_close_on, effective_on, pages}",
        "filters": "q (keywords), since/until, category (agency substring), severity (document type: Rule, Proposed Rule, Notice, ...)",
    },
    "openfda-recalls": {
        "title": "openFDA Recalls & Enforcement",
        "domain": "safety-recalls-shortages",
        "records": 25_244,
        "coverage": "2024-01-02..2026-12-22",
        "id_example": "cfres-224248",
        "fields": "id, published_at, title (firm — product), category (Devices/Drugs/Food), severity_or_status (status), summary_short (reason); full record adds meta {sub, firm, res_number, status, product_code, state, initiated, posted, root_cause}",
        "filters": "q (keywords), since/until, category (product area substring), severity (status substring, e.g. 'Open, Classified')",
    },
    "openfda-drug-shortages": {
        "title": "openFDA Drug Shortages",
        "domain": "safety-recalls-shortages",
        "records": 1_588,
        "coverage": "2012-01-01..2026-12-28",
        "id_example": "ndc-0597-0495-50-b5d6cd",
        "fields": "id, published_at, title (drug — company), category (therapeutic category), severity_or_status (status), summary_short; full record adds meta {ndc, company, status, availability, update_type, dosage_form, category, updated}",
        "filters": "q (keywords), since/until, category (therapeutic category), severity (status, e.g. 'To Be Discontinued', 'Currently in Shortage', 'Resolved')",
    },
    "cpsc-recalls": {
        "title": "CPSC Consumer Product Recalls",
        "domain": "safety-recalls-shortages",
        "records": 1_301,
        "coverage": "2024-01-04..2026-12-17",
        "id_example": "27154",
        "fields": "id, published_at, title, category (product category), severity_or_status (remedy option), summary_short; full record adds meta {hazard, products, units, manufacturer, country, remedy, options, upc}",
        "filters": "q (keywords), since/until, category (product category substring), severity (remedy option, e.g. Repair, Refund, Replace)",
    },
    "eu-safety-gate": {
        "title": "EU Safety Gate alerts",
        "domain": "safety-recalls-shortages",
        "records": 12_778,
        "coverage": "2024-01-03..2026-12-28",
        "id_example": "SR/03947/26",
        "fields": "id (alert number, may contain '/'), published_at, title, category (product category), severity_or_status ('Serious risk · Environment'), summary_short; full record adds meta {brand, model, barcode, risk, level, country, origin, measures, report}",
        "filters": "q (keywords), since/until, category (product category substring), severity (risk level substring, e.g. 'Serious risk')",
    },
}

TOOL_NAMES = [
    "cybersecurity_intel_search",
    "clinical_trials_search",
    "sec_filings_search",
    "federal_register_search",
    "safety_recalls_shortages_search",
    "datahub_get_record",
    "datahub_list_datasets",
]
