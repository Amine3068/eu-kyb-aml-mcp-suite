"""End-to-end 3-step EU KYB + E-Invoicing + Global AML Sanctions pipeline.

Chains all three Apify Actors published by `comply-eu`:
  1. comply-eu/france-company-kyb-mcp         (SIRENE + BODACC + E-Invoicing 2027)
  2. comply-eu/eu-vies-peppol-lei-kyb-mcp     (EU-27 VIES + OpenPeppol + GLEIF LEI/BIC)
  3. comply-eu/aml-sanctions-screening-mcp    (OFAC SDN + EU FSF + UN + FR Gel)

Usage:
    python examples/kyb_aml_pipeline.py --dry-run
    APIFY_TOKEN=apify_api_xxx python examples/kyb_aml_pipeline.py --company "Qonto" --vat "FR10819489626"
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def compute_overall_decision(fr_rec: dict | None, eu_rec: dict | None, aml_rec: dict | None) -> str:
    if aml_rec and aml_rec.get("verdict") == "HIGH_CONFIDENCE_MATCH":
        return "BLOCK_SANCTIONS_HIT"
    if aml_rec and aml_rec.get("verdict") == "POTENTIAL_MATCH":
        return "MANUAL_REVIEW_AML"
    if fr_rec and (fr_rec.get("bodacc_solvency") or {}).get("solvency_risk") in ("HIGH", "CLOSED"):
        return "MANUAL_REVIEW_INSOLVENCY"
    if eu_rec and (eu_rec.get("vies") or {}).get("is_valid") is False:
        return "BLOCK_INVALID_EU_VAT"
    return "APPROVED_LOW_RISK"


def run_dry_demo() -> dict:
    fr_demo = {
        "siren": "819489626",
        "legal_name": "QONTO (QONTO)",
        "tva_intracom": "FR10819489626",
        "e_invoicing_france": {"phase": "PHASE_1_MANDATORY_EMISSION_LIVE_2026_09"},
        "bodacc_solvency": {"solvency_risk": "LOW", "insolvency_notices_count": 0},
    }
    eu_demo = {
        "vat_number": "FR10819489626",
        "vies": {"is_valid": True, "vies_status": "OK"},
        "peppol": {"peppol_ready": True, "primary_participant_id": "0225:819489626"},
        "gleif": {"lei": "969500OQW41JH71ZPA06", "bic_codes": ["QNTOFRP1XXX"]},
        "e_invoicing_mandate": {"compliance_verdict": "COMPLIANT_PEPPOL_READY"},
    }
    aml_demo = {
        "query_name": "Qonto",
        "verdict": "CLEAR",
        "risk_level": "LOW",
        "best_score": 0.0,
        "lists_checked": ["US_OFAC_SDN", "EU_FSF", "UN_SC"],
    }
    return {
        "mode": "dry_run",
        "decision": compute_overall_decision(fr_demo, eu_demo, aml_demo),
        "france_kyb": fr_demo,
        "eu_vies_peppol_lei": eu_demo,
        "aml_sanctions": aml_demo,
    }


def run_live(company: str, vat: str, token: str) -> dict:
    try:
        from apify_client import ApifyClient
    except ImportError:
        print("Install apify-client first: pip install apify-client", file=sys.stderr)
        raise SystemExit(2)

    client = ApifyClient(token)

    fr_run = client.actor("comply-eu/france-company-kyb-mcp").call(
        run_input={"query": company, "maxResults": 1, "includeBodacc": True}
    )
    fr_items = list(client.dataset(fr_run["defaultDatasetId"]).iterate_items())
    fr_rec = fr_items[0] if fr_items else None

    target_vat = vat or (fr_rec.get("tva_intracom") if fr_rec else "")
    eu_rec = None
    if target_vat:
        eu_run = client.actor("comply-eu/eu-vies-peppol-lei-kyb-mcp").call(
            run_input={"vatNumbers": [target_vat], "includePeppol": True, "includeGleifLei": True}
        )
        eu_items = list(client.dataset(eu_run["defaultDatasetId"]).iterate_items())
        eu_rec = eu_items[0] if eu_items else None

    aml_run = client.actor("comply-eu/aml-sanctions-screening-mcp").call(
        run_input={"names": [company], "entityType": "company", "minMatchScore": 0.82}
    )
    aml_items = list(client.dataset(aml_run["defaultDatasetId"]).iterate_items())
    aml_rec = aml_items[0] if aml_items else None

    return {
        "mode": "live",
        "decision": compute_overall_decision(fr_rec, eu_rec, aml_rec),
        "france_kyb": fr_rec,
        "eu_vies_peppol_lei": eu_rec,
        "aml_sanctions": aml_rec,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="EU KYB + E-Invoicing + AML MCP 3-Actor pipeline")
    parser.add_argument("--company", default="Qonto", help="Company legal name or SIREN")
    parser.add_argument("--vat", default="FR10819489626", help="EU VAT number (optional for French companies)")
    parser.add_argument("--dry-run", action="store_true", help="Run offline demo using verified benchmark payloads")
    args = parser.parse_args()

    if args.dry_run:
        result = run_dry_demo()
    else:
        token = os.environ.get("APIFY_TOKEN", "").strip()
        if not token:
            print("Set APIFY_TOKEN environment variable or pass --dry-run.", file=sys.stderr)
            raise SystemExit(1)
        result = run_live(args.company, args.vat, token)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
