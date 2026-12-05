#!/usr/bin/env python3
"""Enforced music picker over the 1,000+ track library (docs/music_catalog.json; clips in release assets musiclib_s0..s7).
  pick_music.py restore                                  -> download+unzip all clips to out/musiclib/clips (needs gh auth; run first in a fresh workspace/task)
  pick_music.py pick STYLE [--prev-theme T] [--sibling-theme T] [--n 3]   -> best never-used candidates for the style (theme+bpm), best energy first, spread over themes
  pick_music.py commit STYLE FILE YYYY-MM-DD USE         -> registers use (docs/music_used.json + docs/music_log.md); FILE like mx738.mp3 or legacy m25.mp3
  pick_music.py recycle STYLE [--prev-theme T] [--sibling-theme T] [--days 21] [--n 3]  -> OLDEST already-used tracks (last use >= --days ago) that still fit the style, each with a NEW segment of its 45 s clip and a tempo change, written as a derived clip (never the exact earlier audio). Owner 2026-12-05: oldest material may be reused mixed/changed, not exactly as it was.
  pick_music.py commit_recycle STYLE DERIVED_FILE YYYY-MM-DD USE   -> registers the recycled variant (docs/music_used.json key '<file>#sNN'; docs/music_log.md line marked RECYCLED)
  pick_music.py check
Rules: track never reused (legacy m## and mx### are the same track via url); theme allowed for style; bpm in range; theme != previous day / sibling."""
import json,sys,re,os,datetime,subprocess,glob
R=os.path.dirname(os.path.abspath(__file__))+"/../../"
CAT=R+"docs/music_catalog.json";MAP=R+"docs/music_style_map.json";USED=R+"docs/music_used.json";LOG=R+"docs/music_log.md";CLIPS=R+"out/musiclib/clips/"
def load_used(): return json.load(open(USED)) if os.path.exists(USED) else {}
def canon(lst):
    m={}
    for t in lst:
        m[t["file"]]=t["id"]
        if t.get("legacy"): m[t["legacy"]]=t["id"]
    return m
def clip_path(t):
    for p in (CLIPS+t["file"],R+"out/music2/"+(t.get("legacy") or "x")):
        if os.path.exists(p): return p
