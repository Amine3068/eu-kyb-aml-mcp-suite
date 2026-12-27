"""Installable Python MCP server exposing 5 HTTP-only EU KYB, AML & Public Tenders Apify Actors.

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


async def _run_actor(actor_id: str, payload: dict[str, Any], timeout: float = 120.0) -> list[dict[str, Any]]:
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
            max_length=200,
            examples=["Qonto", "Mistral AI", "819489626", "FR10819489626"],
            description=(
                "French company legal name, 9-digit SIREN, 14-digit SIRET, or FR VAT number "
                "(e.g. 'Qonto', 'Mistral AI', '819489626'). Required unless using queries/csv_url."
            ),
        ),
    ],
    department: Annotated[
        str,
        Field(
            max_length=3,
            pattern=r"^(\d{2}|2A|2B|97\d)?$",
            examples=["", "75", "69", "33"],
            description=(
                "Optional French department code filter (e.g. '75' Paris, '69' Lyon, '2A' Corse, '976' Mayotte). "
                "Leave empty to search nationwide."
            ),
        ),
    ] = "",
    naf_code: Annotated[
        str,
        Field(
            max_length=10,
            pattern=r"^(\d{2}\.?\d{2}[A-Za-z])?$",
            examples=["", "62.01Z", "70.22Z"],
            description=(
                "Optional official INSEE NAF/APE activity code filter (e.g. '62.01Z', '70.22Z'). "
                "Leave empty to match any sector."
            ),
        ),
    ] = "",
    include_bodacc: Annotated[
        bool,
        Field(
            examples=[True, False],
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
            le=5000,
            examples=[5, 25, 100],
            description="Maximum active French companies returned in search mode (range 1–5000, default 5).",
        ),
    ] = 5,
    csv_url: Annotated[
        str,
        Field(
            max_length=2000,
            pattern=r"^(https?://.+)?$",
            examples=["", "https://docs.google.com/spreadsheets/d/SHEET_ID/edit#gid=0"],
            description=(
                "Optional public HTTP(S) CSV link (comma or semicolon) or Google Sheets share URL "
                "for bulk enrichment of up to 5,000 French SIRENs, SIRETs, FR VATs, or names."
            ),
        ),
    ] = "",
) -> str:
    """Lookup French legal entities in live INSEE SIRENE and DILA BODACC open registries (bulk up to 5,000).

    Use this tool exclusively for French companies (directors, revenue, insolvency filings, Facturation Electronique 2026/2027 phase); use `verify_eu_vat_peppol_lei` for EU-27 VIES/Peppol/LEI checks and `screen_aml_sanctions` for watchlist screening.
    Read-only metered call ($0.005/company via `APIFY_TOKEN`, $0 start fee; HTTP errors surface explicitly).
    """
    payload: dict[str, Any] = {
        "query": query.strip(),
        "department": department.strip(),
        "nafCode": naf_code.strip().upper(),
        "activeOnly": True,
        "includeBodacc": bool(include_bodacc),
        "maxResults": max(1, min(int(max_results), 5000)),
    }
    if csv_url.strip():
        payload["csvUrl"] = csv_url.strip()
    items = await _run_actor("comply-eu~france-company-kyb-mcp", payload, timeout=180.0)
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
        list[str],
        Field(
            default_factory=list,
            max_length=2000,
            examples=[["BE0202239951", "FR10819489626"]],
            description=(
                "Primary input mode: list of up to 2,000 EU-27 + Northern Ireland (XI) VAT numbers "
                "(e.g. ['BE0202239951', 'FR10819489626']). Spaces, dots, and dashes are stripped automatically; "
                "GR maps to EL for VIES. Leave empty only when using company_query or csv_url."
            ),
        ),
    ],
    company_query: Annotated[
        str,
        Field(
            max_length=200,
            examples=["", "Proximus", "Qonto"],
            description=(
                "Fallback input mode when VAT number is unknown: company legal name or local registry ID "
                "to search OpenPeppol Directory and GLEIF LEI. Ignored if vat_numbers is non-empty."
            ),
        ),
    ] = "",
    country_code: Annotated[
        str,
        Field(
            max_length=2,
            pattern=r"^([A-Za-z]{2})?$",
            examples=["", "BE", "FR", "DE", "NL"],
            description=(
                "Optional 2-letter ISO country code (e.g. 'BE', 'FR', 'DE', 'NL', 'IT', 'ES', 'PL') "
                "to scope company_query fallback lookups and prevent cross-border name collisions."
            ),
        ),
    ] = "",
    requester_vat: Annotated[
        str,
        Field(
            max_length=20,
            examples=["", "BE0202239951"],
            description=(
                "Optional valid EU VAT number of the querying company (e.g. 'BE0202239951') "
                "to obtain an official EC VIES consultation audit identifier (requestIdentifier)."
            ),
        ),
    ] = "",
    include_peppol: Annotated[
        bool,
        Field(
            examples=[True, False],
            description=(
                "If true (default), checks live OpenPeppol Directory reachability, canonical participant ID, "
                "and BIS Billing 3.0 / CreditNote / PINT document support."
            ),
        ),
    ] = True,
    include_gleif_lei: Annotated[
        bool,
        Field(
            examples=[True, False],
            description=(
                "If true (default), looks up official GLEIF Legal Entity Identifier (LEI), renewal date, "
                "and SWIFT BIC codes using country-scoped matching."
            ),
        ),
    ] = True,
    csv_url: Annotated[
        str,
        Field(
            max_length=2000,
            pattern=r"^(https?://.+)?$",
            examples=["", "https://docs.google.com/spreadsheets/d/SHEET_ID/edit#gid=0"],
            description=(
                "Optional public HTTP(S) CSV link or Google Sheets share URL containing up to 2,000 EU VAT numbers."
            ),
        ),
    ] = "",
) -> str:
    """Verify EU-27+XI companies live across EC VIES VAT, OpenPeppol Directory, and GLEIF LEI/BIC registries (bulk up to 2,000).

    Use this tool for cross-border EU VAT validity, Peppol e-invoicing reachability, and 2026-2030 mandate compliance (supply `vat_numbers`, `csv_url`, or `company_query` + `country_code`); do not use it for French BODACC/directors (`lookup_france_company_kyb`) or sanctions (`screen_aml_sanctions`).
    Read-only metered call ($0.004/entity via `APIFY_TOKEN`, $0 start fee; transient national VIES outages record `vies_status` cleanly without failing the batch).
    """
    payload: dict[str, Any] = {
        "vatNumbers": vat_numbers[:2000],
        "companyQuery": company_query.strip(),
        "countryCode": country_code.strip().upper(),
        "requesterVat": requester_vat.strip(),
        "includePeppol": bool(include_peppol),
        "includeGleifLei": bool(include_gleif_lei),
        "maxResults": max(1, min(len(vat_numbers) or 10, 2000)),
    }
    if csv_url.strip():
        payload["csvUrl"] = csv_url.strip()
    items = await _run_actor("comply-eu~eu-vies-peppol-lei-kyb-mcp", payload, timeout=180.0)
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
            default_factory=list,
            max_length=2000,
            examples=[["Sberbank", "Qonto", "Aerocaribbean Airlines"]],
            description=(
                "List of 1 to 2,000 person or company names to screen "
                "(e.g. ['Sberbank', 'Qonto', 'Aerocaribbean Airlines']). Leave empty only when using csv_url."
            ),
        ),
    ],
    entity_type: Annotated[
        Literal["all", "company", "person"],
        Field(
            examples=["all", "company", "person"],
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
            examples=[0.82, 0.9],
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
            examples=[5, 10],
            description="Maximum ranked watchlist hits returned per screened name (range 1–20, default 5).",
        ),
    ] = 5,
    include_france_gel: Annotated[
        bool,
        Field(
            examples=[False, True],
            description=(
                "Optional: if true, also queries France DG Tresor Gel des Avoirs "
                "(default false because the French feed intermittently times out; timeouts degrade gracefully without failing the run)."
            ),
        ),
    ] = False,
    csv_url: Annotated[
        str,
        Field(
            max_length=2000,
            pattern=r"^(https?://.+)?$",
            examples=["", "https://docs.google.com/spreadsheets/d/SHEET_ID/edit#gid=0"],
            description=(
                "Optional public HTTP(S) CSV link or Google Sheets share URL containing up to 2,000 names to screen."
            ),
        ),
    ] = "",
) -> str:
    """Screen up to 2,000 names live against 4 official AML sanctions lists (US OFAC SDN+ALT, EU FSF, UN SC, 2026 UK FCDO).

    Use this tool for first-line sanctions compliance checks before onboarding or paying counterparties; it covers official government sanctions lists only (not PEP or adverse-media screening) and is distinct from KYB tools (`lookup_france_company_kyb`, `verify_eu_vat_peppol_lei`).
    Read-only metered call ($0.005/entity via `APIFY_TOKEN`, $0 start fee; Unicode + Soundex + space-collapsed matching; clean entities return verdict `CLEAR` and manual verification is advised on hits).
    """
    payload: dict[str, Any] = {
        "names": names[:2000],
        "entityType": entity_type if entity_type in ("all", "company", "person") else "all",
        "minMatchScore": max(0.6, min(float(min_match_score), 1.0)),
        "maxMatchesPerEntity": max(1, min(int(max_matches_per_entity), 20)),
        "includeOfac": True,
        "includeEuFsf": True,
        "includeUn": True,
        "includeUkFcdo": True,
        "includeFranceGel": bool(include_france_gel),
        "maxNames": 2000,
    }
    if csv_url.strip():
        payload["csvUrl"] = csv_url.strip()
    items = await _run_actor("comply-eu~aml-sanctions-screening-mcp", payload, timeout=180.0)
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
            default_factory=list,
            max_length=2000,
            examples=[["Qonto", "BE0202239951", "Sberbank"]],
            description=(
                "List of 1 to 2,000 suppliers mixing company names (e.g. 'Qonto', 'Sberbank'), "
                "9-digit French SIRENs (e.g. '819489626'), or EU-27+XI VAT numbers "
                "(e.g. 'BE0202239951', 'FR10819489626'). Leave empty only when using csv_url."
            ),
        ),
    ],
    include_france_registry: Annotated[
        bool,
        Field(
            examples=[True, False],
            description=(
                "If true (default), enriches French suppliers with INSEE SIRENE details, "
                "TVA intracom, top 5 directors, revenue, BODACC solvency risk, and E-Invoicing 2026/2027 phase."
            ),
        ),
    ] = True,
    include_eu_vies_peppol_lei: Annotated[
        bool,
        Field(
            examples=[True, False],
            description=(
                "If true (default), verifies live EU-27+XI VIES VAT validity, OpenPeppol e-invoicing "
                "reachability, GLEIF LEI/SWIFT BIC codes, and 2026-2030 mandate compliance."
            ),
        ),
    ] = True,
    include_aml_sanctions: Annotated[
        bool,
        Field(
            examples=[True, False],
            description=(
                "If true (default), screens each supplier live against 4 official AML sanctions lists "
                "(US OFAC SDN+ALT, EU FSF, UN SC, and 2026 UK FCDO Unified Sanctions List; 35,130+ entries)."
            ),
        ),
    ] = True,
    screen_directors_aml: Annotated[
        bool,
        Field(
            examples=[True, False],
            description=(
                "If true (default), automatically screens up to 5 retrieved French SIRENE directors "
                "against the preloaded 4-list AML index with zero extra download time."
            ),
        ),
    ] = True,
    include_france_gel: Annotated[
        bool,
        Field(
            examples=[False, True],
            description=(
                "Optional: if true, also queries France DG Tresor Gel des Avoirs "
                "(default false because the French feed intermittently times out; timeouts degrade gracefully)."
            ),
        ),
    ] = False,
    requester_vat: Annotated[
        str,
        Field(
            max_length=20,
            examples=["", "BE0202239951"],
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
            examples=[0.82, 0.9],
            description=(
                "Minimum composite fuzzy/Soundex AML similarity threshold in [0.60, 1.00] "
                "(default 0.82 balances typo recall and low false positives)."
            ),
        ),
    ] = 0.82,
    csv_url: Annotated[
        str,
        Field(
            max_length=2000,
            pattern=r"^(https?://.+)?$",
            examples=["", "https://docs.google.com/spreadsheets/d/SHEET_ID/edit#gid=0"],
            description=(
                "Optional public HTTP(S) CSV link (comma or semicolon) or Google Sheets share URL "
                "containing up to 2,000 mixed supplier identifiers."
            ),
        ),
    ] = "",
) -> str:
    """Run a one-call 360-degree EU supplier compliance audit across KYB, Peppol e-invoicing, and 4-list AML (company + directors, bulk up to 2,000).

    Use this flagship tool whenever onboarding or reviewing an EU/French supplier end-to-end; it returns one deterministic decision (`APPROVED`, `MANUAL_REVIEW`, or `BLOCKED`), a 0-100 risk score, risk flags, and executive summary. Use the standalone tools (`lookup_france_company_kyb`, `verify_eu_vat_peppol_lei`, `screen_aml_sanctions`) when only a single compliance layer is needed.
    Read-only metered call ($0.015/supplier via `APIFY_TOKEN`, $0 start fee; official public registries only, manual review advised before blocking payments).
    """
    payload: dict[str, Any] = {
        "suppliers": suppliers[:2000],
        "maxSuppliers": 2000,
        "includeFranceRegistry": bool(include_france_registry),
        "includeEuViesPeppolLei": bool(include_eu_vies_peppol_lei),
        "includeAmlSanctions": bool(include_aml_sanctions),
        "screenDirectorsAml": bool(screen_directors_aml),
        "includeFranceGel": bool(include_france_gel),
        "requesterVat": requester_vat.strip(),
        "minMatchScore": max(0.6, min(float(min_match_score), 1.0)),
    }
    if csv_url.strip():
        payload["csvUrl"] = csv_url.strip()
    items = await _run_actor("comply-eu~eu-supplier-kyb-aml-audit-mcp", payload, timeout=180.0)
    return json.dumps(items, ensure_ascii=False, indent=2)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Search EU TED, France BOAMP & UK Public Tenders",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def search_eu_public_tenders(
    keywords: Annotated[
        list[str],
        Field(
            default_factory=list,
            max_length=20,
            examples=[["software", "logiciel"], ["cybersecurity", "cloud"]],
            description=(
                "Optional list of keywords matching tender titles/descriptions (include French terms like "
                "'logiciel' alongside English terms for BOAMP coverage). Empty list returns latest notices."
            ),
        ),
    ],
    countries: Annotated[
        list[str],
        Field(
            default_factory=list,
            max_length=35,
            examples=[[], ["FR", "DE", "GB"]],
            description=(
                "Optional list of 2-letter ISO country codes (e.g. ['FR', 'DE', 'NL', 'BE', 'GB']). "
                "'UK' normalizes to 'GB'. Empty list searches all covered countries."
            ),
        ),
    ],
    cpv_codes: Annotated[
        list[str],
        Field(
            default_factory=list,
            max_length=20,
            examples=[[], ["72000000", "48000000"]],
            description=(
                "Optional Common Procurement Vocabulary (CPV) codes or prefixes (e.g. ['72000000', '48000000'])."
            ),
        ),
    ],
    published_days_back: Annotated[
        int,
        Field(
            ge=1,
            le=365,
            examples=[7, 14, 30],
            description="Only return notices published within the last N days (range 1–365, default 14).",
        ),
    ] = 14,
    open_only: Annotated[
        bool,
        Field(
            examples=[True, False],
            description="If true (default), excludes notices whose submission deadline has already passed.",
        ),
    ] = True,
    france_department: Annotated[
        str,
        Field(
            max_length=3,
            pattern=r"^(\d{2}|2A|2B|97\d)?$",
            examples=["", "75", "69"],
            description="Optional French department code filter applied to BOAMP notices (e.g. '75', '69').",
        ),
    ] = "",
    max_results: Annotated[
        int,
        Field(
            ge=1,
            le=2000,
            examples=[20, 50, 100],
            description="Maximum total public tender notices returned across enabled portals (range 1–2000, default 50).",
        ),
    ] = 50,
    include_eu_ted: Annotated[
        bool,
        Field(
            examples=[True, False],
            description="If true (default), queries the official EU-27+EEA TED v3 procurement search API.",
        ),
    ] = True,
    include_france_boamp: Annotated[
        bool,
        Field(
            examples=[True, False],
            description="If true (default), queries the official French DILA BOAMP OpenDataSoft v2.1 API.",
        ),
    ] = True,
    include_uk_contracts_finder: Annotated[
        bool,
        Field(
            examples=[True, False],
            description="If true (default), queries the official UK Contracts Finder OCDS API.",
        ),
    ] = True,
) -> str:
    """Search live open public procurement tenders across EU-27 TED v3, France BOAMP, and UK Contracts Finder OCDS.

    Use this tool for B2B public-sector lead discovery, RFP monitoring, and daily tender alerts across Europe and the UK; distinct from company KYB/AML verification tools (`audit_eu_supplier_360`, `lookup_france_company_kyb`).
    Read-only metered call ($0.005/tender via `APIFY_TOKEN`, $0 start fee; returns normalized JSON with `source_portal`, `notice_id`, `buyer_name`, `deadline_date`, `cpv_codes`, and `notice_url`).
    """
    payload = {
        "keywords": keywords[:20],
        "countries": countries[:35],
        "cpvCodes": cpv_codes[:20],
        "publishedDaysBack": max(1, min(int(published_days_back), 365)),
        "openOnly": bool(open_only),
        "franceDepartment": france_department.strip(),
        "maxResults": max(1, min(int(max_results), 2000)),
        "includeEuTed": bool(include_eu_ted),
        "includeFranceBoamp": bool(include_france_boamp),
        "includeUkContractsFinder": bool(include_uk_contracts_finder),
    }
    items = await _run_actor("comply-eu~eu-public-tenders-procurement-mcp", payload, timeout=120.0)
    return json.dumps(items, ensure_ascii=False, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
