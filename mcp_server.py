"""Installable Python MCP server exposing 4 HTTP-only EU KYB & AML Apify Actors.

Requires `APIFY_TOKEN` in environment when invoking live tools.
"""

from __future__ import annotations

import json
import os
from typing import Annotated, Any, Literal

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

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


@mcp.tool(
    annotations=ToolAnnotations(
        title="Lookup French Company KYB & BODACC Solvency",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def lookup_france_company_kyb(
    query: Annotated[
        str,
        Field(
            min_length=1,
            description=(
                "French company legal name, 9-digit SIREN, or 14-digit SIRET "
                "(e.g. 'Qonto', 'Mistral AI', '819489626'). Required."
            ),
        ),
    ],
    department: Annotated[
        str,
        Field(
            description=(
                "Optional 2-digit French department code filter (e.g. '75' Paris, '69' Lyon, '33' Bordeaux). "
                "Leave empty to search nationwide."
            ),
        ),
    ] = "",
    naf_code: Annotated[
        str,
        Field(
            description=(
                "Optional official INSEE NAF/APE activity code filter (e.g. '62.01Z', '70.22Z'). "
                "Leave empty to match any sector."
            ),
        ),
    ] = "",
    include_bodacc: Annotated[
        bool,
        Field(
            description=(
                "If true (default), queries official DILA BODACC notices for solvency risk "
                "(LOW/MEDIUM/HIGH/CLOSED) and insolvency filings; set false for faster SIRENE-only lookup."
            ),
        ),
    ] = True,
    max_results: Annotated[
        int,
        Field(
            ge=1,
            le=100,
            description="Maximum number of active French companies returned per call (range 1–100, default 5).",
        ),
    ] = 5,
) -> str:
    """Lookup French legal entities in live INSEE SIRENE and DILA BODACC open registries.

    Use this tool exclusively for French companies (directors, revenue, insolvency filings, Facturation Electronique 2026/2027 phase); use `verify_eu_vat_peppol_lei` for EU-27 VIES/Peppol/LEI checks and `screen_aml_sanctions` for watchlist screening.
    Read-only metered call ($0.005/company via `APIFY_TOKEN`, returns `[]` if no active entity matches, HTTP errors surface explicitly).
    """
    payload = {
        "query": query,
        "department": department,
        "nafCode": naf_code,
        "activeOnly": True,
        "includeBodacc": include_bodacc,
        "maxResults": max(1, min(int(max_results), 100)),
    }
    items = await _run_actor("comply-eu~france-company-kyb-mcp", payload)
    return json.dumps(items, ensure_ascii=False, indent=2)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Verify EU VAT (VIES), Peppol & GLEIF LEI",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def verify_eu_vat_peppol_lei(
    vat_numbers: Annotated[
        list[str] | None,
        Field(
            description=(
                "Primary input mode: list of up to 200 EU-27 + Northern Ireland (XI) VAT numbers "
                "(e.g. ['BE0202239951', 'FR10819489626']). Spaces, dots, and dashes are stripped automatically; "
                "GR maps to EL for VIES. Leave empty only when using company_query fallback."
            ),
        ),
    ] = None,
    company_query: Annotated[
        str,
        Field(
            description=(
                "Fallback input mode when VAT number is unknown: company legal name or local registry ID "
                "to search OpenPeppol Directory and GLEIF LEI. Ignored if vat_numbers is non-empty."
            ),
        ),
    ] = "",
    country_code: Annotated[
        str,
        Field(
            description=(
                "Optional 2-letter ISO country code (e.g. 'BE', 'FR', 'DE', 'NL', 'IT', 'ES', 'PL') "
                "to scope company_query fallback lookups and prevent cross-border name collisions."
            ),
        ),
    ] = "",
    requester_vat: Annotated[
        str,
        Field(
            description=(
                "Optional valid EU VAT number of the querying company (e.g. 'BE0202239951') "
                "to obtain an official EC VIES consultation audit identifier (requestIdentifier)."
            ),
        ),
    ] = "",
    include_peppol: Annotated[
        bool,
        Field(
            description=(
                "If true (default), checks live OpenPeppol Directory reachability, canonical participant ID, "
                "and BIS Billing 3.0 / CreditNote / PINT document support."
            ),
        ),
    ] = True,
    include_gleif_lei: Annotated[
        bool,
        Field(
            description=(
                "If true (default), looks up official GLEIF Legal Entity Identifier (LEI), renewal date, "
                "and SWIFT BIC codes using country-scoped matching."
            ),
        ),
    ] = True,
) -> str:
    """Verify EU-27+XI companies live across EC VIES VAT, OpenPeppol Directory, and GLEIF LEI/BIC registries.

    Use this tool for cross-border EU VAT validity, Peppol e-invoicing reachability, and 2026-2030 mandate compliance (supply `vat_numbers` directly, or `company_query` + `country_code` when VAT is unknown); do not use it for French BODACC/directors (`lookup_france_company_kyb`) or sanctions (`screen_aml_sanctions`).
    Read-only metered call ($0.004/entity via `APIFY_TOKEN`, cap 200 VATs/run; transient national VIES outages record `vies_status` cleanly without failing the batch).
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
    items = await _run_actor("comply-eu~eu-vies-peppol-lei-kyb-mcp", payload)
    return json.dumps(items, ensure_ascii=False, indent=2)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Screen Names Against 4 Official AML Sanctions Lists",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def screen_aml_sanctions(
    names: Annotated[
        list[str],
        Field(
            min_length=1,
            max_length=200,
            description=(
                "List of 1 to 200 person or company names to screen "
                "(e.g. ['Sberbank', 'Qonto', 'Aerocaribbean Airlines']). Entries beyond 200 are truncated."
            ),
        ),
    ],
    entity_type: Annotated[
        Literal["all", "company", "person"],
        Field(
            description=(
                "Restrict watchlist matches to 'company' (legal entities), 'person' (individuals), "
                "or 'all' (default, no type filter)."
            ),
        ),
    ] = "all",
    min_match_score: Annotated[
        float,
        Field(
            ge=0.6,
            le=1.0,
            description=(
                "Minimum composite fuzzy/Soundex similarity threshold in [0.60, 1.00] "
                "(default 0.82 balances typo recall and low false positives; >=0.92 flags HIGH_CONFIDENCE_MATCH)."
            ),
        ),
    ] = 0.82,
    max_matches_per_entity: Annotated[
        int,
        Field(
            ge=1,
            le=20,
            description="Maximum ranked watchlist hits returned per screened name (range 1–20, default 5).",
        ),
    ] = 5,
    include_france_gel: Annotated[
        bool,
        Field(
            description=(
                "Optional: if true, also queries France DG Tresor Gel des Avoirs "
                "(default false because the French feed intermittently times out; timeouts degrade gracefully without failing the run)."
            ),
        ),
    ] = False,
) -> str:
    """Screen up to 200 names live against 4 official AML sanctions lists (US OFAC SDN+ALT, EU FSF, UN SC, 2026 UK FCDO).

    Use this tool for first-line sanctions compliance checks before onboarding or paying counterparties; it covers official government sanctions lists only (not PEP or adverse-media screening) and is distinct from KYB tools (`lookup_france_company_kyb`, `verify_eu_vat_peppol_lei`).
    Read-only metered call ($0.005/entity via `APIFY_TOKEN`, Unicode + Soundex + space-collapsed matching; clean entities return verdict `CLEAR` and manual verification is advised on hits).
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
    items = await _run_actor("comply-eu~aml-sanctions-screening-mcp", payload, timeout=120.0)
    return json.dumps(items, ensure_ascii=False, indent=2)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Audit EU Supplier 360° (KYB, Peppol & 4-List AML)",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def audit_eu_supplier_360(
    suppliers: Annotated[
        list[str],
        Field(
            min_length=1,
            max_length=50,
            description=(
                "List of 1 to 50 suppliers mixing company names (e.g. 'Qonto', 'Sberbank'), "
                "9-digit French SIRENs (e.g. '819489626'), or EU-27+XI VAT numbers "
                "(e.g. 'BE0202239951', 'FR10819489626'). Entries beyond 50 are truncated."
            ),
        ),
    ],
    include_france_registry: Annotated[
        bool,
        Field(
            description=(
                "If true (default), enriches French suppliers with INSEE SIRENE details, "
                "TVA intracom, top 5 directors, revenue, BODACC solvency risk, and E-Invoicing 2026/2027 phase."
            ),
        ),
    ] = True,
    include_eu_vies_peppol_lei: Annotated[
        bool,
        Field(
            description=(
                "If true (default), verifies live EU-27+XI VIES VAT validity, OpenPeppol e-invoicing "
                "reachability, GLEIF LEI/SWIFT BIC codes, and 2026-2030 mandate compliance."
            ),
        ),
    ] = True,
    include_aml_sanctions: Annotated[
        bool,
        Field(
            description=(
                "If true (default), screens each supplier live against 4 official AML sanctions lists "
                "(US OFAC SDN+ALT, EU FSF, UN SC, and 2026 UK FCDO Unified Sanctions List; 35,130+ entries)."
            ),
        ),
    ] = True,
    screen_directors_aml: Annotated[
        bool,
        Field(
            description=(
                "If true (default), automatically screens up to 5 retrieved French SIRENE directors "
                "against the preloaded 4-list AML index with zero extra download time."
            ),
        ),
    ] = True,
    include_france_gel: Annotated[
        bool,
        Field(
            description=(
                "Optional: if true, also queries France DG Tresor Gel des Avoirs "
                "(default false because the French feed intermittently times out; timeouts degrade gracefully)."
            ),
        ),
    ] = False,
    requester_vat: Annotated[
        str,
        Field(
            description=(
                "Optional own EU VAT number (e.g. 'BE0202239951') to obtain an official EC VIES "
                "consultation audit identifier (requestIdentifier)."
            ),
        ),
    ] = "",
    min_match_score: Annotated[
        float,
        Field(
            ge=0.6,
            le=1.0,
            description=(
                "Minimum composite fuzzy/Soundex AML similarity threshold in [0.60, 1.00] "
                "(default 0.82 balances typo recall and low false positives)."
            ),
        ),
    ] = 0.82,
) -> str:
    """Run a one-call 360-degree EU supplier compliance audit across KYB, Peppol e-invoicing, and 4-list AML (company + directors).

    Use this flagship tool whenever onboarding or reviewing an EU/French supplier end-to-end; it returns one deterministic decision (`APPROVED`, `MANUAL_REVIEW`, or `BLOCKED`), a 0-100 risk score, risk flags, and executive summary. Use the standalone tools (`lookup_france_company_kyb`, `verify_eu_vat_peppol_lei`, `screen_aml_sanctions`) when only a single compliance layer is needed.
    Read-only metered call ($0.015/supplier via `APIFY_TOKEN`, cap 50 suppliers/run; official public registries only, manual review advised before blocking payments).
    """
    payload = {
        "suppliers": suppliers[:50],
        "includeFranceRegistry": bool(include_france_registry),
        "includeEuViesPeppolLei": bool(include_eu_vies_peppol_lei),
        "includeAmlSanctions": bool(include_aml_sanctions),
        "screenDirectorsAml": bool(screen_directors_aml),
        "includeFranceGel": bool(include_france_gel),
        "requesterVat": requester_vat.strip(),
        "minMatchScore": max(0.6, min(float(min_match_score), 1.0)),
    }
    items = await _run_actor("comply-eu~eu-supplier-kyb-aml-audit-mcp", payload, timeout=150.0)
    return json.dumps(items, ensure_ascii=False, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
