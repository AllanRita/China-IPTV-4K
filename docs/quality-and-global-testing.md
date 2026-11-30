# Quality gates and global testing

## Resolution policy
Native 3840x2160 and above is preferred, followed by 2560x1440, 1920x1080, 1280x720, and 854x480. Native 854x480 is the minimum accepted resolution. Lower resolutions, missing video streams, and unknown dimensions are excluded. Every resolution must come from ffprobe on the actual media stream; labels and upscaling are not evidence. The playlist is sorted by measured pixel count within channel identity.

## 4K definition
A stream is labelled 4K only when ffprobe reads a video stream of at least 3840x2160. A channel name, logo, URL suffix, or upstream label is not evidence. Upscaling is not native 4K.

## Playback validation
- Syntax validation is not playback validation.
- HTTP 200 is not proof that media segments decode.
- ffprobe must identify a video stream and its dimensions.
- Long-play testing (at least 30 minutes) is a separate manual/automated soak test.
- A single GitHub-hosted runner only tests its own egress region.
- Post-build validation must run after the subscription build completes and check the latest committed main playlist, not the pre-build checkout.

## Global reachability
To make a global claim, run the same probes from independent, authorized runners in North America, Europe, East Asia, and Southeast Asia. Record timestamp, runner region, DNS/TLS result, first-packet time, probe result, and observed resolution. Do not mark a channel globally available when only one region passed.

## Rights and privacy
Only publish sources with a documented official/public authorization basis. Publicly accessible URLs and open-source playlist repositories do not themselves grant rights to retransmit the video. Never publish credentials, cookies, signed URLs, private playlists, or DRM-protected stream extraction.
