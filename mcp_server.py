"""Installable Python MCP server exposing the 3 live EU KYB & AML Apify Actors.

Requires `APIFY_TOKEN` in environment when invoking live tools.
"""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("eu-kyb-aml-mcp-suite")

APIFY_SYNC_URL = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"


def _require_token() -> str:
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "Missing APIFY_TOKEN environment variable. Create a free token at "
            "https://console.apify.com/settings/integrations and set APIFY_TOKEN."
        )
    return token


async def _run_actor(actor_id: str, payload: dict[str, Any], timeout: float = 90.0) -> list[dict[str, Any]]:
    token = _require_token()
    url = APIFY_SYNC_URL.format(actor=actor_id)
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(url, params={"token": token}, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else [data]


@mcp.tool()
async def france_company_kyb(
    query: str,
    department: str = "",
    naf_code: str = "",
    include_bodacc: bool = True,
    max_results: int = 5,
) -> str:
    """Enrich French companies via official SIRENE + BODACC open registries.

    Returns SIREN/SIRET, statutory TVA intracommunautaire, directors, revenue,
    BODACC insolvency risk (LOW/MEDIUM/HIGH/CLOSED), and France E-Invoicing 2026/2027 phase.
    """
    payload = {
        "query": query,
        "department": department,
        "nafCode": naf_code,
        "activeOnly": True,
        "includeBodacc": include_bodacc,
        "maxResults": max(1, min(int(max_results), 100)),
    }
    items = await _run_actor("bitmap~france-company-kyb-mcp", payload)
    return json.dumps(items, ensure_ascii=False, indent=2)


@mcp.tool()
async def eu_vies_peppol_lei_kyb(
    vat_numbers: list[str] | None = None,
    company_query: str = "",
    country_code: str = "",
    requester_vat: str = "",
    include_peppol: bool = True,
    include_gleif_lei: bool = True,
) -> str:
    """Verify EU-27+XI companies across VIES VAT, OpenPeppol Directory & GLEIF LEI/BIC.

    Returns live VAT validity, optional VIES audit proof (requestIdentifier), canonical
    Peppol participant ID, LEI/SWIFT BIC codes, and EU-27 2026-2030 mandate compliance verdict.
    """
    payload = {
        "vatNumbers": vat_numbers or [],
        "companyQuery": company_query,
        "countryCode": country_code,
        "requesterVat": requester_vat,
        "includePeppol": include_peppol,
        "includeGleifLei": include_gleif_lei,
        "maxResults": max(1, min(len(vat_numbers or []) or 10, 200)),
    }
    items = await _run_actor("bitmap~eu-vies-peppol-lei-kyb-mcp", payload)
    return json.dumps(items, ensure_ascii=False, indent=2)


@mcp.tool()
async def aml_sanctions_screen(
    names: list[str],
    entity_type: str = "all",
    min_match_score: float = 0.82,
    max_matches_per_entity: int = 5,
    include_france_gel: bool = False,
) -> str:
    """Screen up to 200 person or company names across 4 live official AML sanctions lists.

    Checks live US OFAC SDN (+ALT), EU Financial Sanctions (FSF), UN Security Council,
    and 2026 UK FCDO Unified Sanctions List (plus optional France DG Tresor) with
    Unicode + Soundex fuzzy matching.
    """
    payload = {
        "names": names[:200],
        "entityType": entity_type if entity_type in ("all", "company", "person") else "all",
        "minMatchScore": max(0.6, min(float(min_match_score), 1.0)),
        "maxMatchesPerEntity": max(1, min(int(max_matches_per_entity), 20)),
        "includeOfac": True,
        "includeEuFsf": True,
        "includeUn": True,
        "includeUkFcdo": True,
        "includeFranceGel": bool(include_france_gel),
    }
    items = await _run_actor("bitmap~aml-sanctions-screening-mcp", payload, timeout=120.0)
    return json.dumps(items, ensure_ascii=False, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
