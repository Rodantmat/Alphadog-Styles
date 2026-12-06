#!/usr/bin/env python3
"""Print shell exports for a Post B build for the day DATE (owner rule: no clash with the Post A of the same day, the Post A of the next morning,
and the neighbouring Post B reels). Reads docs/schedule.json, docs/style_registry.json, docs/merch_lib_catalog.json, out/postc/<id>/meta.json.
usage: eval "$(python3 scripts/video/b_excl.py YYYY-MM-DD [--no-a-breeds])"   (added 2026-12-06 so every rebuild uses the same exclusions)"""
import json,sys,os,datetime as D
d=sys.argv[1]; relaxA="--no-a-breeds" in sys.argv
S={x["date"]:x for x in json.load(open("docs/schedule.json"))["days"]}
R={e["date"]:e for e in json.load(open("docs/style_registry.json"))}
CAT={e["file"].rsplit(".",1)[0]:e for e in json.load(open("docs/merch_lib_catalog.json"))}
FAM=[{"Navy","Heather Navy"},{"Forest","Forest Green"},{"Sand","Sand Dune"},{"Pink","Light Pink","Soft Pink"},{"Natural","Soft Cream"}]
def fam(c):
    for f in FAM:
        if c in f: return set(f)
    return {c}
POOLC={"Ash","Asphalt","Athletic Heather","Black","Charcoal","Dark Chocolate","Dark Grey Heather","Dark Heather","Forest","Forest Green","Heather Navy","Ice Grey","Khaki","Light Blue","Light Pink","Maroon","Military Green","Natural","Navy","Pink","Red","Sand","Sand Dune","Soft Cream","Soft Pink","Sport Grey","Stone","White"}
def a_info(date):
    e=R.get(date); cols=set(); foam=False; br=set()
    if not e: return cols,foam,br
    for m in e.get("merch",[]):
        c=CAT.get(m)
        if m.startswith("cap_foam"): foam=True
        if c:
            n=c["colour"].replace("Dad Hat ","").replace("Foam Trucker ","").replace("Trim","").strip()
            if n=="Spruce": cols|=fam("Forest")
            elif n in POOLC: cols|=fam(n)
            elif m.startswith("cap_foam"): pass
            else:
                for w in POOLC:
                    if w.lower() in n.lower(): cols|=fam(w)
        else: print("# no catalog for",m,file=sys.stderr)
    for b in e.get("breeds",[]):
        b=b.replace("_"," ").title(); b={"Poodle":"Standard Poodle","Doberman":"Doberman Pinscher","Bulldog":"English Bulldog","Pit Bull":"American Pit Bull Terrier","Aussie":"Australian Shepherd","Boston":"Boston Terrier"}.get(b,b); br.add(b)
        if b=="English Bulldog": br.add("French Bulldog")
        if b=="Pembroke Welsh Corgi": br.add("Pembroke Welsh Corgi")
    return cols,foam,br
def meta(i):
    m=json.load(open(f"out/postc/{i}/meta.json")); return m["meta"] if isinstance(m,dict) else m
dt=D.date.fromisoformat(d); nxt=(dt+D.timedelta(1)).isoformat()
rows=[]
for x in S.values():
    b=x.get("B") or {}; i=b.get("id"); st=(b.get("buffer_status","")+b.get("status","")+x.get("status","")).upper()
    if not i or x["date"]==d or not os.path.exists(f"out/postc/{i}/meta.json"): continue
    # a reel marked blocked in the day's status text is not a neighbour (it is being replaced)
    stx=(x.get("status","")+b.get("note","")+b.get("buffer_status","")).upper()
    if any(f"{i.upper()} {k}" in stx for k in ("BLOCKED","SKIPPED","SHOULD REBUILD")) or "GENERATOR MUST REBUILD" in stx and i.upper() in stx: continue
    if i in os.environ.get("B_IGNORE","").split(","): continue
    rows.append((x["date"],i))
rows.sort(); prev=[i for t,i in rows if t<d]; nx=[i for t,i in rows if t>d]
w=prev[-2:]+nx[:2]
adj=(prev[-1:]+nx[:1])
c1,f1,b1=a_info(d); c2,f2,b2=a_info(nxt)
nocol=set(c1)|set(c2)
for i in adj:
    for m in meta(i):
        if m.get("colour") and m["colour"]!="none": nocol|=fam(m["colour"])
nobreed=set() if relaxA else (b1|b2)
prod=[]; 
if f1 or f2: prod.append("Foam Trucker Hat")
art=prev[-3:]+nx[:3]
bgs=[]
for i in w+prev[-4:]: bgs.append(i)
tk=set()
for dd in (d,nxt):
    for b in R.get(dd,{}).get("bg_ids",[]): tk.add(b)
print(f'export C2_EXCLP={",".join(w)}')
print(f'export C2_EXCL={",".join(w)}')
print(f'export C2_EXCLC={",".join(adj)}')
print(f'export C2_EXCLART={",".join(art)}')
print(f'export C2_EXCLBG={",".join(dict.fromkeys(bgs))}')
print(f'export C2_NOCOL="{",".join(sorted(nocol))}"')
print(f'export C2_NOPROD="{",".join(prod)}"')
print(f'export C2_NOBREED="{",".join(sorted(nobreed))}"')
print(f'export C2_TAKENBG="{",".join(sorted(tk))}"')
sys.stderr.write(f"# {d}: window {w} adj {adj} sameA colours {sorted(c1)} nextA colours {sorted(c2)} nocol {len(nocol)} nobreed {sorted(nobreed)}\n")
