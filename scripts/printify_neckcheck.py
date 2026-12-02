"""READ-ONLY: for every live product, record neck-label layers (id,x,y,scale,angle) + any brand logo outside neck. out/neckcheck/summary.json"""
import os,json,time,urllib.request,collections,concurrent.futures as cf
T=os.environ["PRINTIFY_TOKEN"].strip(); H={"Authorization":"Bearer "+T,"User-Agent":"a"}
def call(p):
    for t in range(6):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request("https://api.printify.com"+p,headers=H),timeout=90).read())
        except Exception as e: time.sleep(20+15*t if "429" in str(e) else 3+3*t); err=e
    raise err
ids=json.load(open("out/brand_v2_ids.json")); LOGO={v:k for k,v in ids.items()}
prods=[]
for s in call("/v1/shops.json"):
    pg=1
    while True:
        d=call(f"/v1/shops/{s['id']}/products.json?limit=50&page={pg}"); prods+=[(s["id"],p) for p in d["data"]]
        if pg>=d["last_page"]: break
        pg+=1
print("products",len(prods),flush=True)
sig=collections.defaultdict(list); outside=[]; noneck=[]
for s,p in prods:
    bp=p["blueprint_id"]; neck=[]; seen=False
    for a in p["print_areas"]:
        for ph in a["placeholders"]:
            for im in ph["images"]:
                if ph["position"]=="neck":
                    seen=True; neck.append((im["id"][:10],im.get("type"),round(im.get("x",0),3),round(im.get("y",0),3),round(im.get("scale",0),3),im.get("angle")))
                elif im["id"] in LOGO: outside.append((s,p["id"],bp,ph["position"],LOGO[im["id"]]))
    if bp in (12,145,77,18,39,6) : 
        key=json.dumps([bp,sorted(neck)]); sig[key].append(f"{s}/{p['id']}")
res={"layouts":[{"bp":json.loads(k)[0],"neck":json.loads(k)[1],"n":len(v),"sample":v[:3]} for k,v in sig.items()],"outside_logo":outside[:50],"outside_n":len(outside),"by_bp":dict(collections.Counter(p["blueprint_id"] for s,p in prods))}
os.makedirs("out/neckcheck",exist_ok=True); json.dump(res,open("out/neckcheck/summary.json","w"),indent=1); print("done",len(res["layouts"]),"layouts; outside",len(outside))
