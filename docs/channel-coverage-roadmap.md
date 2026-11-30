# China TV channel coverage roadmap

Updated: 2026-11-30

## Objective

Maximize reliable coverage of Chinese free-to-air television channels in one Apple TV-compatible M3U subscription, while keeping every published entry lawful, attributable, decodable and independently tested. Coverage is measured by verified channel identity and playback evidence, not by the number of URLs collected.

"All Chinese IPTV channels" is not a finite, globally accessible public catalogue. China's broadcast ecosystem includes national, provincial, municipal and county-level services, and operator IPTV lineups vary by province, ISP, subscription package and authorization. A public internet M3U cannot legitimately promise every operator's private IPTV lineup.

## Coverage tiers

1. **National / CCTV** — CCTV linear channels, including general, news, finance, sports, documentary, education, culture, children, agriculture and international services. Keep distinct channel identities; do not count programme pages or VOD as linear channels.
2. **Satellite / provincial-level** — provincial satellite TV services, one record per verified channel.
3. **Provincial and municipal local TV** — provincial public channels and city-level general/news channels.
4. **County and specialist local TV** — include only where an official stable stream and public redistribution permission can be established.

For each tier, maintain a channel inventory even when no eligible stream is currently known. An unserved channel remains visible as a coverage gap; it must not be represented by a fabricated or dead URL.

## Admission and publishing rules

- A candidate is not a production source. Keep unverified sources in discovery records.
- Publish only when the broadcaster/operator provides a stable endpoint intended for third-party playback, or written permission explicitly covers public redistribution of the URL.
- Do not scrape signed/private URLs, use account credentials or cookies, bypass DRM, paywalls or regional restrictions, or republish operator-only IPTV multicast/unicast feeds.
- Confirm the channel identity, geographic scope and linear-live status.
- Require successful ffprobe decode and record native resolution. Prefer native 3840x2160; if unavailable, retain native 1920x1080. Never upscale or infer resolution from a label.
- Test the exact endpoint from independent North America, Europe, East Asia and Southeast Asia runners before marking it globally reachable. A GitHub-hosted runner alone is not a global test.
- Maintain independent backups where each backup separately passes the same rights and technical checks.
- Quarantine repeated failures and preserve a recovery window; do not delete on one transient failure.

## Coverage metrics

Report these separately:
- Known target channels by tier.
- Channels with an identified official viewing portal.
- Channels with a documented third-party redistribution permission basis.
- Channels passing live decode and native-resolution checks.
- Channels passing each regional playback test.
- Production channels and independent eligible backup count.
- Coverage gaps and reasons (no public endpoint, rights unclear, geo-restricted, stream unavailable, below 1080p, or technical failure).

Never describe the channel universe as "fully covered" unless the denominator is a defined, maintained inventory and every counted channel passes the required publication and playback gates.

## Research baseline

- CCTV's official programme portal describes live viewing for 19 CCTV channels. This is a discovery baseline, not proof that all 19 have reusable M3U endpoints or global third-party playback rights.
- A 2026 industry bulletin described 1,850 local television channels participating in a national broadcast event. This illustrates the scale of local-channel coverage, but it is not a verified inventory of public, continuously available IPTV streams and must not be used as a production denominator.
- Official web portals and platform-native streams may be offered as viewing alternatives, but are not automatically valid M3U sources.

## Next execution order

1. Build a channel inventory by tier and province/region, separating known channels from stream candidates.
2. Reconcile the existing upstream candidate repositories against the inventory without copying unlicensed URLs.
3. Research broadcaster-owned public live portals and documented redistribution terms.
4. Validate candidate streams technically and regionally.
5. Publish only passed streams to the single stable M3U URL; keep coverage gaps in reports.
