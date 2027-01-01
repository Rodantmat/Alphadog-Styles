"""Read-only: Etsy listing views, favourites, title, tags, price. Prints one line per listing sorted by views."""
import sys,json; sys.path.insert(0,"scripts")
import etsy_api as E
L=E.listings("active")
s=E.call("GET",f"/shops/{E.shop_id()}")
print("SHOP",json.dumps({k:s.get(k) for k in("shop_name","num_favorers","listing_active_count","transaction_sold_count","review_count","is_vacation","title","announcement")}))
rows=[]
for l in L:
    p=l.get("price",{}); pr=p.get("amount",0)/max(1,p.get("divisor",100))
    rows.append((l.get("views",0),l.get("num_favorers",0),l["listing_id"],pr,l.get("title",""),l.get("tags",[]),l.get("materials",[]),l.get("taxonomy_id"),l.get("has_variations"),l.get("shipping_profile_id"),len(l.get("description",""))))
rows.sort(reverse=True)
print("TOTAL listings",len(rows),"views",sum(r[0] for r in rows),"favs",sum(r[1] for r in rows))
for r in rows: print("L",json.dumps(r))
if L: print("DESC",json.dumps(L[0].get("description","")[:1500]))
try:
    for sp in E.call("GET",f"/shops/{E.shop_id()}/shipping-profiles").get("results",[]):
        print("SHIP",json.dumps({"id":sp.get("shipping_profile_id"),"title":sp.get("title"),"dest":[(d.get("destination_country_iso"),d.get("primary_cost"),d.get("secondary_cost")) for d in sp.get("shipping_profile_destinations",[])]}))
except Exception as e: print("SHIP err",e)
