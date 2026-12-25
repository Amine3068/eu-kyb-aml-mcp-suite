# EU KYB, Peppol E-Invoicing & Global AML Sanctions MCP Suite

[![Live Storefront](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0EA5E9?style=flat-square)](https://amine3068.github.io/eu-kyb-aml-mcp-suite/)
[![Apify Actor #1](https://img.shields.io/badge/Apify-France%20KYB%20%2B%20BODACC-2563EB?style=flat-square)](https://apify.com/bitmap/france-company-kyb-mcp)
[![Apify Actor #2](https://img.shields.io/badge/Apify-EU%20VIES%20%2B%20Peppol%20%2B%20LEI-10B981?style=flat-square)](https://apify.com/bitmap/eu-vies-peppol-lei-kyb-mcp)
[![Apify Actor #3](https://img.shields.io/badge/Apify-AML%20Sanctions%20Screening-F97316?style=flat-square)](https://apify.com/bitmap/aml-sanctions-screening-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate?style=flat-square)](LICENSE)

> **Live Interactive Storefront & Cost Calculator:** https://amine3068.github.io/eu-kyb-aml-mcp-suite/

Production-ready **MCP server & starter kit** connecting **Claude Desktop**, **Cursor**, **n8n**, and **Python** agents to **3 fast, HTTP-only Apify Actors** backed directly by official US, EU, UN, and French government open registries.

- **Zero API keys** for underlying registries
- **Zero headless browser overhead** (runs in `3–9 s` with compact `< 2 KB` JSON payloads)
- **Pay-Per-Event pricing** with platform compute costs included free (no `apify-actor-start` fee)

---

## Architecture (3-Step Compliance Pipeline)

```mermaid
flowchart LR
    A["Supplier / Lead Name or EU VAT"] --> B["Actor #1: France KYB & BODACC<br/>SIRENE · TVA · Directors · E-Invoicing 2027"]
    A --> C["Actor #2: EU VIES + Peppol + LEI<br/>EU-27+XI VAT · OpenPeppol ID · SWIFT BIC"]
    A --> D["Actor #3: AML Sanctions Screening<br/>28,600+ OFAC · EU FSF · UN · FR Gel"]
    B --> E["Structured KYB / AML Decision"]
    C --> E
    D --> E
    E --> F["Claude / Cursor / n8n / ERP"]
```

---

## Live Apify Store Suite & Verified Benchmarks

| Step | Actor | Official Registries | Verified Speed | Base Price |
| --- | --- | --- | --- | --- |
| 1 | **[bitmap/france-company-kyb-mcp](https://apify.com/bitmap/france-company-kyb-mcp)** | INSEE SIRENE (`api.gouv.fr`) + DILA BODACC | `3 s` (`Qonto`) | `$0.005` / company (Gold `$3.50 / 1k`) |
| 2 | **[bitmap/eu-vies-peppol-lei-kyb-mcp](https://apify.com/bitmap/eu-vies-peppol-lei-kyb-mcp)** | EC VIES + OpenPeppol + GLEIF LEI/BIC + EU-27 Rules | `4–6 s` (`BE` + `FR`) | `$0.004` / entity (Gold `$2.80 / 1k`) |
| 3 | **[bitmap/aml-sanctions-screening-mcp](https://apify.com/bitmap/aml-sanctions-screening-mcp)** | US OFAC SDN (`19,635`) + EU FSF (`8,009`) + UN (`1,008`) + FR | `8–9 s` (`28,652` entries) | `$0.005` / entity (Gold `$3.50 / 1k`) |

> **Total full-stack check (all 3 Actors combined):** **`$0.014` / supplier** (`~$0.0098` on Gold Store discount) — compared to `$0.25–$2.00+` per check on legacy enterprise KYB suites.

---

## Quick Start

### Option A — Remote Apify MCP Endpoint (Zero Install)

Copy [`examples/claude_desktop_config.json`](examples/claude_desktop_config.json) into your MCP config:
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["mcp-remote", "https://mcp.apify.com"]
    }
  }
}
```

### Option B — Local Installable Python MCP Server (`mcp_server.py`)

```bash
pip install git+https://github.com/Amine3068/eu-kyb-aml-mcp-suite.git
export APIFY_TOKEN="your_token"
eu-kyb-aml-mcp
```

Exposes 3 native MCP tools: `france_company_kyb`, `eu_vies_peppol_lei_kyb`, and `aml_sanctions_screen`.

### Option C — Python End-to-End Pipeline

```bash
pip install apify-client
export APIFY_TOKEN="your_token"
python examples/kyb_aml_pipeline.py --company "Qonto" --vat "FR10819489626"
# Offline preview without token:
python examples/kyb_aml_pipeline.py --dry-run
```

### Option D — n8n Workflow (One-Click Import)

Import [`examples/n8n_eu_kyb_aml_workflow.json`](examples/n8n_eu_kyb_aml_workflow.json) into n8n, plug in your Apify token, and automate vendor onboarding with an automatic `CLEAR` vs `REVIEW_REQUIRED` compliance gate.

---

## Legal & Data Sources

All 3 Actors query **public official legal-entity & sanctions registries** only (zero private EU personal contact scraping, zero paywall bypassing). Always perform human review before taking legal or payment-blocking actions on potential sanctions matches.

## License

MIT — see [`LICENSE`](LICENSE).
