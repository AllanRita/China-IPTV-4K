#!/usr/bin/env python3
"""Build one safe, consolidated M3U from explicitly approved upstream playlists.

Only sources marked approved=true with a public rights_evidence URL are fetched.
Risky URLs are excluded immediately. Unavailable streams are removed from the
published playlist after N consecutive failed probes; history is retained in
reports/source-health.json. This is a conservative technical filter, not a
legal determination or a guarantee of worldwide playback.
"""
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlparse, parse_qsl
import ipaddress, json, re, shutil, socket, subprocess, sys, time, hashlib

ROOT=Path(".")
MANIFEST=ROOT/"sources/approved_sources.json"
CONFIG=ROOT/"config/maintenance.json"
OUTPUT=ROOT/"playlists/china.m3u"
STATE=ROOT/"reports/source-health.json"
RISK=re.compile(r"(token|auth|password|passwd|cookie|apikey|api_key|signature|sig|session)=",re.I)
CHINA=re.compile(r"(CCTV|央视|中央电视台|卫视|北京卫视|东方卫视|湖南卫视|浙江卫视|江苏卫视|广东卫视|地方台|[\u4e00-\u9fff]{2,}(?:新闻综合|公共|都市|经济|生活|影视|少儿|综合)频道)",re.I)
FOURK=re.compile(r"(4k|uhd|超高清)",re.I)

def safe_url(url, https=True):
    try:
        p=urlparse(url)
        if p.scheme not in (["https"] if https else ["http","https"]): return False,"scheme_not_allowed"
        if not p.hostname or p.username or p.password: return False,"invalid_host_or_userinfo"
        if RISK.search(url) or any(k.lower() in {"token","auth","password","passwd","cookie","apikey","api_key","signature","sig","session","_upt","expires","expiry","hdnts","hdnea","wssecret","txsecret","access_token","refresh_token"} for k,_ in parse_qsl(p.query,keep_blank_values=True)):
            return False,"credential_or_signed_url"
        if p.hostname.lower() in {"localhost"} or p.hostname.lower().endswith((".localhost",".local",".internal")):
            return False,"non_public_hostname"
        try:
            ip=ipaddress.ip_address(p.hostname)
            addresses=[ip]
        except ValueError:
            try:
                addresses=[ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(p.hostname,None)]
            except Exception:
                return False,"dns_resolution_failed"
        if not addresses or any(not addr.is_global for addr in addresses):
            return False,"non_global_or_mixed_dns"
        if p.port and p.port not in (80,443,8080,8443): return False,"unusual_port"
        return True,"ok"
    except Exception: return False,"malformed_url"

def parse_m3u(text):
    name=None; attrs=""
    for raw in text.lstrip("\ufeff").splitlines():
        line=raw.strip()
        if line.startswith("#EXTINF:"):
            attrs,name=line.split(",",1) if "," in line else (line,"Unknown")
        elif line and not line.startswith("#") and line.startswith(("http://","https://")):
            yield (name or "Unknown").strip(),attrs,line
            name=None; attrs=""

def canonical_channel_id(name,attrs):
    match=re.search(r'tvg-id="([^"]+)"',attrs,re.I)
    if match and match.group(1).strip():
        return match.group(1).strip().casefold()
    value=re.sub(r'[^0-9a-z\u4e00-\u9fff]+','',name.casefold())
    return value or hashlib.sha256(name.encode()).hexdigest()[:16]

def author_id(source):
    return source.get("author") or source.get("id","unknown")

def merge_extinf(attrs,channel_id,group):
    attrs=re.sub(r'\s+x-tier="[^"]*"','',attrs,flags=re.I)
    attrs=re.sub(r'\s+x-status="[^"]*"','',attrs,flags=re.I)
    attrs=re.sub(r'\s+x-quality="[^"]*"','',attrs,flags=re.I)
    attrs=re.sub(r'\s+tvg-id="[^"]*"','',attrs,flags=re.I)
    attrs=re.sub(r'\s+group-title="[^"]*"','',attrs,flags=re.I)
    attrs=attrs.replace("#EXTINF:-1",f'#EXTINF:-1 tvg-id="{channel_id}"',1)
    return attrs.rstrip()+f' group-title="{group}"'

class SafeRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        ok,reason=safe_url(newurl,https=True)
        if not ok: raise RuntimeError("unsafe_redirect_"+reason)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def fetch(url):
    req=Request(url,headers={"User-Agent":"China-IPTV-4K-maintenance/1.0","Accept":"application/vnd.apple.mpegurl,application/x-mpegURL,text/plain,*/*"})
    opener=build_opener(SafeRedirectHandler())
    with opener.open(req,timeout=25) as response:
        final_ok,reason=safe_url(response.geturl(),https=True)
        if not final_ok: raise RuntimeError("unsafe_final_url_"+reason)
        if response.status!=200: raise RuntimeError("upstream_http_"+str(response.status))
        data=response.read(8*1024*1024+1)
        if len(data)>8*1024*1024: raise RuntimeError("upstream_playlist_too_large")
        return data.decode("utf-8-sig","replace")

def resolution_qualifies(res,min_width=1920,min_height=1080):
    return bool(res and len(res)>=2 and int(res[0])>=min_width and int(res[1])>=min_height)

def probe(url,timeout,min_width=1920,min_height=1080):
    if not shutil.which("ffprobe"): return False,None
    try:
        p=subprocess.run(["ffprobe","-v","error","-rw_timeout",str(timeout*1000000),
          "-show_entries","stream=codec_type,width,height","-of","json",url],
          capture_output=True,text=True,timeout=timeout+5)
        if p.returncode: return False,None
        data=json.loads(p.stdout)
        v=next((s for s in data.get("streams",[]) if s.get("codec_type")=="video"),None)
        if not v: return False,None
        width=int(v.get("width") or 0); height=int(v.get("height") or 0)
        # Publish native 1920x1080 and above; missing/zero dimensions fail.
        # No upscaling or upstream labels are used as resolution evidence.
        if width < min_width or height < min_height: return False,None
        return True,(width,height)
    except Exception: return False,None

