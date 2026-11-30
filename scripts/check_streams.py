#!/usr/bin/env python3
"""Probe curated M3U entries with ffprobe; one runner is one network region."""
from pathlib import Path
import argparse, json, re, shutil, subprocess, sys

SENSITIVE = re.compile(r"(token|auth|password|passwd|cookie|apikey|api_key|signature|sig)=", re.I)
def entries(path):
    current=None
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line=raw.strip()
        if line.startswith("#EXTINF:"): current=line.split(",",1)[-1].strip()
        elif line and not line.startswith("#") and line.startswith(("http://","https://")):
            yield current or "unnamed",line
            current=None

def probe(name,url):
    if SENSITIVE.search(url): return {"channel":name,"status":"rejected_sensitive_url"}
    try:
        p=subprocess.run(["ffprobe","-v","error","-rw_timeout","10000000","-show_entries",
          "stream=codec_type,width,height,codec_name","-of","json",url],
          capture_output=True,text=True,timeout=30)
        if p.returncode: return {"channel":name,"status":"unavailable","detail":p.stderr[-250:]}
        data=json.loads(p.stdout)
        video=next((s for s in data.get("streams",[]) if s.get("codec_type")=="video"),None)
        if not video: return {"channel":name,"status":"no_video_stream"}
        w,h=video.get("width",0),video.get("height",0)
        return {"channel":name,"status":"playable_probe","width":w,"height":h,
                "is_true_4k":w>=3840 and h>=2160,"codec":video.get("codec_name")}
    except subprocess.TimeoutExpired: return {"channel":name,"status":"timeout"}
    except Exception as e: return {"channel":name,"status":"error","detail":str(e)[:200]}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("paths",nargs="*",default=None)
    ap.add_argument("--require-entry",action="store_true")
    args=ap.parse_args()
    if not shutil.which("ffprobe"): print("ffprobe is required",file=sys.stderr); return 2
    paths=[Path(x) for x in args.paths] if args.paths else sorted(Path("playlists").glob("*.m3u"))
    results=[]
    for path in paths:
        items=list(entries(path))
        if args.require_entry and not items:
            results.append({"playlist":str(path),"status":"empty_playlist"})
        for name,url in items: results.append({"playlist":str(path),**probe(name,url)})
    print(json.dumps({"probe_region":"GitHub Actions runner only; not global",
      "results":results},ensure_ascii=False,indent=2))
    return 1 if any(x.get("status") not in ("playable_probe",) for x in results) else 0
if __name__=="__main__": raise SystemExit(main())
