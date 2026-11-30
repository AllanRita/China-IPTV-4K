import unittest
from unittest.mock import patch
from scripts.build_subscription import safe_url, parse_m3u, canonical_channel_id, merge_extinf, probe, resolution_qualifies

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

    def test_expiring_signed_stream_query_is_rejected(self):
        self.assertEqual(safe_url("https://stream.example/live.m3u8?_upt=123456")[1],
                         "credential_or_signed_url")

    def test_private_ip_is_rejected(self):
        self.assertEqual(safe_url("https://192.168.1.10/live.m3u8")[1],
                         "non_global_or_mixed_dns")

    @patch("scripts.build_subscription.socket.getaddrinfo")
    def test_private_dns_resolution_is_rejected(self, resolver):
        resolver.return_value = [(None,None,None,None,("10.0.0.8",0))]
        self.assertEqual(safe_url("https://internal.example/live.m3u8")[1],
                         "non_global_or_mixed_dns")

    @patch("scripts.build_subscription.socket.getaddrinfo")
    def test_mixed_public_and_private_dns_is_rejected(self, resolver):
        resolver.return_value = [
            (None,None,None,None,("8.8.8.8",0)),
            (None,None,None,None,("192.168.1.5",0)),
        ]
        self.assertFalse(safe_url("https://mixed.example/live.m3u8")[0])

    def test_same_tvg_id_merges_across_authors(self):
        a = '#EXTINF:-1 tvg-id="CCTV1.cn@SD",CCTV-1'
        b = '#EXTINF:-1 tvg-id="CCTV1.cn@SD" x-tier="community",CCTV-1'
        self.assertEqual(canonical_channel_id("CCTV-1", a),
                         canonical_channel_id("CCTV-1", b))

    def test_fallback_channel_identity_ignores_punctuation(self):
        self.assertEqual(canonical_channel_id("CCTV-1", ""),
                         canonical_channel_id("CCTV 1", ""))

    def test_resolution_qualification_requires_native_1080p_or_better(self):
        self.assertTrue(resolution_qualifies([3840,2160]))
        self.assertTrue(resolution_qualifies([2560,1440]))
        self.assertTrue(resolution_qualifies([1920,1080]))
        self.assertFalse(resolution_qualifies([1280,720]))
        self.assertFalse(resolution_qualifies([854,480]))
        self.assertFalse(resolution_qualifies([640,360]))
        self.assertFalse(resolution_qualifies(None))

    @patch("scripts.build_subscription.shutil.which", return_value="/usr/bin/ffprobe")
    @patch("scripts.build_subscription.subprocess.run")
    def test_probe_rejects_zero_dimension_video(self, run, which):
        run.return_value.returncode = 0
        run.return_value.stdout = '{"streams":[{"codec_type":"video","width":0,"height":0}]}'
        self.assertEqual(probe("https://example.com/live.m3u8", 5), (False, None))

    @patch("scripts.build_subscription.shutil.which", return_value="/usr/bin/ffprobe")
    @patch("scripts.build_subscription.subprocess.run")
    def test_probe_accepts_real_video_dimensions(self, run, which):
        run.return_value.returncode = 0
        run.return_value.stdout = '{"streams":[{"codec_type":"video","width":1920,"height":1080}]}'
        self.assertEqual(probe("https://example.com/live.m3u8", 5), (True, (1920,1080)))

    def test_output_extinf_removes_untrusted_tier_metadata(self):
        line = merge_extinf('#EXTINF:-1 x-tier="community" x-status="verified",CCTV-1',
                            "cctv1.cn", "CCTV")
        self.assertNotIn('x-tier=', line)
        self.assertIn('tvg-id="cctv1.cn"', line)
        self.assertEqual(line.count("tvg-id="), 1)
        self.assertIn('group-title="CCTV"', line)

    def test_m3u_parser_pairs_extinf_and_url(self):
        data = "#EXTM3U\n#EXTINF:-1 group-title=\"CCTV\",CCTV-1\nhttps://example.com/cctv1.m3u8\n"
        rows = list(parse_m3u(data))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "CCTV-1")
        self.assertIn("group-title", rows[0][1])
        self.assertEqual(rows[0][2], "https://example.com/cctv1.m3u8")


    def test_config_minimum_resolution_matches_user_policy(self):
        from pathlib import Path
        import json
        config = json.loads((Path(__file__).resolve().parents[1] / "config" / "maintenance.json").read_text())
        self.assertEqual(config["minimum_video_width"], 854)
        self.assertEqual(config["minimum_video_height"], 480)
        self.assertEqual(config["minimum_resolution_label"], "480p")
\nif __name__ == "__main__":
    unittest.main()
