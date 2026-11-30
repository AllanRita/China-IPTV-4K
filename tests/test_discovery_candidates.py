import json
import unittest
from pathlib import Path

CANDIDATES = Path(__file__).resolve().parents[1] / "sources" / "discovery-candidates.json"

class DiscoveryCandidatePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(CANDIDATES.read_text(encoding="utf-8"))

    def test_candidate_ids_are_unique(self):
        ids = [item["id"] for item in self.data["candidates"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_discovery_candidates_never_auto_approved(self):
        for item in self.data["candidates"]:
            self.assertNotEqual(item.get("ingestion_status"), "approved")
            self.assertNotEqual(item.get("rights_status"), "verified_for_redistribution")

    def test_new_directory_references_remain_discovery_only(self):
        expected = {
            "m3uplayerpro-china-directory",
            "broadcastatlas-china-directory",
            "c77tv-china-directory",
            "worldradiotv-china-directory",
            "iptv-cn-personal-collection",
        }
        found = {item["id"]: item for item in self.data["candidates"]}
        self.assertTrue(expected.issubset(found))
        for item_id in expected:
            self.assertIn(found[item_id]["ingestion_status"], {"discovery_only", "not_approved"})

    def test_directory_counts_are_not_stream_approvals(self):
        found = {item["id"]: item for item in self.data["candidates"]}
        self.assertEqual(found["c77tv-china-directory"]["observed_count"], 164)
        self.assertEqual(found["worldradiotv-china-directory"]["observed_count"], 747)
        self.assertEqual(found["m3uplayerpro-china-directory"]["observed_count"], 12)
        self.assertEqual(found["broadcastatlas-china-directory"]["observed_count"], 10)

if __name__ == "__main__":
    unittest.main()
