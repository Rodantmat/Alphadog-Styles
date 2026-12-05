#!/usr/bin/env python3
"""Recycle the OLDEST used background photos as NEW-looking variants (owner 2026-12-05: oldest material may be reused mixed/changed, never exactly as it was).
  bg_variant.py make [--days 21] [--max 300]   -> for backgrounds last used >= --days ago: write out/bg/<name>_v<k>.jpg (mirror + 12-20% re-crop + slight grade) and add rows to out/bgcat/catalog_recycled.json
Deterministic (same input = same variant), so run it in every fresh workspace right after the bgphotos restore; bgmatch.Catalog then treats the variants as ordinary, never-used backgrounds (registered under their own file name)."""
import json,glob,os,sys,datetime,hashlib
from PIL import Image, ImageEnhance
R=os.path.dirname(os.path.abspath(__file__))+"/../../"
a=sys.argv[1:]; arg=lambda k,d:(type(d)(a[a.index(k)+1]) if k in a else d)
days=arg("--days",21); mx=arg("--max",300)
used=json.load(open(R+"docs/bg_used.json")); lim=(datetime.date.today()-datetime.timedelta(days=days)).isoformat()
rows={}
for f in sorted(glob.glob(R+"out/bgcat/catalog_[0-9]*.json")):
    for r in json.load(open(f)): rows[r["file"]]=r
old=sorted([k for k,v in used.items() if v<=lim and k in rows and "_v" not in k],key=lambda k:used[k])[:mx]
out=[]
for k in old:
    h=int(hashlib.md5(k.encode()).hexdigest(),16); v=1+h%3; name=k.replace(".jpg",f"_v{v}.jpg"); dst=R+"out/bg/"+name
    if not os.path.exists(dst):
        src=R+"out/bg/"+k
        if not os.path.exists(src): continue
        im=Image.open(src).convert("RGB"); W,H=im.size; z=0.12+0.08*((h>>8)%3)/2        # keep 80-88 % of the frame
        cw,ch=int(W*(1-z)),int(H*(1-z)); x0=int((W-cw)*(((h>>12)%3)/2)); y0=int((H-ch)*(((h>>16)%3)/2))
        im=im.crop((x0,y0,x0+cw,y0+ch)).resize((W,H),Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)
        im=ImageEnhance.Color(im).enhance(0.92+0.16*((h>>20)%3)/2); im=ImageEnhance.Brightness(im).enhance(0.96+0.08*((h>>24)%3)/2)
        im.save(dst,quality=92)
    r=dict(rows[k]); r["file"]=name; r["name"]=r.get("name","")+f" (variant {v})"; r["recycled_from"]=k; out.append(r)
os.makedirs(R+"out/bgcat",exist_ok=True); json.dump(out,open(R+"out/bgcat/catalog_recycled.json","w")); print("variants",len(out))
