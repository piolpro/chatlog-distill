import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chatlog_distill.core import distill, extract_pairs, quality_issue

class DistillTests(unittest.TestCase):
    def messages(self):
        return [{"role":"user","content":"explain caching"},{"role":"assistant","content":"Caching stores results so repeated work is cheaper."}]

    def test_extract(self):
        pairs = extract_pairs(self.messages(), "x")
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]["source"], "x")

    def test_distill_filters_duplicates(self):
        result = distill({"a": self.messages(), "b": self.messages()})
        self.assertEqual(len(result["examples"]), 1)
        self.assertTrue(any(x["reason"] == "duplicate" for x in result["skipped"]))

    def test_secret_filter(self):
        example = {"instruction":"use this", "output":"sk-abcdefghijklmnopqrstuvwxyz"}
        self.assertEqual(quality_issue(example), "secret")

    def test_pem_header_at_start_of_line(self):
        for intro in ("", "Please inspect:\n"):
            example = {"instruction": intro + "-----BEGIN RSA PRIVATE KEY-----", "output": "Example reply with enough characters."}
            self.assertEqual(quality_issue(example), "secret")

if __name__ == "__main__":
    unittest.main()
