# Version completion gate

## User requirements
- Apple TV IPTV app accepts a manually entered M3U URL.
- Viewer network may be anywhere in the world.
- Content scope is China: CCTV, satellite channels and local stations only.
- Native 4K is preferred; otherwise retain native 1440p, 1080p, 720p or 480p. Minimum native resolution is 854x480; never upscale or relabel HD.
- One stable subscription URL hosted in this repository, updated automatically.

## Verified facts as of 2026-11-30
- Repository visibility is Public and default branch is main.
- Repository has separate M3U placeholders for CCTV, satellite, local and 4K.
- Candidate upstream projects have been identified, including a third-party playlist whose README describes ffprobe checks and a separate 4K list.
- Candidate repositories are not proof of channel-level retransmission permission. No third-party URLs are automatically copied into the user's public playlists.
- As of Run #31, four streams are active in the health report (two 1080p and two 720p); none is verified as 4K. The latest independent media-probe run preceded the build-generated commit, so the final four-entry playlist still needs a post-build probe. Multi-region and Apple TV long-play validation remain incomplete.

## Release gates
1. Channel identity and China-region classification confirmed.
2. Documented official/public authorization basis reviewed for the specific stream.
3. URL has no embedded account credentials, cookies or expiring private token.
4. ffprobe reads a decodable video stream and records native dimensions.
5. 4K labels require >=3840x2160; the unified playlist accepts native >=854x480.
6. Continuous playback soak test and region-specific tests are completed.
7. Keep at least one independently sourced fallback where legitimately available.
8. Only after all gates pass should the stable raw GitHub playlist URL be advertised to the user.

## Important global limitation
A GitHub-hosted runner checks from one egress region only. Global availability requires separate test runners or user-side tests in North America, Europe, East Asia and Southeast Asia. Geographic restrictions imposed by broadcasters must be respected, not bypassed.

## Current outcome
Infrastructure and validation code are prepared. Channel population and global verification remain blocked on finding streams with a documented permission basis and actual test evidence. It would be misleading to mark this version complete or publish an empty/untested playlist.
