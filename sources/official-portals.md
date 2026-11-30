# Official China TV viewing sources — research register

This file records official, user-facing viewing portals found during source research. A portal/player page is not itself a stable public M3U/HLS endpoint and must not be scraped for signed, authenticated, DRM-protected or geo-restricted playback URLs.

## CCTV / China Media Group

| Official portal | Verified public description | IPTV/M3U assessment |
|---|---|---|
| https://cctv.cntv.cn/ | CCTV programme portal. Its page describes live access to 19 CCTV channels, on-demand programmes and a 4K section; it states users in 210+ countries/regions. | Official browser portal; no public M3U redistribution permission or stable raw playlist endpoint established. |
| https://www.cctv.cn/ | CCTV main site with channel pages and live entry points. | Official portal; no public M3U redistribution permission or stable raw playlist endpoint established. |
| https://www.yangshipin.cn/tv/home | Yangshipin / 央视频 live-TV portal referenced for CCTV channel viewing. | Official viewer destination; no public raw M3U endpoint or third-party redistribution permission established. |
| https://english.cctv.com/ | CCTV international-facing site. | Official portal; no channel-specific public M3U endpoint confirmed. |
| https://www.youtube.com/@CCTV | Verified CCTV YouTube channel, with official 4K programme collections. | Platform-native viewing only; not a generic M3U live-TV endpoint. |

## Research findings
- CCTV's official portal currently describes 19 CCTV live channels and a 4K section, and states that users are in more than 210 countries and regions. This is evidence of official web viewing availability, not proof that every stream works globally in third-party IPTV players.
- The existence of a 4K section or 4K programme collection does not establish a continuous 24/7 linear 4K channel.
- Official YouTube content and official web-player pages should be watched in their own apps/sites unless the operator publishes a supported M3U feed or explicitly grants redistribution rights.
- Do not extract expiring signed URLs, reverse engineer private APIs, bypass DRM, login or regional restrictions.

## Admission requirements for the unified public M3U
A source may be added to `sources/approved_sources.json` only after:
1. The operator publishes a stable M3U/HLS endpoint intended for third-party playback, or grants written permission for redistribution.
2. The permission covers publishing the stream URL in a public GitHub repository and distributing it globally.
3. The exact channel identity and China-region classification are verified.
4. The stream passes ffprobe decode and native-resolution checks.
5. Global playback claims are supported by independent regional tests.

## References
- CCTV programme portal: https://cctv.cntv.cn/
- CCTV main site: https://www.cctv.cn/
- Yangshipin live portal: https://www.yangshipin.cn/tv/home
- CCTV verified YouTube channel: https://www.youtube.com/@CCTV