def main():
    cfg=json.loads(CONFIG.read_text())
    manifest=json.loads(MANIFEST.read_text())
    state=json.loads(STATE.read_text()) if STATE.exists() else {"streams":{},"updated_at":None}
    old=state.get("streams",{}); current={}; entries={}; channel_urls={}; channel_meta={}
    min_fail=cfg.get("dead_failures_before_removal",3)
    timeout=cfg.get("probe_timeout_seconds",20)
    for source in manifest.get("sources",[]):
        if source.get("approved") is not True: continue
        evidence=source.get("rights_evidence","")
        ok,_=safe_url(evidence,https=True)
        if not ok: print("SKIP source without safe rights evidence:",source.get("id")); continue
        feed=source.get("playlist_url","")
        ok,reason=safe_url(feed,https=True)
        if not ok: print("REJECT upstream",source.get("id"),reason); continue
        try: text=fetch(feed)
        except Exception as e:
            print("UPSTREAM ERROR",source.get("id"),str(e)[:160])
            # An unavailable upstream is not proof that every stream is dead.
            # Retain its previously known entries for up to the same failure grace period.
            for key,prev in old.items():
                if prev.get("source") != source.get("id"): continue
                failures=int(prev.get("upstream_failures",0))+1
                item=dict(prev)
                item["upstream_failures"]=failures
                item["last_checked"]=int(time.time())
                item["status"]="upstream_grace" if failures<min_fail else "upstream_quarantined"
                current[key]=item
                if (failures<min_fail and prev.get("url") and prev.get("extinf")
                    and resolution_qualifies(prev.get("last_resolution"),
                                             cfg.get("minimum_video_width",1920),
                                             cfg.get("minimum_video_height",1080))):
                    entries[key]=(prev.get("name","Unknown"),prev["extinf"],prev["url"],bool(prev.get("is4k")))
            continue
        for name,attrs,url in parse_m3u(text):
            # This upstream is already a China-country catalogue. Keep only its
            # broadcaster-domain curated tier; exclude community/restream entries.
            if source.get("exclude_community_tier") and re.search(r'x-tier="community"',attrs,re.I):
                continue
            if source.get("country_scope") == "CN":
                if not re.search(r'(CCTV|央视|中央电视台|CGTN|中国|China|TV|电视|频道|新闻|综合|卫视)',name+" "+attrs,re.I):
                    continue
            elif not CHINA.search(name+" "+attrs):
                continue
            ok,reason=safe_url(url,https=cfg.get("require_https",True))
            if not ok:
                print("RISK REMOVED",name,reason); continue
            channel_id=canonical_channel_id(name,attrs)
            key=hashlib.sha256((channel_id+"|"+url).encode()).hexdigest()
            prev=old.get(key,{})
            source_author=author_id(source)
            channel_meta.setdefault(channel_id,{"name":name,"authors":set(),"urls":set()})
            channel_meta[channel_id]["authors"].add(source_author)
            channel_meta[channel_id]["urls"].add(url)
            healthy,res=probe(url,timeout,cfg.get("minimum_video_width",1920),cfg.get("minimum_video_height",1080))
            failures=0 if healthy else int(prev.get("consecutive_failures",0))+1
            current[key]={"name":name,"url":url,"source":source.get("id"),"consecutive_failures":failures,
                          "last_checked":int(time.time()),"last_resolution":list(res) if res else None,
                          "upstream_failures":0,
                          "status":"active" if healthy else ("quarantined" if failures>=min_fail else "suspect")}
            if healthy:
                is4k=bool(res and res[0]>=cfg["four_k_min_width"] and res[1]>=cfg["four_k_min_height"])
                group=("CCTV" if re.search(r"(CCTV|央视|中央电视台|CGTN)",name,re.I) else
                       "Satellite" if re.search(r"(卫视|Satellite)",name,re.I) else
                       "Local" if source.get("country_scope") == "CN" else
                       ("4K" if is4k else "China TV"))
                attrs=merge_extinf(attrs,channel_id,group)
                entries[key]=(name,attrs,url,is4k)
                channel_urls.setdefault(channel_id,[]).append((key,url,source_author))
            elif (failures<min_fail and prev.get("extinf") and prev.get("status")!="quarantined"
                  and resolution_qualifies(prev.get("last_resolution"),
                                           cfg.get("minimum_video_width",1920),
                                           cfg.get("minimum_video_height",1080))):
                # Grace retention never overrides the published minimum-quality policy.
                current[key]["status"]="grace"
                entries[key]=(prev.get("name",name),prev.get("extinf",attrs),url,bool(prev.get("is4k")))
                channel_urls.setdefault(channel_id,[]).append((key,url,source_author))
            elif not healthy and prev.get("last_resolution"):
                current[key]["status"]="below_minimum_or_unverified"
                print("NOT PUBLISHED: previous resolution below minimum or unknown",name)
            else: print("DEAD SOURCE QUARANTINED",name,"failures",failures)
            current[key]["extinf"]=entries[key][1] if key in entries else attrs
            current[key]["is4k"]=entries[key][3] if key in entries else bool(res and res[0]>=cfg["four_k_min_width"] and res[1]>=cfg["four_k_min_height"])
    # Merge channels across authors: one canonical tvg-id, unique URLs retained as
    # backup entries. Exact duplicate URLs are emitted once even if many authors list them.
    seen=set(); lines=["#EXTM3U"]
    for key,(name,attrs,url,is4k) in sorted(entries.items(),key=lambda x:(
        -(int((current.get(x[0],{}).get("last_resolution") or [0,0])[0]) *
          int((current.get(x[0],{}).get("last_resolution") or [0,0])[1])),
        canonical_channel_id(x[1][0],x[1][1]),x[1][0].casefold())):
        if url in seen: continue
        seen.add(url); lines.extend([attrs or f"#EXTINF:-1,{name}",url])
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    OUTPUT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    # Add cross-author and backup-line telemetry to the health report.
    channel_report={}
    for channel_id,meta in channel_meta.items():
        channel_report[channel_id]={"name":meta["name"],"authors":sorted(meta["authors"]),
                                    "candidate_unique_urls":len(meta["urls"])}
    STATE.parent.mkdir(parents=True,exist_ok=True)
    STATE.write_text(json.dumps({"updated_at":int(time.time()),"streams":current,
                                 "channels":channel_report},ensure_ascii=False,indent=2)+"\n")
    print("Published",len(seen),"streams to",OUTPUT)
    if not seen: print("No approved, currently playable streams. Playlist remains empty; no unreviewed sources were imported.")
if __name__=="__main__": main()
