"""Runtime configuration for the Data Hub v2 MCP server.

Environment variables (all optional; without a key the server runs in demo mode):

    DATAHUB_API_KEY        Paid API key (RapidAPI subscription key, or Data Hub secret)
    DATAHUB_API_STYLE      rapidapi (default) | bearer | x-zyla-secret
    DATAHUB_BASE_URL       Override API base URL
    DATAHUB_SUBSCRIBE_URL  Override the pricing/subscribe link shown in keyless mode
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Data Hub v2 is sold on RapidAPI as five single-theme listings (Public since 2026-12-31).
# Each listing has its own gateway host and its own subscription key. The MCP server's
# default points at the flagships cybersecurity listing; for another theme set
# DATAHUB_BASE_URL=https://<host below> together with that listing's key.
RAPIDAPI_THEME_HOSTS = {
    "cybersecurity-intel": "cybersecurity-vulnerabilities-and-exploits-api.p.rapidapi.com",
    "clinical-trials": "clinical-trials-search-api.p.rapidapi.com",
    "sec-filings": "us-sec-filings-api-form-d-and-8-k.p.rapidapi.com",
    "federal-register": "us-federal-register-api.p.rapidapi.com",
    "safety-recalls-shortages": "product-recalls-and-drug-shortages-api.p.rapidapi.com",
}
DEFAULT_RAPIDAPI_HOST = RAPIDAPI_THEME_HOSTS["cybersecurity-intel"]
DEFAULT_RAPIDAPI_BASE = "https://" + DEFAULT_RAPIDAPI_HOST
# Direct Cloudflare Worker (for DATAHUB_API_STYLE=bearer / x-zyla-secret).
DEFAULT_WORKER_BASE = "https://data-hub-api-proxy.wkdeogus9-11b.workers.dev"

# RapidAPI pricing page of the default (cybersecurity) v2 listing.
RAPIDAPI_SUBSCRIBE_URL = (
    "https://rapidapi.com/%EC%9E%A5%EB%8C%80%ED%98%84/api/"
    "cybersecurity-vulnerabilities-and-exploits-api/pricing"
)

DEFAULT_TIMEOUT = 30.0


@dataclass(frozen=True)
class Config:
    api_key: str = ""
    style: str = "rapidapi"
    base_url: str = DEFAULT_RAPIDAPI_BASE
    timeout: float = DEFAULT_TIMEOUT
    subscribe_url: str = RAPIDAPI_SUBSCRIBE_URL

    @property
    def has_key(self) -> bool:
        return bool(self.api_key)

    @property
    def rapidapi_host(self) -> str:
        from urllib.parse import urlsplit

        return urlsplit(self.base_url).netloc or DEFAULT_RAPIDAPI_HOST

    def safe_summary(self) -> dict:
        """Config summary that never includes the API key."""
        return {
            "mode": "live" if self.has_key else "demo",
            "style": self.style,
            "base_url": self.base_url,
            "api_key_set": self.has_key,
        }


def load_config(env: dict | None = None) -> Config:
    env = os.environ if env is None else env
    api_key = str(env.get("DATAHUB_API_KEY") or "").strip()
    style = str(env.get("DATAHUB_API_STYLE") or "").strip().lower()
    base_url = str(env.get("DATAHUB_BASE_URL") or "").strip()
    subscribe_url = str(env.get("DATAHUB_SUBSCRIBE_URL") or "").strip() or RAPIDAPI_SUBSCRIBE_URL

    aliases = {
        "zyla": "x-zyla-secret",
        "x-zyla-secret": "x-zyla-secret",
        "worker": "bearer",
        "bearer": "bearer",
        "rapidapi": "rapidapi",
    }
    if style and style not in aliases:
        raise ValueError(
            f"Unsupported DATAHUB_API_STYLE '{style}'. Use rapidapi, bearer or x-zyla-secret."
        )
    if not style:
        if base_url and "rapidapi.com" not in base_url.lower():
            style = "bearer"
        else:
            style = "rapidapi"
    style = aliases[style]

    if not base_url:
        base_url = DEFAULT_RAPIDAPI_BASE if style == "rapidapi" else DEFAULT_WORKER_BASE
    base_url = base_url.rstrip("/")

    try:
        timeout = float(env.get("DATAHUB_TIMEOUT") or DEFAULT_TIMEOUT)
    except ValueError:
        timeout = DEFAULT_TIMEOUT

    return Config(
        api_key=api_key,
        style=style,
        base_url=base_url,
        timeout=max(1.0, timeout),
        subscribe_url=subscribe_url,
    )
