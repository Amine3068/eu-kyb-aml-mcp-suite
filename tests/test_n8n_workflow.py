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
    def test_all_workflows_enterprise_grade(self) -> None:
        for fname, http_name, expected_url in WORKFLOWS:
            with self.subTest(workflow=fname):
                raw_text = (ROOT / "examples" / fname).read_text(encoding="utf-8")
                wf = json.loads(raw_text)

                nodes = wf.get("nodes") or []
                sticky = [n for n in nodes if n["type"] == "n8n-nodes-base.stickyNote"]
                functional = [n for n in nodes if n["type"] != "n8n-nodes-base.stickyNote"]

                self.assertGreaterEqual(len(functional), 16, f"{fname} needs >=16 functional nodes, got {len(functional)}")
                names = [n["name"] for n in nodes]
                self.assertEqual(len(names), len(set(names)), f"Duplicate node names in {fname}")
                name_set = set(names)

                connections = wf.get("connections") or {}
                for src, channels in connections.items():
                    self.assertIn(src, name_set, f"Dangling source {src} in {fname}")
                    for branch_list in channels.get("main") or []:
                        for edge in branch_list:
                            self.assertIn(edge["node"], name_set, f"Dangling target {edge['node']} in {fname}")

                self.assertEqual(wf.get("settings", {}).get("executionOrder"), "v1")
                self.assertFalse(wf.get("meta", {}).get("templateCredsSetupCompleted", True))

                # Sticky notes per official n8n guidelines:
                # 1 yellow overview (no color key, 100-300 words, 3 headings)
                # >=4 gray section notes (color 7, <50 words)
                # >=1 red warning note (color 3, <50 words)
                self.assertGreaterEqual(len(sticky), 6, f"{fname} needs >=6 sticky notes")
                yellow = [n for n in sticky if "color" not in n["parameters"]]
                gray = [n for n in sticky if n["parameters"].get("color") == 7]
                red = [n for n in sticky if n["parameters"].get("color") == 3]

                self.assertEqual(len(yellow), 1, f"{fname} needs exactly 1 default-yellow overview note")
                self.assertGreaterEqual(len(gray), 4, f"{fname} needs >=4 gray section notes")
                self.assertGreaterEqual(len(red), 1, f"{fname} needs >=1 red warning note")

                ov_content = yellow[0]["parameters"]["content"]
                for heading in ("### How it works", "### Setup", "### Customization"):
                    self.assertIn(heading, ov_content)
                ov_wc = len(ov_content.split())
                self.assertGreaterEqual(ov_wc, 100, f"{fname} overview too short: {ov_wc}")
                self.assertLessEqual(ov_wc, 300, f"{fname} overview too long: {ov_wc}")

                for sn in gray + red:
                    wc = len(sn["parameters"]["content"].split())
                    self.assertLess(wc, 50, f"{fname} note '{sn['name']}' too long: {wc} words")

                # Verify Apify HTTP Request node hardening + wired error output
                http_nodes = [n for n in nodes if n["name"] == http_name]
                self.assertEqual(len(http_nodes), 1)
                hn = http_nodes[0]
                params = hn["parameters"]
                self.assertEqual(params["url"], expected_url)
                self.assertEqual(params["genericAuthType"], "httpHeaderAuth")
                self.assertEqual(params["authentication"], "genericCredentialType")
                self.assertEqual(hn.get("onError"), "continueErrorOutput")
                self.assertTrue(hn.get("retryOnFail"))
                self.assertGreaterEqual(hn.get("maxTries", 0), 2)

                http_main = (connections.get(http_name) or {}).get("main") or []
                self.assertGreaterEqual(len(http_main), 2, f"{fname} missing error output branch on {http_name}")
                self.assertGreaterEqual(len(http_main[1]), 1, f"{fname} empty error output branch on {http_name}")

                # Zero secrets, PII, or scanner false-positive substrings
                import re
                lowered = raw_text.lower()
                for forbidden in (
                    "your_apify_token",
                    "yourcompany.com",
                    "gmail.com",
                    "sk-",
                ):
                    self.assertNotIn(forbidden, lowered, f"Forbidden string in {fname}: {forbidden}")
                self.assertIsNone(re.search(r"apify_api_[a-z0-9]{15,}", lowered), f"Real token in {fname}")
                self.assertIsNone(re.search(r"\btg\d{2}[a-z0-9]{10,}\b", lowered), f"IBAN-like string in {fname}")


if __name__ == "__main__":
    unittest.main()
