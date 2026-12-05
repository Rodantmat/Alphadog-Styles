#!/usr/bin/env python3
"""Print the C2_EXCLP value (comma list of Post B reel ids) a new Post B for DATE must exclude.
Rule 8 (no breed twice inside the 7-post window = the 2 Post B reels before and the 2 after, as the auto-scheduler checks it).
Reads docs/schedule.json; skips the reel of DATE itself and any reel flagged BLOCKED/SKIPPED/rebuild (they will be replaced).
Usage: python3 scripts/video/b_window.py YYYY-MM-DD   -> e.g. c69,c70   (use: C2_EXCLP=$(python3 scripts/video/b_window.py 2026-12-09) python3 scripts/video/postc2_build.py ...)
Also prints, to stderr, the breeds that remain available (pool check)."""
import json, sys, os
d=sys.argv[1]; S=json.load(open("docs/schedule.json"))["days"]
rows=[]
for x in S:
    b=x.get("B") or {}; i=b.get("id")
    if not i or x["date"]==d: continue
    st=(b.get("buffer_status","")+b.get("status","")).upper()
    if any(k in st for k in ("BLOCKED","SKIPPED","REBUILD")): continue
    if os.path.exists(f"out/postc/{i}/meta.json"): rows.append((x["date"],i))
rows.sort()
prev=[i for t,i in rows if t<d][-2:]; nxt=[i for t,i in rows if t>d][:2]
w=prev+nxt
used=set()
for i in w:
    m=json.load(open(f"out/postc/{i}/meta.json")); m=m["meta"] if isinstance(m,dict) else m; used|={y["breed"] for y in m if y.get("breed")}
sys.stderr.write(f"window {w}: {len(used)} breeds excluded\n")
print(",".join(w))
