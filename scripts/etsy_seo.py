"""Etsy search wording (2026-12-30): long-tail, buyer-intent titles and a full set of 13 multi-word tags per listing.
Used by market_plan.py for plat=etsy; `apply()` PATCHes title+tags only (no inventory/photo changes) on the live listings.
Why: 61 listings had 23 views in total; several listings carried only 9-11 tags and multi-breed titles named 'Shirt' once."""
import json,os
KW={"french_bulldog":["french bulldog","frenchie"],"labrador_retriever":["labrador","lab","black lab","yellow lab","chocolate lab"],
 "golden_retriever":["golden retriever","golden","retriever"],"german_shepherd":["german shepherd","gsd"],"dachshund":["dachshund","doxie","wiener dog","sausage dog"],
 "poodle":["poodle","standard poodle"],"beagle":["beagle"],"rottweiler":["rottweiler","rottie"],"german_shorthaired_pointer":["gsp","german shorthair","pointer dog"],
 "bulldog":["english bulldog","bulldog"],"cane_corso":["cane corso","corso"],"cavalier_king_charles_spaniel":["cavalier","king charles","cavalier king"],
 "yorkshire_terrier":["yorkie","yorkshire terrier"],"australian_shepherd":["aussie","australian shepherd","aussie shepherd"],"doberman_pinscher":["doberman","dobie"],
 "pembroke_welsh_corgi":["corgi","welsh corgi"],"miniature_schnauzer":["schnauzer","mini schnauzer"],"boxer":["boxer dog","boxer"],"pomeranian":["pomeranian","pom"],
 "bernese_mountain_dog":["bernese","berner","bernese mountain"],"shih_tzu":["shih tzu"],"great_dane":["great dane","dane"],"boston_terrier":["boston terrier","boston"],
 "chihuahua":["chihuahua","chi"],"havanese":["havanese"],"siberian_husky":["husky","siberian husky"],"pug":["pug"],
 "american_pit_bull_terrier":["pitbull","pit bull","pittie"],"border_collie":["border collie","collie"],"shiba_inu":["shiba inu","shiba"],
 "mini_poodle":["mini poodle","toy poodle"],"bichon_frise":["bichon frise","bichon"],"maltese":["maltese"]}
NOUNS={"tee":["shirt","tee","tshirt"],"hoodie":["hoodie","sweatshirt"],"wtank":["tank top","tank"],"tank":["tank top","tank"],"polo":["polo shirt","polo"],"cap":["hat","dad hat","cap"]}
GEN={"tee":["dog mom gift","dog dad gift","gift for dog lover","line art dog shirt","minimalist dog tee"],
 "hoodie":["dog mom sweatshirt","dog dad hoodie","gift for dog lover","line art dog hoodie","dog lover hoodie"],
 "wtank":["dog mom tank top","womens racerback","gift for dog lover","dog mom gift","line art dog tank"],
 "tank":["dog dad tank top","dog lover tank","gift for dog lover","dog dad gift","line art dog tank"],
 "polo":["dog dad polo shirt","dog dad gift","golf dog polo","gift for dog lover","dog lover polo"],
 "cap":["dog dad hat","dog mom hat","dog trucker hat","gift for dog lover","dog lover cap"]}
def _fit(parts):
    return next((p for p in parts if len(p)<=20),None)
def breed_tags(b,pk):
    k=KW[b]; n=NOUNS[pk]; c=[]
    def add(x):
        if x and len(x)<=20 and x not in c: c.append(x)
    add(_fit([f"{k[0]} {x}" for x in n]))
    add(f"{k[0]} gift")
    if len(k)>1: add(_fit([f"{k[1]} {x}" for x in n]))
    add(f"{k[0]} mom"); add(f"{k[0]} dad")
    if len(k)>1: add(f"{k[1]} gift"); add(f"{k[1]} mom")
    add(f"{k[0]} lover")
    for kk in k[2:]:
        add(_fit([f"{kk} {x}" for x in n])); add(f"{kk} gift")
    if len(k)>1: add(f"{k[1]} dad"); add(f"{k[1]} lover")
    add(f"{k[0]} owner gift"); add(f"{k[0]} lover gift")
    return c
