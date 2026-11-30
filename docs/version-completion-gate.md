# Version completion gate

## User requirements
- Apple TV IPTV app accepts a manually entered M3U URL.
- Viewer network may be anywhere in the world.
- Content scope is China: CCTV, satellite channels and local stations only.
- Native 4K is preferred/required for the 4K playlist; never upscale or relabel HD.
- One stable subscription URL hosted in this repository, updated automatically.

## Verified facts as of 2026-11-30
- Repository visibility is Public and default branch is main.
- Repository has separate M3U placeholders for CCTV, satellite, local and 4K.
- Candidate upstream projects have been identified, including a third-party playlist whose README describes ffprobe checks and a separate 4K list.
- Candidate repositories are not proof of channel-level retransmission permission. No third-party URLs are automatically copied into the user's public playlists.
- No channel in this repository has yet passed the combined rights, identity, live decode, native-resolution and multi-region gates. Therefore the project is not yet a usable subscription product.

## Release gates
1. Channel identity and China-region classification confirmed.
2. Documented official/public authorization basis reviewed for the specific stream.
3. URL has no embedded account credentials, cookies or expiring private token.
4. ffprobe reads a decodable video stream and records native dimensions.
5. 4K playlist entries must be >=3840x2160; HD entries must never be labelled 4K.
6. Continuous playback soak test and region-specific tests are completed.
7. Keep at least one independently sourced fallback where legitimately available.
8. Only after all gates pass should the stable raw GitHub playlist URL be advertised to the user.

## Important global limitation
A GitHub-hosted runner checks from one egress region only. Global availability requires separate test runners or user-side tests in North America, Europe, East Asia and Southeast Asia. Geographic restrictions imposed by broadcasters must be respected, not bypassed.

## Current outcome
Infrastructure and validation code are prepared. Channel population and global verification remain blocked on finding streams with a documented permission basis and actual test evidence. It would be misleading to mark this version complete or publish an empty/untested playlist.
