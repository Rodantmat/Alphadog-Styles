"""Merge the extra music shards (release musiclib_x0..x3 catalogs from music-build-extra) into docs/music_catalog.json. Idempotent; prints counts per theme."""
import json,subprocess,collections
cat=json.load(open("docs/music_catalog.json")); have={t["id"] for t in cat}; new=[]
for s in range(4):
    try: aid=subprocess.check_output(["gh","api",f"repos/Rodantmat/Alphadog-Styles/releases/tags/musiclib_x{s}","--jq",f'.assets[]|select(.name=="catalog_x{s}.json")|.id']).decode().strip()
    except subprocess.CalledProcessError: continue
    if not aid: continue
    rows=json.loads(subprocess.check_output(["gh","api","-H","Accept: application/octet-stream",f"repos/Rodantmat/Alphadog-Styles/releases/assets/{aid}"]))
    for t in rows:
        if t["id"] not in have and t.get("full_dur",0)>=30: new.append(t); have.add(t["id"])
cat+=new; json.dump(cat,open("docs/music_catalog.json","w"),indent=0)
print("added",len(new),"total",len(cat),collections.Counter(t["theme"] for t in new))
