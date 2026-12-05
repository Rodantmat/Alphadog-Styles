#!/usr/bin/env python3
"""sched_set_b.py DATE NEWID THEME MUSIC 'note' : point docs/schedule.json day DATE at the new Post B reel (status built, needs scheduling)."""
import json,sys
d,i,th,mu,note=sys.argv[1:6]
p="docs/schedule.json"; S=json.load(open(p))
for x in S["days"]:
    if x["date"]==d:
        old=(x.get("B") or {}).get("id")
        x["B"]={"id":i,"reel":f"out/postc/{i}/reel.mp4","slot":"20:00 PT","theme":th,"music":mu,"note":f"replaces {old} ({note})" if old and old!=i else note}
        x["status"]=f"A as before | B {i} built, needs scheduling (replaces {old})" if old and old!=i else f"B {i} built, needs scheduling"
json.dump(S,open(p,"w"),indent=1)
