#!/usr/bin/env python3
"""Restore background photos from the release shards into out/bg and the catalogs into out/bgcat.
  restore_bg.py                -> the original library (bgphotos_s0..s7, 6,026 photos)
  restore_bg.py --extra N      -> additionally the first N expansion shards (bgphotos_x0..x7, ~3,000 photos each, 24,543 in all; ~1.2 GB per shard) - use when the 60-day pool runs short
bgmatch.Catalog only offers photos whose file exists in out/bg, so a partial restore is fine."""
import subprocess,sys,os,glob,shutil,json
R=os.path.dirname(os.path.abspath(__file__))+"/../../"; a=sys.argv[1:]
extra=int(a[a.index("--extra")+1]) if "--extra" in a else 0
os.makedirs(R+"out/bg",exist_ok=True); os.makedirs(R+"out/bgcat",exist_ok=True)
tags=[f"bgphotos_s{i}" for i in range(8)]+[f"bgphotos_x{i}" for i in range(extra)]
for t in tags:
    ids=json.loads(subprocess.check_output(["gh","api",f"repos/Rodantmat/Alphadog-Styles/releases/tags/{t}","--jq","[.assets[]|{id,name}]"]))
    for x in ids:
        if x["name"].endswith(".zip"):
            z=f"/tmp/{t}_{x['id']}.zip"; open(z,"wb").write(subprocess.check_output(["gh","api","-H","Accept: application/octet-stream",f"repos/Rodantmat/Alphadog-Styles/releases/assets/{x['id']}"])); subprocess.run(["unzip","-q","-o",z,"-d",R+"out/bg"],check=True); os.remove(z)
    print(t,"ok",flush=True)
for f in glob.glob(R+"docs/bgcat/catalog_*.json"): shutil.copy(f,R+"out/bgcat/")
print("photos",len(glob.glob(R+"out/bg/*.jpg")))
