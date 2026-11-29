#!/usr/bin/env python3
"""Syntax and credential-leak checks only; not a playback/rights/4K test."""
from pathlib import Path
from urllib.parse import urlparse
import re, sys
URL_RE = re.compile(r"^https?://", re.I)
SENSITIVE = re.compile(r"(token|auth|password|passwd|cookie|apikey|api_key|signature|sig)=", re.I)
def validate(path):
    errors=[]; lines=path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0].strip()!="#EXTM3U": return ["missing #EXTM3U header"]
    pending=False
    for n,raw in enumerate(lines[1:],2):
        line=raw.strip()
        if not line: continue
        if line.startswith("#EXTINF:"):
            if pending: errors.append(f"line {n}: previous EXTINF has no URL")
            pending=True
        elif line.startswith("#"): continue
        elif URL_RE.match(line):
            if not urlparse(line).netloc: errors.append(f"line {n}: invalid URL")
            if SENSITIVE.search(line): errors.append(f"line {n}: possible credential/signature in URL")
            if not pending: errors.append(f"line {n}: URL without preceding EXTINF")
            pending=False
        else: errors.append(f"line {n}: unsupported entry")
    if pending: errors.append("last EXTINF has no URL")
    return errors
def main():
    paths=[Path(x) for x in sys.argv[1:]] or list(Path("playlists").glob("*.m3u"))
    bad=False
    for p in paths:
        issues=validate(p)
        if issues:
            bad=True; print(f"FAIL {p}")
            for issue in issues: print(" -",issue)
        else: print(f"OK {p}")
    return 1 if bad else 0
if __name__=="__main__": raise SystemExit(main())