def tags(pk,br):
    n=len(br); g={1:4,2:3,3:2}.get(n,1); per=[breed_tags(b,pk) for b in br]; out=[]; i=0
    while len(out)<13-g and any(per):
        p=per[i%n]
        if p:
            x=p.pop(0)
            if x not in out: out.append(x)
        i+=1
    for x in GEN[pk]:
        if len(out)>=13: break
        if x not in out: out.append(x)
    for p in per:
        while len(out)<13 and p:
            x=p.pop(0)
            if x not in out: out.append(x)
    for x in ["dog lover gift","dog owner gift","pet lover gift","dog mom gift","dog dad gift"]:
        if len(out)<13 and x not in out: out.append(x)
    return out[:13]
T=lambda s:" ".join(w.capitalize() if w not in("gsp","gsd") else w.upper() for w in s.split(" "))
NOUN={"tee":"Shirt","hoodie":"Hoodie","wtank":"Tank Top","tank":"Tank Top","polo":"Polo Shirt","cap":"Hat"}
def title(pk,br,BR,SHORT,old):
    N=NOUN[pk]; lim=140
    if len(br)==1:
        b=br[0]; k=KW[b]; a=T(k[1]) if len(k)>1 else T(k[0]); name=BR[b]
        if a.lower()==name.lower(): a=T(k[0])
        extra=T(k[2]) if len(k)>2 else None
        P={"tee":[f"{name} Shirt",f"{a} Mom Gift",f"{a} Dad T-Shirt",f"{extra+' ' if extra else ''}Line Art Dog Tee","Minimalist Dog Lover Gift"],
           "hoodie":[f"{name} Hoodie",f"{a} Mom Sweatshirt",f"{a} Dad Gift",f"{extra+' ' if extra else ''}Line Art Dog Hoodie","Dog Lover Gift"],
           "wtank":[f"{name} Tank Top",f"{a} Mom Gift","Women's Racerback Tank",f"{extra+' ' if extra else ''}Line Art Dog Tank","Dog Lover Gift"],
           "tank":[f"{name} Tank Top",f"{a} Dad Gift",f"{a} Mom Tank",f"{extra+' ' if extra else ''}Line Art Dog Tank","Dog Lover Gift"],
           "polo":[f"{name} Polo Shirt",f"{a} Dad Gift",f"{a} Mom Polo","Golf Polo with Line Art Dog Emblem","Dog Lover Gift"],
           "cap":[f"{name} Hat",f"{a} Dad Hat",f"{a} Mom Gift","Line Art Dog Trucker Cap, Dad Cap","Dog Lover Gift"]}[pk]
    elif len(br)<=4:
        nm=[BR[b] for b in br]
        if len(", ".join(f"{x} {N}" for x in nm))>100: nm=[SHORT.get(b,BR[b]) for b in br]
        P=[f"{x} {N}" for x in nm]+{"wtank":["Women's Racerback Dog Mom Tank","Line Art Dog Gift"],"cap":["Dog Dad Hat, Dog Mom Gift","Line Art Trucker Cap"],
            "polo":["Dog Dad Gift","Line Art Dog Polo"],"hoodie":["Dog Mom Dog Dad Gift","Line Art Dog Sweatshirt"],"tank":["Dog Dad Dog Mom Gift","Line Art Dog Tank"],
            "tee":["Dog Mom Dog Dad Gift","Line Art Dog T-Shirt"]}[pk]
    else: return old
    t=P[0]
    for p in P[1:]:
        if len(t)+2+len(p)<=lim: t+=", "+p
    return t
def apply(arg="dry"):
    import etsy_api as E
    ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    plan=json.load(open(f"{ROOT}/store/data/market_plan.json")); st=json.load(open(f"{ROOT}/out/market_etsy_state.json"))
    sid=E.shop_id() if arg!="dry" else 0; ok=0
    for L in plan["listings"]:
        if L["plat"]!="etsy" or L["id"] not in st["map"]: continue
        lid=st["map"][L["id"]]
        assert len(L["title"])<=140 and all(len(x)<=20 for x in L["tags"]) and len(L["tags"])<=13
        if arg=="dry": print(L["id"],lid,"|",L["title"],"|",len(L["tags"]),L["tags"]); continue
        r=E.call("PATCH",f"/shops/{sid}/listings/{lid}",form={"title":L["title"],"tags":",".join(L["tags"])})
        if r.get("_err"): print("ERR",L["id"],lid,r)
        else: ok+=1
    print("ETSY SEO applied",ok)
