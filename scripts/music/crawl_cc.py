"""Crawl ccMixter CC0 ('cczero') uploads (license: CC0 public domain dedication, commercial use, no attribution) -> out/musiclib/index_cc.json (same format as the Mixkit index; ids 'cc<upload_id>').
Skips acapellas/spoken/samples-only and anything shorter than 40 s. Added 2026-12-05 (owner: expand every library)."""
import json,urllib.request,os,time,re,subprocess
H={"User-Agent":"Mozilla/5.0"}
def get(u):
    for t in range(4):
        try:
            r=subprocess.run(["curl","-s","-L","-m","90","-A","Mozilla/5.0",u],capture_output=True,timeout=120)    # urllib chokes on ccMixter's >64 KB header line
            if r.stdout: return r.stdout.decode("utf8","ignore")
            err=r.stderr
        except Exception as e: err=e
        time.sleep(3+3*t)
    print("FAIL",u,repr(err)[:100]); return None
out={}; off=0
while True:
    h=get(f"http://ccmixter.org/api/query?f=json&lic=zero&datasource=uploads&limit=100&offset={off}&sort=date&ord=desc")
    if not h: break
    try: rows=json.loads(h)
    except Exception: print("bad json",h[:200]); break
    if not rows: break
    for r in rows:
        tags=(r.get("upload_tags") or "").lower()
        if any(k in tags for k in ("acapella","a_cappella","spoken","speech","voice_only","sample_pack","spoken_word")): continue
        f=[x for x in r.get("files",[]) if (x.get("file_format_info",{}).get("default-ext")=="mp3" or str(x.get("download_url","")).lower().endswith(".mp3"))]
        if not f: continue
        f=f[0]; dur=f.get("file_format_info",{}).get("ps","")
        m=re.match(r"(\d+):(\d+)",str(dur)); secs=int(m.group(1))*60+int(m.group(2)) if m else 0
        if secs and secs<40: continue
        out["cc"+str(r["upload_id"])]={"id":"cc"+str(r["upload_id"]),"title":r.get("upload_name"),"artist":r.get("user_real_name") or r.get("user_name"),"genre":",".join(t for t in tags.strip(",").split(",") if t in("jazz","funky","hip_hop","electronic","ambient","rock","pop","classical","chill","dance","house","reggae","latin","blues","country","folk")),"dur":f"PT{secs//60}M{secs%60}S","url":f["download_url"],"tags":[t for t in tags.strip(",").split(",") if t][:12]}
    print(off,len(rows),len(out),flush=True); off+=100
    if len(rows)<100 or off>6000: break
os.makedirs("out/musiclib",exist_ok=True); L=sorted(out.values(),key=lambda x:int(x["id"][2:])); json.dump(L,open("out/musiclib/index_cc.json","w"),indent=0); print("TOTAL",len(L))
if L: print(json.dumps(L[0])[:400])
