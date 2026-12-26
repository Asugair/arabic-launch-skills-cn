"""Tests for mcp/server.py, the free Arabic Launch MCP server.

Run from the repository root with no external libraries:

    python3 -m unittest discover -s tests -v
"""

import json
import os
import subprocess
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(REPO_ROOT, "mcp", "server.py")
sys.path.insert(0, os.path.join(REPO_ROOT, "mcp"))
import server  # noqa: E402


def sample_input():
    path = os.path.join(
        REPO_ROOT, "skills", "arabic-listing-checker",
        "examples", "sample-input.json",
    )
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


class McpToolTests(unittest.TestCase):
    def test_list_criteria_returns_17(self):
        output = server.call_tool("list_criteria", {})
        self.assertEqual(len(output["criteria"]), 17)

    def test_example_input_is_valid(self):
        output = server.call_tool("get_example_input", {})
        self.assertEqual(output["market"], "SA")

    def test_free_check_on_sample(self):
        output = server.call_tool("check_arabic_listing", sample_input())
        self.assertEqual(output["readiness_score"], 37.0)
        self.assertEqual(output["classification"], "not_ready")
        self.assertLessEqual(len(output["first_gaps_to_fix"]), 3)
        self.assertTrue(output["blockers"])

    def test_unknown_tool_rejected(self):
        with self.assertRaises(ValueError):
            server.call_tool("nope", {})


class McpProtocolTests(unittest.TestCase):
    def run_server(self, messages):
        payload = "\n".join(json.dumps(item) for item in messages) + "\n"
        completed = subprocess.run(
            [sys.executable, SERVER],
            input=payload, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        return [json.loads(line) for line in completed.stdout.splitlines()]

    def test_initialize_list_and_call(self):
        responses = self.run_server([
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {
                "jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {
                    "name": "check_arabic_listing",
                    "arguments": sample_input(),
                },
            },
        ])
        self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "arabic-launch")
        names = [tool["name"] for tool in responses[1]["result"]["tools"]]
        self.assertIn("check_arabic_listing", names)
        call = responses[2]["result"]
        self.assertFalse(call["isError"])
        output = json.loads(call["content"][0]["text"])
        self.assertEqual(output["classification"], "not_ready")


if __name__ == "__main__":
    unittest.main()
