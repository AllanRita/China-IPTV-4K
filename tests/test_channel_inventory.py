import re
import unittest
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "config" / "channel_catalog.yaml"

class ChannelInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = CATALOG.read_text(encoding="utf-8")
        cls.channel_block = cls.text.split("channels:\n", 1)[1].split(
            "local_inventory:\n", 1
        )[0]
        cls.rows = re.findall(r"- \{([^}]+)\}", cls.channel_block)

    def test_inventory_has_unique_channel_ids(self):
        ids = re.findall(r"(?:^|, )id: ([a-z0-9_]+)", "\n".join(self.rows))
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)))

    def test_cctv_and_satellite_coverage_seeded(self):
        categories = [
            re.search(r"(?:^|, )category: ([a-z_]+)", row).group(1)
            for row in self.rows
        ]
        self.assertGreaterEqual(categories.count("cctv"), 16)
        self.assertGreaterEqual(categories.count("satellite"), 30)
        self.assertGreaterEqual(categories.count("satellite_uhd"), 9)
        self.assertGreaterEqual(categories.count("local"), 10)

    def test_inventory_entries_are_not_production_approvals(self):
        for row in self.rows:
            self.assertIn("source_status: inventory_only", row)
            self.assertNotIn("source_url:", row)
            self.assertNotIn("authorization: verified", row)

    def test_uhd_targets_are_not_claimed_as_probed_resolution(self):
        uhd_rows = [row for row in self.rows if "category: satellite_uhd" in row]
        self.assertEqual(len(uhd_rows), 9)
        for row in uhd_rows:
            self.assertIn('native_resolution_target: "3840x2160"', row)
            self.assertIn("source_status: inventory_only", row)

if __name__ == "__main__":
    unittest.main()
