"""Unit tests for the Telemetry Standard v1 nightly rollup/archive job."""

import gzip
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "free-inference"


def load_rollup():
    spec = importlib.util.spec_from_file_location("telemetry_rollup", ROOT / "scripts" / "telemetry_rollup.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class RollupContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_rollup()

    def test_three_audience_derivation(self):
        d = self.mod.derive
        self.assertEqual(d("ChatGPT-User/1.0"), ("agent_for_human", "agent", "ChatGPT-User"))
        self.assertEqual(d("Claude-User (claude-code/2.1)"), ("agent_for_human", "agent", "Claude-User"))
        self.assertEqual(d("Mozilla/5.0 ExaSearchBot"), ("indexer_ai_rag", "bot", "ExaSearchBot"))
        self.assertEqual(d("Mozilla/5.0 GPTBot/1.4"), ("indexer_training", "bot", "Training"))
        self.assertEqual(d("Mozilla/5.0 (compatible; Googlebot/2.1)"), ("indexer_search", "bot", "Search"))
        self.assertEqual(d("Mozilla/5.0 (Macintosh) Chrome/131 Safari/537.36"), ("human", "browser", "Browser"))
        self.assertEqual(d("curl/8.7.1"), ("other_automation", "cli", "curl"))
        self.assertEqual(d("node-fetch/1.0", "my-mcp-client"), ("agent_for_human", "agent", "my-mcp-client"))

    def test_rollup_aggregates_by_audience_harness_path_format_country(self):
        rows = [
            {"timestamp": "2026-12-24 10:00:00", "blob2": "/", "blob6": "html", "blob12": "ChatGPT-User/1.0", "blob14": "US", "blob19": json.dumps({"site": SITE}), "_sample_interval": 3},
            {"timestamp": "2026-12-24 11:00:00", "blob2": "/", "blob6": "html", "blob12": "ChatGPT-User/1.0", "blob14": "US", "blob19": json.dumps({"site": SITE}), "_sample_interval": 2},
            {"timestamp": "2026-12-24 11:00:00", "blob2": "/providers/groq/", "blob6": "markdown", "blob12": "Mozilla/5.0 GPTBot/1.4", "blob14": "DE", "blob19": json.dumps({"site": SITE}), "_sample_interval": 1},
        ]
        out = self.mod.build_rollup(rows, SITE)
        by_key = {(r["audience"], r["harness"], r["path"], r["format"]): r for r in out}
        chat = by_key[("agent_for_human", "ChatGPT-User", "/", "html")]
        self.assertEqual(chat["hits"], 5)
        self.assertEqual(chat["site"], SITE)
        self.assertEqual(chat["country"], "US")
        self.assertEqual(chat["day"], "2026-12-24")
        gpt = by_key[("indexer_training", "Training", "/providers/groq/", "markdown")]
        self.assertEqual(gpt["hits"], 1)

    def test_archive_is_gzipped_jsonl_roundtrip(self):
        rows = [{"blob2": "/", "blob12": "ChatGPT-User/1.0"}, {"blob2": "/x", "blob12": "curl/8"}]
        body = self.mod.build_archive_jsonl_gz(rows)
        lines = gzip.decompress(body).decode("utf-8").strip().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])["blob2"], "/")

    def test_raw_sql_selects_all_20_blobs_and_8_doubles(self):
        sql = self.mod.raw_select_sql("example_events", "2026-12-24 00:00:00", "2026-12-25 00:00:00")
        for i in range(1, 21):
            self.assertIn(f"blob{i}", sql)
        for i in range(1, 9):
            self.assertIn(f"double{i}", sql)


if __name__ == "__main__":
    unittest.main()
