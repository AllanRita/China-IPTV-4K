import unittest
from scripts.build_subscription import safe_url, parse_m3u

class SafetyTests(unittest.TestCase):
    def test_https_public_host_is_accepted(self):
        self.assertEqual(safe_url("https://example.com/live.m3u8"), (True, "ok"))

    def test_plain_http_is_rejected_by_default(self):
        ok, reason = safe_url("http://example.com/live.m3u8")
        self.assertFalse(ok)
        self.assertEqual(reason, "scheme_not_allowed")

    def test_embedded_credentials_are_rejected(self):
        self.assertFalse(safe_url("https://user:pass@example.com/live.m3u8")[0])

    def test_signed_urls_are_rejected(self):
        self.assertEqual(safe_url("https://example.com/live.m3u8?token=abc")[1],
                         "credential_or_signed_url")

    def test_private_ip_is_rejected(self):
        self.assertEqual(safe_url("https://192.168.1.10/live.m3u8")[1],
                         "non_global_ip")

    def test_m3u_parser_pairs_extinf_and_url(self):
        data = "#EXTM3U\n#EXTINF:-1 group-title=\"CCTV\",CCTV-1\nhttps://example.com/cctv1.m3u8\n"
        rows = list(parse_m3u(data))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "CCTV-1")
        self.assertIn("group-title", rows[0][1])
        self.assertEqual(rows[0][2], "https://example.com/cctv1.m3u8")

if __name__ == "__main__":
    unittest.main()
