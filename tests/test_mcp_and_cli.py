import contextlib
import io
import json
import unittest

from backpr_open_data.cli import main
from backpr_open_data.mcp_server import TOOLS, handle, serve


def call(name, arguments=None):
    return handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": name, "arguments": arguments or {}}})["result"]


class Protocol(unittest.TestCase):
    def test_handshake_over_stdio(self):
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        ]
        out = io.StringIO()
        serve(io.StringIO("".join(json.dumps(m) + "\n" for m in messages) + "not json\n"), out)
        replies = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, None])
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual({t["name"] for t in replies[1]["result"]["tools"]}, set(TOOLS))
        self.assertEqual(replies[2]["error"]["code"], -32700)

    def test_unknown_version_tool_and_method(self):
        reply = handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999"}})
        self.assertEqual(reply["result"]["protocolVersion"], "2025-11-25")
        bad_tool = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "nope"}})
        self.assertEqual(bad_tool["error"]["code"], -32602)
        self.assertEqual(handle({"jsonrpc": "2.0", "id": 1, "method": "nope"})["error"]["code"], -32601)


class Tools(unittest.TestCase):
    EXAMPLES = {
        "get_state_rules": {"state": "TX", "topic": "camps"},
        "calculate_staff_needed": {"state": "TX", "age_group": "school_age", "children": 60},
        "compare_ratios": {"states": ["TX", "CA"]},
        "find_states": {"camp_license": "no"},
        "get_child_care_cost": {"state": "TX", "county": "Travis"},
        "get_child_care_capacity": {"state": "AK"},
        "count_youth_nonprofits": {"state": "AL"},
        "find_registration_software": {"category": "camps"},
        "list_datasets": {},
    }

    def test_every_tool_answers(self):
        self.assertEqual(set(self.EXAMPLES), set(TOOLS))
        for name, arguments in self.EXAMPLES.items():
            result = call(name, arguments)
            self.assertFalse(result["isError"], name)
            self.assertEqual(json.loads(result["content"][0]["text"]), result["structuredContent"])

    def test_bad_arguments_explain_themselves(self):
        for arguments, message in (
            ({"state": "TX"}, "Missing argument 'age_group'"),
            ({"state": "TX", "age_group": "school_age", "children": "60"}, "must be of type integer"),
            ({"state": "TX", "age_group": "school_age", "children": 60, "x": 1}, "Unknown argument 'x'"),
            ({"state": "TX", "age_group": "toddlers", "children": 60}, "Choose one of"),
        ):
            result = call("calculate_staff_needed", arguments)
            self.assertTrue(result["isError"])
            self.assertIn(message, result["content"][0]["text"])


class CommandLine(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_text_and_json(self):
        code, out, _ = self.run_cli("staff", "TX", "school_age", "60")
        self.assertEqual(code, 0)
        self.assertIn("not legal advice", out)
        self.assertEqual(json.loads(self.run_cli("--json", "staff", "TX", "school_age", "60")[1])["state_code"], "TX")

    def test_every_command_prints_text(self):
        for argv in (["rules", "TX", "ratios"], ["compare", "school_age"], ["compare", "school_age", "OH"],
                     ["cost", "TX"], ["cost", "TX", "Travis"], ["datasets"]):
            code, out, _ = self.run_cli(*argv)
            self.assertEqual((code, bool(out.strip())), (0, True), argv)

    def test_errors_go_to_stderr(self):
        code, out, err = self.run_cli("cost", "Narnia")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Unknown state", err)


if __name__ == "__main__":
    unittest.main()
