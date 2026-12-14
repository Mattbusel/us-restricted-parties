import json
import os
import unittest
from pathlib import Path

from us_restricted_parties import mcp

FIX = Path(__file__).parent / "fixtures" / "feed_excerpt.jsonl"


class McpTest(unittest.TestCase):
    def setUp(self):
        os.environ["URP_FEED"] = str(FIX)
        mcp.FEED.__init__()

    def tearDown(self):
        os.environ.pop("URP_FEED", None)

    def test_initialize_and_list(self):
        r = mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
        self.assertEqual(r["result"]["protocolVersion"], "2025-06-18")
        tools = mcp.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, {"screen_names", "list_status", "get_record"})
        self.assertIsNone(mcp.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_screen_hits_and_misses(self):
        rec = json.loads(FIX.read_text(encoding="utf-8").splitlines()[0])
        name = rec["NAME_ORG"]
        out = mcp.call("screen_names", {"names": [name.upper() + " ", "Zzqx Nonexistent Widgets LLC"]})
        self.assertTrue(out["results"][0]["hit"])
        self.assertEqual(out["results"][0]["matches"][0]["match"], "exact")
        self.assertFalse(out["results"][1]["hit"])
        self.assertEqual(mcp.call("get_record", {"record_id": out["results"][0]["matches"][0]["record_id"]})["NAME_ORG"],
                         out["results"][0]["matches"][0]["name"])

    def test_bad_input_is_tool_error(self):
        r = mcp.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "screen_names", "arguments": {"names": []}}})
        self.assertTrue(r["result"]["isError"])

    def test_normalize(self):
        self.assertEqual(mcp.normalize("Huawei Technologies Co., Ltd."), ("huawei", "technologies"))
        self.assertEqual(mcp.normalize("Société Générale S.A."), ("societe", "generale"))


if __name__ == "__main__":
    unittest.main()
