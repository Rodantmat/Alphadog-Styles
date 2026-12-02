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
res={"swapped":[],"skipped":[],"errors":[]};fb=collections.Counter();bk=collections.Counter()
for s in call("GET","/v1/shops.json"):
    pg=1
    while True:
        d=call("GET",f"/v1/shops/{s['id']}/products.json?limit=50&page={pg}")
        for p in d["data"]:
            if ONLY and p["id"] not in ONLY: continue
            neck=[im["id"] for a in p["print_areas"] for ph in a["placeholders"] if ph["position"]=="neck" for im in ph["images"] if im.get("type")!="text/plain"]
            if not neck: continue
            if not all(i in V3 or i in TID.values() for i in neck): res["skipped"].append([s["id"],p["id"],neck[:2]]); continue
            hexof={}; nameof={}
            for o in p.get("options",[]):
                if o.get("type")=="color":
                    for v in o["values"]: hexof[v["id"]]=(v.get("colors") or [None])[0]; nameof[v["id"]]=v["title"]
            vb={}
            for v in p["variants"]:
                cid=next((i for i in v["options"] if i in hexof),None)
                if cid is not None and hexof[cid]: b=bucket_hex(hexof[cid])
                else: b=bucket_name(nameof.get(cid) or v.get("title","").split("/")[0]); fb[b]+=1
                vb[v["id"]]=b
            new=[]
            for a in p["print_areas"]:
                base=[{"position":q["position"],"images":[keep(i) for i in q["images"] if i.get("type")!="text/plain"]} for q in a["placeholders"] if q["images"] and q["position"]!="neck"]
                g=collections.defaultdict(list)
                for v in a["variant_ids"]: g[vb.get(v,"medium")].append(v)
                for b,l in g.items():
                    bk[b]+=len(l)
                    new.append({"variant_ids":l,"placeholders":base+[{"position":"neck","images":[{"id":TID[b],"x":0.5,"y":0.5,"scale":1.0,"angle":0}]}]})
            if DRY: res["swapped"].append([s["id"],p["id"],p["blueprint_id"],len(new)]); continue
            try: call("PUT",f"/v1/shops/{s['id']}/products/{p['id']}.json",{"print_areas":new}); res["swapped"].append([s["id"],p["id"],p["blueprint_id"],len(new)])
            except Exception as e: res["errors"].append([s["id"],p["id"],str(e)[:300]])
            time.sleep(0.4)
        if pg>=d["last_page"]: break
        pg+=1
    print(s["id"],len(res["swapped"]),len(res["errors"]),flush=True)
res["buckets"]=dict(bk);res["name_fallback"]=dict(fb)
json.dump(res,open("out/tones_result.json","w"),indent=1)
print("DRY" if DRY else "LIVE","swapped",len(res["swapped"]),"skipped",len(res["skipped"]),"errors",len(res["errors"]),"variants by tone",dict(bk),"name-fallback",dict(fb))
