# Asset restore - how any task (scheduled or manual) gets music, backgrounds, cutouts in a fresh workspace
All big files live in GitHub release assets of Rodantmat/Alphadog-Styles (use `gh api`, auth already set). Catalogs are in the repo. Run these FIRST in a fresh workspace; then build.
| Asset | Count | Catalog (in repo) | Restore |
|---|---|---|---|
| Music clips (45 s, 128 kbps, Mixkit free license) | 1,017 tracks (+67 unused-theme) with bpm / energy / theme | docs/music_catalog.json | `python3 scripts/video/pick_music.py restore` (-> out/musiclib/clips/mxNNN.mp3) ; pick with `pick_music.py pick STYLE` ; commit with `commit` |
| Background photos (real, CC0) | 6,026 (3,988 HDRI views, 2,038 textures) | docs/bgcat/catalog_*.json (copy to out/bgcat/) | for s in 0..7: download zips + catalog from release `bgphotos_s$s`, unzip into out/bg (see scripts/bgfetch.py / bg-fetch.yml) ; pick with scripts/video/bgmatch.py (kinds person, closeup, flat, folded, scenery) |
| Printify transparent cutouts | 95 PNG (7 products) | docs/printify_cameras.json, docs/cutout_blocklist.json | release `mocktrans` -> out/trans ; refresh with workflow mocktrans / docs/PRINTIFY_TRANSPARENT.md |
| Multi-breed/colour cutouts (181 pics, 33 breeds, many colours) | 181 | docs/trans2_plan.json | releases `trans2`, `trans2b`, `trans2c`... (each <2 GB; fetch every existing one) -> unzip each zip into out/ (out/trans2/index.json); rebuild with workflow printify-trans2; Post B C2 builder uses it automatically | 
| Merch library (5,159 items; RAW in the zip, must be cleaned: run `python3 scripts/video/lib_fix.py fix` then `audit` after every restore) | 5,159 | docs/merch_lib_catalog.json | D: drive merch_library or release merch-cutouts-v1 -> out/merch_lib |
| People backgrounds (legacy procedural) | 300 | docs/backgrounds_people_catalog.json | superseded by real photos; `python3 social/people_bg/bg_people.py out/bg_people` |
Rebuild music library (new tracks): workflows music-crawl then music-build (8 shards), then merge catalogs into docs/music_catalog.json.
Rules before using any asset: docs/RULES_LEDGER.md, docs/VIDEO_MODELS.md; always `python3 scripts/video/variation.py check ENTRY.json` before building/scheduling a Post A.

Recycled variants (owner 2026-12-05): after restoring music and backgrounds run `python3 scripts/video/bg_variant.py make` (adds out/bg/*_vN.jpg + out/bgcat/catalog_recycled.json). Music variants are made on demand by `pick_music.py recycle STYLE`.

## Expanded libraries (2026-12-05, owner: expand every library) - restore these too, counts are now HIGHER than the table above
- Music: `python3 scripts/video/pick_music.py restore` now also pulls the extra shards (releases musiclib_x0..x3): catalog 1,171 tracks (154 new CC0 ccMixter tracks, ids cc<NNN>, files ccNNN.mp3).
- Backgrounds: `python3 scripts/video/restore_bg.py --extra 2` (original 6,026 + the first 2 expansion shards ~6,000 photos; use --extra 8 for all 24,543 new photos, ~1.2 GB per shard). Catalogs docs/bgcat/catalog_x0..x7.json (copied to out/bgcat by the script). bgmatch only offers photos that exist on disk. Then `python3 scripts/video/bg_variant.py make` for recycled variants.
- Cutouts (trans2): plan docs/trans2_plan.json = 1,465 pictures (was 472), releases `trans2` (+ index.json), `trans2b`, ... (rebuilt 2026-12-06 in 6 parallel shards; >2 GB so split; counts in out/trans2/index.json).
- Joke bank: social/laugh/JOKES.md now has 79 jokes (19-79 added), one per laugh video, never repeat.
- If a pool still runs short: recycle (VIDEO_RULES 17), then widen the exclusion window one step and log it.

## Pre-cleaned merch library (2026-12-10)
Release `merchlib-clean` (workflow merch-lib-clean) holds merch_lib with lib_fix ALREADY applied (5,159 items, audit 0 fail, .clean_v2 marker included). Restore:
  mkdir -p /home/claude/alphadog-styles/out && cd /tmp && for f in $(curl -sL https://api.github.com/repos/Rodantmat/Alphadog-Styles/releases/tags/merchlib-clean | python3 -c "import sys,json;print(' '.join(a['browser_download_url'] for a in json.load(sys.stdin)['assets'] if 'part_' in a['name']))"); do curl -sLO $f; done; cat mlc.tar.part_* | tar -x -C /home/claude/alphadog-styles/out
Then run ONLY `python3 scripts/video/lib_fix.py audit` (fast, must say fail 0). Do not run the 60-minute `fix` unless the release is missing or audit fails. Rebuild the release with workflow merch-lib-clean whenever lib_fix.py/sprite_clean.py change.
trans2 cutouts: releases trans2, trans2b (each unzip into the repo ROOT; zips contain out/trans2/...).

## Fresh-workspace dependencies (learned 2026-12-10 generator run)
Before building: `pip install --break-system-packages cairosvg pymatting rembg librosa` (engine imports them); restore kl_engine + media_extra from prod-assets (PRODUCTION_RUNBOOK); copy the brand logo to /home/claude/passive-income/brand/alphadog_logo.png. The FIRST C2 build audits all 1,465 trans2 cutouts (~45 min) and writes a cache; later builds in the same workspace are fast, so build Post B reels in one run after the first.
d7 ("which one is yours") has no automated builder: use the fallback in the generator prompt (least-recently-used of d1-d6).

## d7 IS automatable (2026-12-17)
d7 "which one is yours" builds with `mkdir -p /tmp/s && python3 scripts/video/engine/vidW2.py social/cfg/d7e_which_one.json` (cfg: out, music, ss, cta, 4 scenes with item product/breed/code + bgmatch bg id). Needs >=3 distinct views (use variation.view(): back / front_big_head / front_small_emblem). Use it for d7 days instead of the d1-d6 fallback. Fresh-workspace logo copy: cp refs/alphadog_logo.png /home/claude/passive-income/brand/.
