# EU KYB, Peppol E-Invoicing, 4-List AML & Public Tenders MCP Suite

[![CI & MCP Publish](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions/workflows/ci-and-publish-mcp.yml/badge.svg)](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions)
[![API Healthcheck](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions/workflows/api-healthcheck.yml/badge.svg)](https://github.com/Amine3068/eu-kyb-aml-mcp-suite/actions/workflows/api-healthcheck.yml)
[![Amine3068/eu-kyb-aml-mcp-suite MCP server](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite/badges/score.svg)](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite)
[![Live Storefront](https://img.shields.io/badge/Live%20Demo-Playground%20%26%20Calc-0EA5E9?style=flat-square)](https://amine3068.github.io/eu-kyb-aml-mcp-suite/)
[![Apify Flagship 360°](https://img.shields.io/badge/Apify-360%C2%B0%20Supplier%20Audit-F59E0B?style=flat-square)](https://apify.com/comply-eu/eu-supplier-kyb-aml-audit-mcp)
[![Apify Actor #1](https://img.shields.io/badge/Apify-France%20KYB%20%2B%20BODACC-2563EB?style=flat-square)](https://apify.com/comply-eu/france-company-kyb-mcp)
[![Apify Actor #2](https://img.shields.io/badge/Apify-EU%20VIES%20%2B%20Peppol%20%2B%20LEI-10B981?style=flat-square)](https://apify.com/comply-eu/eu-vies-peppol-lei-kyb-mcp)
[![Apify Actor #3](https://img.shields.io/badge/Apify-AML%204--List%20(OFAC%2FEU%2FUN%2FUK)-F97316?style=flat-square)](https://apify.com/comply-eu/aml-sanctions-screening-mcp)
[![Apify Actor #5](https://img.shields.io/badge/Apify-EU%2FFR%2FUK%20Public%20Tenders-8B5CF6?style=flat-square)](https://apify.com/comply-eu/eu-public-tenders-procurement-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate?style=flat-square)](LICENSE)

> **Live Storefront, Cost Calculator & Interactive Playground:** https://amine3068.github.io/eu-kyb-aml-mcp-suite/

Production-ready **MCP server (`v0.5.0`, `server.json` + GHCR OCI image + Python `FastMCP`) & starter kit** connecting **Claude Desktop**, **Cursor**, **Docker**, **n8n**, and **Python** agents to **5 fast, HTTP-only Apify Actors** backed directly by official US, EU, UN, **2026 UK FCDO**, UK Contracts Finder, and French government open registries.

- **Zero API keys** for underlying registries
- **Zero headless browser overhead** (`3–12 s` single checks; **Bulk CSV / Google Sheets up to `2,000–5,000` rows/run**)
- **Pay-Per-Event pricing** with platform compute costs included free (`$0` `apify-actor-start` fee)
- **Official 2026 UK FCDO Unified Sanctions List** (replaces retired OFSI `ConList.csv` shut down Jan 28, 2026)

---

## Architecture (`v0.5.0` — 5 Read-Only MCP Tools)

```mermaid
flowchart LR
    A["Supplier / Lead / Keyword / CSV"] --> B["#4 Flagship 360° Audit<br/>All 8 registries + Directors AML"]
    A --> C["#1 France KYB & BODACC<br/>SIRENE · TVA · E-Invoicing 2027 (5,000)"]
    A --> D["#2 EU VIES + Peppol + LEI<br/>EU-27+XI VAT · Peppol · BIC (2,000)"]
    A --> E["#3 4-List AML Sanctions<br/>OFAC · EU FSF · UN · UK FCDO (2,000)"]
    A --> F["#5 EU/FR/UK Public Tenders<br/>TED v3 · BOAMP · UK CF (2,000)"]
    B & C & D & E & F --> G["Claude / Cursor / Docker / n8n"]
```

---

## Live Apify Store Suite (`5/5` Listed)

| Tool / Step | Actor | Official Registries & Batch Cap | Base Price |
| --- | --- | --- | --- |
| ★ `audit_eu_supplier_360` | **[comply-eu/eu-supplier-kyb-aml-audit-mcp](https://apify.com/comply-eu/eu-supplier-kyb-aml-audit-mcp)** | **Flagship 360° Audit:** all 8 registries + director AML (**CSV up to 2,000**) | **`$0.015`** / supplier (Gold `$10.50 / 1k`) |
| 1 `lookup_france_company_kyb` | **[comply-eu/france-company-kyb-mcp](https://apify.com/comply-eu/france-company-kyb-mcp)** | INSEE SIRENE + DILA BODACC (**Bulk/CSV up to 5,000**) | `$0.005` / company (Gold `$3.50 / 1k`) |
| 2 `verify_eu_vat_peppol_lei` | **[comply-eu/eu-vies-peppol-lei-kyb-mcp](https://apify.com/comply-eu/eu-vies-peppol-lei-kyb-mcp)** | EC VIES + OpenPeppol + GLEIF LEI/BIC (**CSV up to 2,000**) | `$0.004` / entity (Gold `$2.80 / 1k`) |
| 3 `screen_aml_sanctions` | **[comply-eu/aml-sanctions-screening-mcp](https://apify.com/comply-eu/aml-sanctions-screening-mcp)** | **4 / 4 live (`35,130+`):** OFAC + EU FSF + UN SC + **2026 UK FCDO** (**CSV up to 2,000**) | `$0.005` / entity (Gold `$3.50 / 1k`) |
| 5 `search_eu_public_tenders` | **[comply-eu/eu-public-tenders-procurement-mcp](https://apify.com/comply-eu/eu-public-tenders-procurement-mcp)** | **EU-27 TED v3 + France BOAMP + UK Contracts Finder OCDS** (up to 2,000/run) | `$0.005` / tender (Gold `$3.50 / 1k`) |

> **Total full-stack compliance check (all 3 standalone KYB/AML layers combined):** **`$0.014` / supplier** (`~$0.0098` on Gold Store discount) — vs `$0.25–$2.00+` per check on legacy enterprise KYB suites.

---

## Quick Start

### Option A — 1-Click MCP Client Setup (Claude Desktop, Cursor, VS Code, Windsurf)

**Zero install (Remote Apify MCP Endpoint):**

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

**Local Docker / GHCR (`io.github.Amine3068/eu-kyb-aml-mcp-suite:0.5.0`) — exact file paths:**
- **Claude Desktop:** `claude_desktop_config.json`
- **Cursor:** `.cursor/mcp.json`
- **Windsurf:** `~/.codeium/windsurf/mcp_config.json`

```json
{
  "mcpServers": {
    "eu-kyb-aml": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "APIFY_TOKEN", "ghcr.io/amine3068/eu-kyb-aml-mcp-suite:0.5.0"],
      "env": { "APIFY_TOKEN": "YOUR_APIFY_TOKEN" }
    }
  }
}
```

**VS Code (`.vscode/mcp.json`):**

```json
{
  "servers": {
    "eu-kyb-aml": {
      "type": "stdio",
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "APIFY_TOKEN", "ghcr.io/amine3068/eu-kyb-aml-mcp-suite:0.5.0"],
      "env": { "APIFY_TOKEN": "${input:apify_token}" }
    }
  }
}
```

### Option B — Live Pre-Configured Apify Task Examples (`5/5` Published)

Try ready-to-run SEO tasks directly in Apify Store with zero setup:
1. **#4 Supplier 360° Onboarding Audit:** [EU Supplier 360° Onboarding KYB, Peppol & AML Audit](https://apify.com/comply-eu/eu-supplier-kyb-aml-audit-mcp/examples/eu-supplier-360deg-onboarding-kyb-peppol-aml-audit)
2. **#1 France E-Invoicing & BODACC:** [France E-Invoicing 2026/2027 & BODACC Solvency Checker](https://apify.com/comply-eu/france-company-kyb-mcp/examples/france-e-invoicing-2026-2027-bodacc-solvency-checker)
3. **#2 EU VIES, Peppol & GLEIF LEI:** [EU VAT (VIES), OpenPeppol & GLEIF LEI Batch Checker](https://apify.com/comply-eu/eu-vies-peppol-lei-kyb-mcp/examples/eu-vat-vies-openpeppol-gleif-lei-batch-checker)
4. **#3 4-List AML Sanctions Screener:** [OFAC, EU FSF, UN & UK 2026 AML Sanctions Screener](https://apify.com/comply-eu/aml-sanctions-screening-mcp/examples/ofac-eu-fsf-un-uk-2026-aml-sanctions-screener)
5. **#5 EU/FR/UK Public Tenders Monitor:** [EU, France & UK IT/Cloud Public Tenders Monitor](https://apify.com/comply-eu/eu-public-tenders-procurement-mcp/examples/eu-france-uk-it-cloud-public-tenders-monitor)

### Option C — Local Installable Python MCP Server (`mcp_server.py`)

```bash
pip install git+https://github.com/Amine3068/eu-kyb-aml-mcp-suite.git
export APIFY_TOKEN="your_token"
eu-kyb-aml-mcp
```

Exposes **5 native read-only MCP tools** (`verb_noun` naming, full Pydantic `Field` constraints + `examples`, `ToolAnnotations`): **`audit_eu_supplier_360`**, `lookup_france_company_kyb`, `verify_eu_vat_peppol_lei`, `screen_aml_sanctions`, and **`search_eu_public_tenders`**.

### Option D — Python Pipeline, 5 Top-Tier n8n AI+HITL Workflows & 3 Starter Workbooks

```bash
pip install apify-client
export APIFY_TOKEN="your_token"
python examples/kyb_aml_pipeline.py --company "Qonto" --vat "FR10819489626"
python examples/kyb_aml_pipeline.py --dry-run
```

Ready-to-import **Top-Tier n8n AI + Human-in-the-Loop Workflows** (dual `Form Trigger` + `Schedule`, validation & `Incomplete_Rows`, 30-day TTL / chunking, `3x` retries + `onError` ops alerts, **LangChain AI Agents + Structured Output Parsers (`gpt-4o-mini`)**, **Slack `sendAndWait` HITL Approve/Reject**, immutable `Audit_Log`, HTML KPI digest) + **1-click multi-tab Excel/Google Sheets starter workbooks**:
1. [`examples/n8n_v3_hybrid_ai_agent_kyb_hitl.json`](examples/n8n_v3_hybrid_ai_agent_kyb_hitl.json) — **46 nodes** (`38` functional + `8` sticky) — **Hybrid Multi-Registry Flagship:** Free Gov APIs (`SIRENE` + `GLEIF`) + `ComplyEU 360°` + `2` AI Agents + Structured Output + Slack HITL · Workbook: [`complyeu_suppliers_workbook.xlsx`](examples/complyeu_suppliers_workbook.xlsx)
2. [`examples/n8n_ai_eu_kyb_hitl_approval_workflow.json`](examples/n8n_ai_eu_kyb_hitl_approval_workflow.json) — **44 nodes** (`36` functional + `8` sticky) — EU Supplier KYB & AML Onboarding with OpenAI Memos & Slack HITL (n8n Creator `#26799`) · Workbook: [`complyeu_suppliers_workbook.xlsx`](examples/complyeu_suppliers_workbook.xlsx)
3. [`examples/n8n_eu_tenders_daily_monitor.json`](examples/n8n_eu_tenders_daily_monitor.json) — **36 nodes** (`29` functional + `7` sticky) — AI Bid Qualification Agent + EU TED / France BOAMP / UK Public Tenders + Slack HITL Bid/No-Bid · Workbook: [`complyeu_tenders_workbook.xlsx`](examples/complyeu_tenders_workbook.xlsx)
4. [`examples/n8n_france_sirene_bulk_enrich.json`](examples/n8n_france_sirene_bulk_enrich.json) — **38 nodes** (`31` functional + `7` sticky) — AI Credit Risk Analyst + French SIRENE, BODACC & E-Invoicing 2026/2027 Waves + Slack HITL Override · Workbook: [`complyeu_france_kyb_workbook.xlsx`](examples/complyeu_france_kyb_workbook.xlsx)
5. [`examples/n8n_eu_kyb_aml_workflow.json`](examples/n8n_eu_kyb_aml_workflow.json) — **32 nodes** (`25` functional + `7` sticky) — Deterministic-only version (zero OpenAI key required)

---

## Glama MCP Registry & Quality Score

Browse tool definitions, inspect TDQS scores (**`4/4` tools rated `A`** on `v0.4.0`, `v0.5.0` upgrades schemas to `5` tools with full `examples`/`pattern` constraints), or test online via [Glama MCP Directory](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite):

[![eu-kyb-aml-mcp-suite MCP server](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite/badge)](https://glama.ai/mcp/servers/Amine3068/eu-kyb-aml-mcp-suite)

## Legal & Data Sources

All 5 Actors query **public official legal-entity, sanctions & procurement registries** only (zero private EU personal contact scraping, zero paywall bypassing). Always perform human review before taking legal or payment-blocking actions on potential sanctions matches.

## License

MIT — see [`LICENSE`](LICENSE).
