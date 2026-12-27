import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

WORKFLOWS = [
    (
        "n8n_eu_kyb_aml_workflow.json",
        "Run ComplyEU 360° Batch Audit",
        "https://api.apify.com/v2/acts/comply-eu~eu-supplier-kyb-aml-audit-mcp/run-sync-get-dataset-items",
    ),
    (
        "n8n_eu_tenders_daily_monitor.json",
        "Run ComplyEU EU/FR/UK Public Tenders",
        "https://api.apify.com/v2/acts/comply-eu~eu-public-tenders-procurement-mcp/run-sync-get-dataset-items",
    ),
    (
        "n8n_france_sirene_bulk_enrich.json",
        "Run ComplyEU France KYB Bulk",
        "https://api.apify.com/v2/acts/comply-eu~france-company-kyb-mcp/run-sync-get-dataset-items",
    ),
]


class TestN8nWorkflow(unittest.TestCase):
    def test_all_workflows_valid(self) -> None:
        for fname, http_name, expected_url in WORKFLOWS:
            with self.subTest(workflow=fname):
                raw_text = (ROOT / "examples" / fname).read_text(encoding="utf-8")
                wf = json.loads(raw_text)

                nodes = wf.get("nodes") or []
                self.assertGreaterEqual(len(nodes), 12)
                names = [n["name"] for n in nodes]
                self.assertEqual(len(names), len(set(names)), f"Duplicate node names in {fname}")
                name_set = set(names)

                for src, channels in (wf.get("connections") or {}).items():
                    self.assertIn(src, name_set, f"Dangling source {src} in {fname}")
                    for branch_list in channels.get("main") or []:
                        for edge in branch_list:
                            self.assertIn(edge["node"], name_set, f"Dangling target {edge['node']} in {fname}")

                self.assertEqual(wf.get("settings", {}).get("executionOrder"), "v1")
                self.assertFalse(wf.get("meta", {}).get("templateCredsSetupCompleted", True))

                sticky = [n for n in nodes if n["type"] == "n8n-nodes-base.stickyNote"]
                self.assertGreaterEqual(len(sticky), 4)
                yellow = [n for n in sticky if n["parameters"].get("color") == 3]
                self.assertEqual(len(yellow), 1)
                content = yellow[0]["parameters"]["content"]
                for heading in ("### How it works", "### Setup", "### Customization"):
                    self.assertIn(heading, content)
                wc = len(content.split())
                self.assertGreaterEqual(wc, 100, f"{fname} overview too short: {wc}")
                self.assertLessEqual(wc, 300, f"{fname} overview too long: {wc}")

                http_nodes = [n for n in nodes if n["name"] == http_name]
                self.assertEqual(len(http_nodes), 1)
                params = http_nodes[0]["parameters"]
                self.assertEqual(params["url"], expected_url)
                self.assertEqual(params["genericAuthType"], "httpHeaderAuth")
                self.assertEqual(params["authentication"], "genericCredentialType")

                lowered = raw_text.lower()
                for forbidden in ("apify_api_", "your_apify_token", "aminetchec", "tg53", "tcha abi"):
                    self.assertNotIn(forbidden, lowered, f"Forbidden string in {fname}: {forbidden}")


if __name__ == "__main__":
    unittest.main()
