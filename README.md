# EU KYB, Peppol E-Invoicing & 4-List AML Sanctions MCP Suite

[![CI & MCP Publish](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions/workflows/ci-and-publish-mcp.yml/badge.svg)](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions)
[![API Healthcheck](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions/workflows/api-healthcheck.yml/badge.svg)](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions/workflows/api-healthcheck.yml)
[![Amine3068/eu-kyb-aml-mcp-suite MCP server](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite/badges/score.svg)](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite)
[![Live Storefront](https://img.shields.io/badge/Live%20Demo-Playground%20%26%20Calc-0EA5E9?style=flat-square)](https://amine3068.github.io/eu-kyb-aml-mcp-suite/)
[![Apify Flagship 360°](https://img.shields.io/badge/Apify-360%C2%B0%20Supplier%20Audit-F59E0B?style=flat-square)](https://apify.com/comply-eu/eu-supplier-kyb-aml-audit-mcp)
[![Apify Actor #1](https://img.shields.io/badge/Apify-France%20KYB%20%2B%20BODACC-2563EB?style=flat-square)](https://apify.com/comply-eu/france-company-kyb-mcp)
[![Apify Actor #2](https://img.shields.io/badge/Apify-EU%20VIES%20%2B%20Peppol%20%2B%20LEI-10B981?style=flat-square)](https://apify.com/comply-eu/eu-vies-peppol-lei-kyb-mcp)
[![Apify Actor #3](https://img.shields.io/badge/Apify-AML%204--List%20(OFAC%2FEU%2FUN%2FUK)-F97316?style=flat-square)](https://apify.com/comply-eu/aml-sanctions-screening-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate?style=flat-square)](LICENSE)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-amine3068-eu-kyb-aml-mcp-suite-e2f25ec3/badge.svg)](https://www.tensorblock.co/mcp/servers/github-amine3068-eu-kyb-aml-mcp-suite-e2f25ec3)


> **Live Storefront, Cost Calculator & Interactive Playground:** https://amine3068.github.io/eu-kyb-aml-mcp-suite/

Production-ready **MCP server (`server.json` + GHCR OCI image + Python `FastMCP`) & starter kit** connecting **Claude Desktop**, **Cursor**, **Docker**, **n8n**, and **Python** agents to **4 fast, HTTP-only Apify Actors** backed directly by official US, EU, UN, **2026 UK FCDO**, and French government open registries.

- **Zero API keys** for underlying registries
- **Zero headless browser overhead** (runs in `3–12 s` with compact `< 2 KB` JSON payloads)
- **Pay-Per-Event pricing** with platform compute costs included free (no `apify-actor-start` fee)
- **Official 2026 UK FCDO Unified Sanctions List** (replaces retired OFSI `ConList.csv` shut down Jan 28, 2026)

---

## Architecture (3-Step Compliance Pipeline)

```mermaid
flowchart LR
    A["Supplier / Lead Name or EU VAT"] --> B["Actor #1: France KYB & BODACC<br/>SIRENE · TVA · Directors · E-Invoicing 2027"]
    A --> C["Actor #2: EU VIES + Peppol + LEI<br/>EU-27+XI VAT · OpenPeppol ID · SWIFT BIC"]
    A --> D["Actor #3: 4-List AML Sanctions<br/>OFAC · EU FSF · UN SC · UK FCDO 2026"]
    B --> E["Structured KYB / AML Decision"]
    C --> E
    D --> E
    E --> F["Claude / Cursor / Docker / n8n"]
```

---

## Live Apify Store Suite & Verified Benchmarks

| Step | Actor | Official Registries | Base Price |
| --- | --- | --- | --- |
| ★ | **[comply-eu/eu-supplier-kyb-aml-audit-mcp](https://apify.com/comply-eu/eu-supplier-kyb-aml-audit-mcp)** | **Flagship 360° All-in-One Audit:** all 8 registries + director AML + `APPROVED`/`MANUAL_REVIEW`/`BLOCKED` | **`$0.015`** / supplier (Gold `$10.50 / 1k`) |
| 1 | **[comply-eu/france-company-kyb-mcp](https://apify.com/comply-eu/france-company-kyb-mcp)** | INSEE SIRENE (`api.gouv.fr`) + DILA BODACC | `$0.005` / company (Gold `$3.50 / 1k`) |
| 2 | **[comply-eu/eu-vies-peppol-lei-kyb-mcp](https://apify.com/comply-eu/eu-vies-peppol-lei-kyb-mcp)** | EC VIES + OpenPeppol + GLEIF LEI/BIC + EU-27 Rules | `$0.004` / entity (Gold `$2.80 / 1k`) |
| 3 | **[comply-eu/aml-sanctions-screening-mcp](https://apify.com/comply-eu/aml-sanctions-screening-mcp)** | **4 / 4 live:** US OFAC SDN + EU FSF + UN SC + **2026 UK FCDO** (+ opt-in FR) | `$0.005` / entity (Gold `$3.50 / 1k`) |

> **Total full-stack check (all 3 Actors combined):** **`$0.014` / supplier** (`~$0.0098` on Gold Store discount) — vs `$0.25–$2.00+` per check on legacy enterprise KYB suites.

---

## Quick Start

### Option A — Remote Apify MCP Endpoint (Zero Install)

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

### Option B — Docker / GHCR OCI Image (`io.github.Amine3068/eu-kyb-aml-mcp-suite`)

```json
{
  "mcpServers": {
    "eu-kyb-aml": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "APIFY_TOKEN", "ghcr.io/amine3068/eu-kyb-aml-mcp-suite:0.4.0"],
      "env": { "APIFY_TOKEN": "YOUR_APIFY_TOKEN" }
    }
  }
}
```

### Option C — Local Installable Python MCP Server (`mcp_server.py`)

```bash
pip install git+https://github.com/Amine3068/eu-kyb-aml-mcp-suite.git
export APIFY_TOKEN="your_token"
eu-kyb-aml-mcp
```

Exposes 4 native read-only MCP tools (`verb_noun` naming, 100% parameter schema docs, `ToolAnnotations`): **`audit_eu_supplier_360`** (Flagship 360° one-call audit across all registries + director AML, `$0.015`/supplier), `lookup_france_company_kyb`, `verify_eu_vat_peppol_lei`, and `screen_aml_sanctions`.

### Option D — Python Pipeline & n8n Workflow

```bash
pip install apify-client
export APIFY_TOKEN="your_token"
python examples/kyb_aml_pipeline.py --company "Qonto" --vat "FR10819489626"
python examples/kyb_aml_pipeline.py --dry-run
```

One-click n8n workflow: [`examples/n8n_eu_kyb_aml_workflow.json`](examples/n8n_eu_kyb_aml_workflow.json).

---

## Glama MCP Registry & Quality Score

Browse tool definitions, inspect quality scores (`aml_sanctions_screen` **A**, `eu_vies_peppol_lei_kyb` **B**), or test online via [Glama MCP Directory](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite):

[![eu-kyb-aml-mcp-suite MCP server](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite/badge)](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite)

## Legal & Data Sources

All 4 Actors query **public official legal-entity & sanctions registries** only (zero private EU personal contact scraping, zero paywall bypassing). Always perform human review before taking legal or payment-blocking actions on potential sanctions matches.

## License

MIT — see [`LICENSE`](LICENSE).