SEGS=(0,15,30)          # a reel is 8-14 s, so a 45 s clip holds 3 different 15 s segments
TEMPOS=(1.05,0.95,1.08,0.92) # derived variant = other segment + tempo (pitch kept), so it never sounds like the earlier post
def recycle(a,lst,mp,used,cm):
    arg=lambda k:(a[a.index(k)+1] if k in a else None)
    if a[0]=="commit_recycle":
        st,f,d,use=a[1:5]; base=f.split("_s")[0]+".mp3"; seg=f.split("_s")[1].split("_")[0]
        key=f"{base}#s{seg}"; assert key not in used,"variant ALREADY USED"
        t=next(x for x in lst if x["file"]==base); assert t["theme"] in mp[st]["themes"],"theme not allowed for style"
        used[key]={"date":d,"use":use,"style":st,"theme":t["theme"],"title":t["title"],"recycled":True,"derived":f}
        json.dump(used,open(USED,"w"),indent=1)
        open(LOG,"a").write(f"- {d} {use}: {f} \"{t['title']}\" - {t['artist']} [{t['theme']}, style {st}] RECYCLED (new segment/tempo of {base})\n");print("committed",key);return
    st=a[1];assert st in mp;prev=arg("--prev-theme");sib=arg("--sibling-theme");n=int(arg("--n") or 3);days=int(arg("--days") or 21);lo,hi=mp[st]["bpm"]
    lim=(datetime.date.today()-datetime.timedelta(days=days)).isoformat();last={}
    for k,v in used.items(): b=cm.get(k.split("#")[0],k.split("#")[0]);last[b]=max(last.get(b,""),v["date"])
    segs_used={}
    for k in used:
        if "#s" in k: segs_used.setdefault(k.split("#")[0],set()).add(int(k.split("#s")[1]))
    out=[]
    for t in lst:
        if t["id"] not in last or last[t["id"]]>lim: continue
        if t["theme"] not in mp[st]["themes"] or t["theme"] in (prev,sib) or not lo*0.9<=t.get("bpm",lo)<=hi*1.1 or t.get("full_dur",60)<30: continue
        free=[g for g in SEGS if g not in segs_used.get(t["file"],set()) and g>0] or []   # segment 0 is the original start, always used before
        if not free: continue
        g=free[0];tp=TEMPOS[(len(segs_used.get(t["file"],()))+g//15)%len(TEMPOS)]
        out.append((last[t["id"]],t,g,tp))
    out.sort(key=lambda x:x[0]);print(f"{len(out)} recyclable tracks (last use >= {days} days ago)")
    res=[]
    for _,t,g,tp in out[:n]:
        src=clip_path(t);dn=t["file"].replace(".mp3",f"_s{g}_t{int(tp*100)}.mp3");dst=CLIPS+dn
        if src and not os.path.exists(dst): subprocess.run(["ffmpeg","-y","-v","error","-ss",str(g),"-i",src,"-t","20","-filter:a",f"atempo={tp}","-b:a","128k",dst],check=True)
        res.append({"derived_file":dn,"path":dst if os.path.exists(dst) else None,"base":t["file"],"title":t["title"],"theme":t["theme"],"bpm":round(t.get("bpm",0)*tp,1),"segment_s":g,"tempo":tp,"last_used":_})
    print(json.dumps(res,indent=1))
def main():
    a=sys.argv[1:]
    if a[0]=="restore":
        os.makedirs(CLIPS,exist_ok=True)
        for s in [f"s{i}" for i in range(8)]+[f"x{i}" for i in range(4)]:
            tag=f"musiclib_{s}"
            try: ids=subprocess.check_output(["gh","api",f"repos/Rodantmat/Alphadog-Styles/releases/tags/{tag}","--jq",'.assets[]|select(.name|endswith(".zip"))|.id']).split()
            except subprocess.CalledProcessError: print("no release",tag); continue      # extra shards (musiclib_x*) exist only once music-build-extra has run
            for i in ids:
                z=f"/tmp/{tag}.zip"; open(z,"wb").write(subprocess.check_output(["gh","api","-H","Accept: application/octet-stream",f"repos/Rodantmat/Alphadog-Styles/releases/assets/{i.decode()}"])); subprocess.run(["unzip","-q","-o",z,"-d",CLIPS],check=True)
        print("clips",len(glob.glob(CLIPS+"*.mp3")));return
    lst=json.load(open(CAT));mp=json.load(open(MAP))["styles"];used=load_used();cm=canon(lst)
    if a[0] in("recycle","commit_recycle"): return recycle(a,lst,mp,used,cm)
    usedid={cm.get(k,k) for k in used}
    if a[0]=="check": print("ok",len(usedid),"used of",len(lst));return
    if a[0]=="commit":
        st,f,d,use=a[1:5];assert st in mp,"unknown style"
        t=next(x for x in lst if x["file"]==f or x.get("legacy")==f)
        assert t["id"] not in usedid,"ALREADY USED"
        assert t["theme"] in mp[st]["themes"],"theme not allowed for style"
        used[t["file"] if t["file"] not in used else f]={"date":d,"use":use,"style":st,"theme":t["theme"],"title":t["title"]}
        json.dump(used,open(USED,"w"),indent=1)
        open(LOG,"a").write(f"- {d} {use}: {t['file']} \"{t['title']}\" - {t['artist']} [{t['theme']}, style {st}]\n");print("committed",t["file"]);return
    st=a[1];assert st in mp,"unknown style (add to docs/music_style_map.json first)"
    arg=lambda k:(a[a.index(k)+1] if k in a else None)
    prev=arg("--prev-theme");sib=arg("--sibling-theme");n=int(arg("--n") or 3);lo,hi=mp[st]["bpm"]
    c=[x for x in lst if x["id"] not in usedid and x["theme"] in mp[st]["themes"] and lo<=x.get("bpm",lo)<=hi and x["theme"] not in (prev,sib) and 30<=x.get("full_dur",60)]
    c.sort(key=lambda x:-x.get("energy",0));seen=set();out=[]
    for x in c:
        if x["theme"] not in seen: seen.add(x["theme"]);out.append(x)
    out+=[x for x in c if x not in out]
    print(f"{len(c)} candidates; clips in {CLIPS} (run 'restore' first if missing)")
    print(json.dumps([{k:x.get(k) for k in("file","title","artist","theme","bpm","energy")}|{"path":clip_path(x)} for x in out[:n]],indent=1))
main()
