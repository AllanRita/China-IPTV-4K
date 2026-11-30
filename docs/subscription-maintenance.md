# Unified subscription maintenance

## One URL
Once approved streams are populated, the Apple TV app uses this single URL:
`https://raw.githubusercontent.com/AllanRita/China-IPTV-4K/main/playlists/china.m3u`

## Source admission
Only entries in `sources/approved_sources.json` with `approved: true`, a valid HTTPS playlist URL and a public rights-evidence URL are eligible. Public GitHub visibility alone is not evidence of permission to republish a broadcast stream. Unreviewed candidate feeds are never automatically copied.

## Automatic safety removal
Entries with non-HTTPS URLs (when required), embedded userinfo, credential/signature/session parameters, non-global IPs, DNS names resolving to private/mixed addresses, unsafe redirects or unusual ports are immediately excluded from the public playlist. Redirect targets are revalidated. This is heuristic risk screening, not a malware scanner or legal determination.

## Resolution admission and ordering
The minimum native resolution is 854x480. Native 4K (3840x2160+) is preferred, followed by 1440p, 1080p, 720p and 480p. ffprobe must report the real video dimensions; no label or upscaling is accepted. Entries are ordered by measured pixel count within the same channel. Unknown or below-480p streams are excluded.

## Dead-stream removal
Each stream is probed using ffprobe. One failed probe marks it suspect; after three consecutive failed checks it is removed from the published playlist and marked quarantined in `reports/source-health.json`. A recovered stream resets its failure count. State history is retained for audit.

## Schedule
GitHub Actions runs every six hours and on approved-source/config/script changes. This updates one stable raw GitHub URL; the URL itself does not change.

## Important limits
- A successful ffprobe test does not prove the stream will play in every IPTV app or in every country.
- A single GitHub-hosted runner checks only its own network region.
- Region restrictions, DRM and paywalls must not be bypassed.
- Empty output means no approved stream passed checks; do not import it as a working channel list.
- 4K classification requires actual 3840x2160 stream dimensions; this pipeline does not upscale video. The publication minimum is native 854x480.


## Multi-author aggregation
- Each production source is separately identified by its upstream author/project and must be explicitly approved.
- Candidate repositories are discovery-only until redistribution/provenance terms are reviewed; adding an author does not automatically authorize their stream URLs.
- Channels are merged using `tvg-id` where available; otherwise a normalized channel-name fallback is used.
- Identical stream URLs are emitted once. Distinct healthy URLs for the same canonical channel are retained as backup entries with the same `tvg-id`.
- The health report records the source author/project and per-channel unique candidate URL counts.
- Do not count the same underlying host/URL republished by multiple authors as independent redundancy.
