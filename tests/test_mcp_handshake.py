"""Real stdio JSON-RPC MCP handshake, annotations & 100% schema coverage test."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

EXPECTED_TOOLS = {
    "audit_eu_supplier_360",
    "lookup_france_company_kyb",
    "verify_eu_vat_peppol_lei",
    "screen_aml_sanctions",
    "search_eu_public_tenders",
}


def send_msg(proc: subprocess.Popen[str], obj: dict) -> None:
    assert proc.stdin is not None
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def read_response(proc: subprocess.Popen[str], target_id: int) -> dict:
    assert proc.stdout is not None
    while True:
        line = proc.stdout.readline()
        if not line:
            stderr = proc.stderr.read() if proc.stderr else ""
            raise RuntimeError(f"MCP server exited before responding to id={target_id}. stderr={stderr}")
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        if msg.get("id") == target_id:
            return msg


def main() -> None:
    server_script = Path(__file__).resolve().parent.parent / "mcp_server.py"
    proc = subprocess.Popen(
        [sys.executable, str(server_script)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    try:
        send_msg(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "ci-handshake-test", "version": "1.0.0"},
                },
            },
        )
        init_resp = read_response(proc, 1)
        assert "result" in init_resp, f"Bad initialize response: {init_resp}"

        send_msg(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        send_msg(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tools_resp = read_response(proc, 2)
        tools = tools_resp.get("result", {}).get("tools", [])
        tool_names = {t.get("name") for t in tools}
        missing = EXPECTED_TOOLS - tool_names
        assert not missing, f"Missing expected MCP tools: {missing}; got {tool_names}"
        for t in tools:
            name = t.get("name")
            schema = t.get("inputSchema")
            assert isinstance(schema, dict), f"Tool {name} lacks inputSchema"
            props = schema.get("properties") or {}
            assert props, f"Tool {name} has empty properties"
            for pname, pmeta in props.items():
                desc = (pmeta or {}).get("description") or ""
                assert len(desc.strip()) >= 15, f"Tool {name}.{pname} missing description: {pmeta}"
                examples = (pmeta or {}).get("examples")
                assert isinstance(examples, list) and len(examples) >= 1, f"Tool {name}.{pname} missing examples: {pmeta}"
            ann = t.get("annotations") or {}
            assert ann.get("readOnlyHint") is True, f"Tool {name} missing readOnlyHint=True: {ann}"
            assert ann.get("destructiveHint") is False, f"Tool {name} missing destructiveHint=False: {ann}"
        print(f"MCP_HANDSHAKE_OK tools={sorted(tool_names)} param_docs=100% examples=100% annotations=OK")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    main()
