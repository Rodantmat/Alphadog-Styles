"""Tone-on-tone inside-neck label (owner rule 2026-12-02): ink close to the garment tone so print never shows through to the outside.
MODE=upload : recolor approved v3 logo+name art into light/medium/dark greys and upload -> out/brand_tone_ids.json
MODE=swap   : every live product with an approved v3 neck label gets the tone matching each variant's garment colour. DRY=1 reports; ONLY=id,id limits."""
import os,json,base64,urllib.request,urllib.error,time,collections
from PIL import Image
T=os.environ["PRINTIFY_TOKEN"].strip();MODE=os.environ.get("MODE","swap");DRY=os.environ.get("DRY","1")=="1"
ONLY=set(filter(None,os.environ.get("ONLY","").split(",")))
TONES={"light":(207,207,207),"medium":(127,127,127),"dark":(58,58,58)}
def call(m,p,b=None,retry=8):
    for a in range(retry):
        d=json.dumps(b).encode() if b is not None else None
        r=urllib.request.Request("https://api.printify.com"+p,data=d,method=m,headers={"Authorization":"Bearer "+T,"Content-Type":"application/json","User-Agent":"a"})
        try: return json.load(urllib.request.urlopen(r,timeout=120))
        except urllib.error.HTTPError as e:
            msg=e.read().decode()[:400]
            if e.code in (429,500,502,503,504) and a<retry-1: time.sleep(20*(a+1)); continue
            print("HTTP",e.code,p,msg,flush=True); raise
B2=json.load(open("out/brand_v2_ids.json")); V3={B2["neck_blackink_v3"],B2["neck_whiteink_v3"]}
if MODE=="upload":
    ids={}
    src=Image.open("shop/brand/neck_blackink_v3.png").convert("RGBA"); a=src.split()[3]
    for k,rgb in TONES.items():
        im=Image.new("RGBA",src.size,rgb+(0,)); im.putalpha(a); fn=f"shop/brand/neck_tone_{k}_v4.png"; im.save(fn)
        ids[k]=call("POST","/v1/uploads/images.json",{"file_name":f"alphadog_neck_tone_{k}_v4.png","contents":base64.b64encode(open(fn,"rb").read()).decode()})["id"]
        print(k,rgb,ids[k],flush=True)
    json.dump(ids,open("out/brand_tone_ids.json","w")); raise SystemExit
TID=json.load(open("out/brand_tone_ids.json"))
DARK=("black","navy","charcoal","dark","asphalt","forest","maroon","espresso","brown","deep","military","indigo","midnight","storm","graphite","burgundy","cardinal","royal","kelly","evergreen","pine","cocoa","chocolate","coal","olive","hunter","emerald","purple","plum","denim","slate","steel","oxford","iron","bottle","army")
LIGHT=("white","natural","cream","ivory","light","pale","pastel","sand","soft","bone","vanilla","snow")
def bucket_hex(h):
    h=h.lstrip("#"); r,g,b=[int(h[i:i+2],16) for i in (0,2,4)]; y=(0.299*r+0.587*g+0.114*b)/255
    return "dark" if y<0.33 else "light" if y>0.66 else "medium"
def bucket_name(n):
    n=(n or "").lower()
    return "light" if any(k in n for k in LIGHT) else "dark" if any(k in n for k in DARK) else "medium"
keep=lambda im:{k:v for k,v in im.items() if k in("id","x","y","scale","angle")}
OUT=set(json.load(open("out/brand_v2_ids.json"))[k] for k in ("capback_blackink","capback_whiteink"))   # hat-back logos: must never be printed outside
NECKBP={12,145,77,18,39,6}
res={"fixed":[],"skipped":[],"errors":[]}
for s in call("GET","/v1/shops.json"):
    pg=1
    while True:
        d=call("GET",f"/v1/shops/{s['id']}/products.json?limit=50&page={pg}")
        for p in d["data"]:
            if ONLY and p["id"] not in ONLY: continue
            outside=[(ph["position"],im["id"]) for a in p["print_areas"] for ph in a["placeholders"] if ph["position"]!="neck" for im in ph["images"] if im["id"] in OUT]
            neckimgs=[im for a in p["print_areas"] for ph in a["placeholders"] if ph["position"]=="neck" for im in ph["images"] if im.get("type")!="text/plain"]
            addneck=p["blueprint_id"] in NECKBP and not neckimgs
            if not outside and not addneck: continue
            hexof={}; nameof={}
            for o in p.get("options",[]):
                if o.get("type")=="color":
                    for v in o["values"]: hexof[v["id"]]=(v.get("colors") or [None])[0]; nameof[v["id"]]=v["title"]
            vb={}
            for v in p["variants"]:
                cid=next((i for i in v["options"] if i in hexof),None)
                vb[v["id"]]=bucket_hex(hexof[cid]) if cid is not None and hexof.get(cid) else bucket_name(nameof.get(cid) or v.get("title","").split("/")[0])
            new=[]
            for a in p["print_areas"]:
                base=[{"position":q["position"],"images":[keep(i) for i in q["images"] if i.get("type")!="text/plain" and i["id"] not in OUT]} for q in a["placeholders"] if q["position"]!="neck"]
                base=[q for q in base if q["images"]]
                keepneck=[{"position":q["position"],"images":[keep(i) for i in q["images"] if i.get("type")!="text/plain"]} for q in a["placeholders"] if q["position"]=="neck" and any(i.get("type")!="text/plain" for i in q["images"])]
                if addneck:
                    g=collections.defaultdict(list)
                    for v in a["variant_ids"]: g[vb.get(v,"medium")].append(v)
                    for b,l in g.items(): new.append({"variant_ids":l,"placeholders":base+[{"position":"neck","images":[{"id":TID[b],"x":0.5,"y":0.5,"scale":1.0,"angle":0}]}]})
                else: new.append({"variant_ids":a["variant_ids"],"placeholders":base+keepneck})
            rec=[s["id"],p["id"],p["title"][:50],p["blueprint_id"],"remove-outside" if outside else "","add-neck-tone" if addneck else "",outside[:3]]
            if DRY: res["fixed"].append(rec); continue
            try: call("PUT",f"/v1/shops/{s['id']}/products/{p['id']}.json",{"print_areas":new}); res["fixed"].append(rec)
            except Exception as e: res["errors"].append([s["id"],p["id"],str(e)[:300]])
            time.sleep(0.4)
        if pg>=d["last_page"]: break
        pg+=1
json.dump(res,open("out/fixleft_result.json","w"),indent=1)
print("DRY" if DRY else "LIVE","fixed",len(res["fixed"]),"errors",len(res["errors"]))
for r in res["fixed"]: print(r)
