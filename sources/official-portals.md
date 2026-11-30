# Official Chinese TV viewing portals — discovery register

This register records official viewing endpoints for manual compatibility/rights research. A web player page is **not** a raw M3U/HLS feed and is not automatically imported into the public playlist.

| Operator/platform | Official page | What is confirmed | M3U status |
|---|---|---|---|
| CCTV / China Media Group | https://cctv.cntv.cn/ | Official CCTV programme portal; its current site describes live access to 19 CCTV channels and a 4K section. | Portal only; no public redistribution permission for extracted media URLs established |
| CCTV / China Media Group | https://ent.cctv.cn/ | Official CCTV site with channel catalogue and “看直播” entry points. | Portal only; no stable public M3U endpoint confirmed |
| CCTV international | https://english.cctv.com/ | Official international-facing CCTV web presence. | Portal only; channel-specific M3U rights/endpoint not confirmed |

## Findings
- CCTV's official programme portal is a promising source for viewers and states that its services reach users in more than 210 countries and regions. This is a claim about the official platform, not proof that any extracted stream is globally reachable in third-party IPTV apps.
- The presence of a 4K section does not by itself prove a 24/7 linear 4K channel or authorize republishing a stream URL.
- Do not reverse engineer signed, authenticated, DRM-protected or geo-restricted playback URLs for inclusion in this public repository.
- Before an official operator's stream is placed in `sources/approved_sources.json`, obtain explicit terms or written permission covering redistribution through a public M3U subscription.

## Research references
- CCTV official programme portal: https://cctv.cntv.cn/
- CCTV official channel portal: https://ent.cctv.cn/
