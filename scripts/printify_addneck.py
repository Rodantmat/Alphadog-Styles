"""Add the approved v3 neck label (black ink on light garments, white ink on dark) to every live product of a neck-capable blueprint that has none.
Printify auto-adds its mandatory required layer (size/fabric/origin/care) on save. Existing artwork is untouched. DRY=1 lists only. ONLY=id,id limits."""
import os,json,urllib.request,urllib.error,time,collections
T=os.environ["PRINTIFY_TOKEN"].strip();DRY=os.environ.get("DRY","1")=="1"
ONLY=set(filter(None,os.environ.get("ONLY","").split(",")));BPS={12,145,77,18,39,6}
def call(m,p,b=None,retry=8):
    for a in range(retry):
        d=json.dumps(b).encode() if b is not None else None
        r=urllib.request.Request("https://api.printify.com"+p,data=d,method=m,headers={"Authorization":"Bearer "+T,"Content-Type":"application/json","User-Agent":"a"})
        try: return json.load(urllib.request.urlopen(r,timeout=120))
        except urllib.error.HTTPError as e:
            msg=e.read().decode()[:400]
            if e.code in (429,500,502,503,504) and a<retry-1: time.sleep(20*(a+1)); continue
            print("HTTP",e.code,p,msg,flush=True); raise
DARK=("black","navy","charcoal","dark","asphalt","forest","maroon","espresso","brown","deep","military","indigo","midnight","heather navy","storm","graphite","burgundy","cardinal","royal","kelly","evergreen","dk ","pine","cocoa","chocolate","coal","olive","hunter","emerald","purple","plum","denim","slate","steel","oxford","iron","bottle","army")
def is_dark(c): c=(c or "").lower(); return any(k in c for k in DARK) and not any(k in c for k in ("light","white","natural"))
B2=json.load(open("out/brand_v2_ids.json")); V3={"white":B2["neck_whiteink_v3"],"black":B2["neck_blackink_v3"]}
cc={}
def colors(bp,pv):
    if (bp,pv) not in cc: cc[(bp,pv)]={v["id"]:v["options"].get("color") for v in call("GET",f"/v1/catalog/blueprints/{bp}/print_providers/{pv}/variants.json")["variants"]}
    return cc[(bp,pv)]
keep=lambda im:{k:v for k,v in im.items() if k in("id","x","y","scale","angle")}
res={"done":[],"errors":[],"skipped":[]}
for s in call("GET","/v1/shops.json"):
    pg=1
    while True:
        d=call("GET",f"/v1/shops/{s['id']}/products.json?limit=50&page={pg}")
        for p in d["data"]:
            bp=p["blueprint_id"]
            if bp not in BPS or (ONLY and p["id"] not in ONLY): continue
            if any(ph["position"]=="neck" and ph["images"] for a in p["print_areas"] for ph in a["placeholders"]): continue
            col=colors(bp,p["print_provider_id"]); new=[]; ok=True
            for a in p["print_areas"]:
                base=[{"position":q["position"],"images":[keep(i) for i in q["images"] if i.get("type")!="text/plain"]} for q in a["placeholders"] if q["images"] and q["position"]!="neck"]
                g={"white":[],"black":[]}
                for v in a["variant_ids"]: g["white" if is_dark(col.get(v)) else "black"].append(v)
                for ink,l in g.items():
                    if l: new.append({"variant_ids":l,"placeholders":base+[{"position":"neck","images":[{"id":V3[ink],"x":0.5,"y":0.5,"scale":1.0,"angle":0}]}]})
            if DRY: res["done"].append([s["id"],p["id"],bp,len(new)]); continue
            try: call("PUT",f"/v1/shops/{s['id']}/products/{p['id']}.json",{"print_areas":new}); res["done"].append([s["id"],p["id"],bp,len(new)])
            except Exception as e: res["errors"].append([s["id"],p["id"],str(e)[:300]])
            time.sleep(0.4)
        if pg>=d["last_page"]: break
        pg+=1
    print(s["id"],len(res["done"]),len(res["errors"]),flush=True)
os.makedirs("out",exist_ok=True); json.dump(res,open("out/addneck_result.json","w"),indent=1)
print("DRY" if DRY else "LIVE","done",len(res["done"]),"errors",len(res["errors"]),collections.Counter(r[2] for r in res["done"]))
