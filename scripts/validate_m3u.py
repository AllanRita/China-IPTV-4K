#!/usr/bin/env python3
"""Validate M3U syntax and reject obvious credential-bearing URLs."""
from pathlib import Path
from urllib.parse import urlparse
import argparse, re, sys

URL_RE = re.compile(r"^https?://", re.I)
SENSITIVE = re.compile(r"(token|auth|password|passwd|cookie|apikey|api_key|signature|sig)=", re.I)

def validate(path):
    errors=[]; count=0
    lines=path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0].strip()!="#EXTM3U":
        return ["missing #EXTM3U header"], 0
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
            pending=False; count+=1
        else: errors.append(f"line {n}: unsupported entry")
    if pending: errors.append("last EXTINF has no URL")
    return errors, count

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--require-entry", action="store_true",
                    help="fail if a playlist contains only the M3U header")
    ap.add_argument("paths", nargs="*")
    args=ap.parse_args()
    paths=[Path(x) for x in args.paths] or sorted(Path("playlists").glob("*.m3u"))
    bad=False
    for p in paths:
        issues,count=validate(p)
        if args.require_entry and count==0: issues.append("playlist is empty; not ready for publication")
        if issues:
            bad=True; print(f"FAIL {p} ({count} entries)")
            for issue in issues: print(" -",issue)
        else: print(f"OK {p} ({count} entries)")
    return 1 if bad else 0
if __name__=="__main__": raise SystemExit(main())
