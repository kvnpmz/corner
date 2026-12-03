# PolyFork real-asset ingestion — rebuild/assets/ASSETS.md

Build-only ingestion task (t9). **No renders, no PNGs, no `bpy.ops.render`, no installs, no edits to frozen v3 contract/targets/measure.py/gates/thresholds.** All files are under `rebuild/assets/` in this worktree.

Let `REBUILD=/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild` (relative paths below are from the worktree root).

## 1. Acquired assets (4/4)

| id | source | licence / attribution | tris | measured bbox after Blender import, Z-up (m) | exported SHA-256 | file |
|---|---|---|---:|---|---|---|
| `concrete-pillbox-ea855a` | OFFLINE catalog `tools/polyfork/catalog/catalog.json` + `polyfork add` (CLI) | GLB: **CC BY 4.0** — "Concrete Pillbox by Polyfork (https://polyfork.dev/asset/concrete-pillbox-ea855a), CC BY 4.0"; alternatively Polyfork licence, no credit/no redistribution. https://polyfork.dev/licensing | 780 | min `[-2,-2,0]`, max `[2,2,2.17]`, size `[4,4,2.17]` | `e8f23cc214737515c9a06bca894d201f6f4f7c0d61afb19772b477004952db4c` | `$REBUILD/assets/polyfork/concrete-pillbox-ea855a.glb` |
| `sanctuary-stair-run-0a2120` | OFFLINE catalog + `polyfork add` (CLI) | GLB: **CC BY 4.0** — "Sanctuary Stair Run by Polyfork (https://polyfork.dev/asset/sanctuary-stair-run-0a2120), CC BY 4.0" | 1800 | min `[-2,-4,0]`, max `[2,4,3.45]`, size `[4,8,3.45]` | `14b2547df58ddfce059c43739460fcd7a43df04750e8a94f678e3ba2f8b9ebcf` | `$REBUILD/assets/polyfork/sanctuary-stair-run-0a2120.glb` |
| `ammo-crate-ee3ec0` | OFFLINE catalog + `polyfork add` (CLI) | GLB: **CC BY 4.0** — "Ammo Crate by Polyfork (https://polyfork.dev/asset/ammo-crate-ee3ec0), CC BY 4.0" | 845 | min `[-0.439217,-0.236,0]`, max `[0.439217,0.228,0.3]`, size `[0.878434,0.464,0.3]` | `298d74669f5c026163b71facbb46d00abfe5d6b16eb0a311f53bad8249589b4d` | `$REBUILD/assets/polyfork/ammo-crate-ee3ec0.glb` |
| `world-war-ii-ba2289` (kit) | **NOT in offline catalog**; MCP `list_kits`/`get_kit` + 60 free CDN part GLBs | GLBs: **CC BY 4.0** per-part credit, e.g. "Ammunition Crate by Polyfork (https://polyfork.dev/asset/ammunition-crate-a5c550), CC BY 4.0"; kit page https://polyfork.dev/kit/world-war-ii-ba2289. Alternative: Polyfork licence, no credit/no redistribution | 93276 (sum of 60 API part counts; measured export 93276) | min `[-2,-4,-1.810271]`, max `[118,162,12.521227]`, size `[120,166,14.331498]` (60-part catalogue grid + terrain) | `c8be3aead6c86de0cfe62dd50317fa4c0af29518167503ae235e2b1b1ef7ea27` | `$REBUILD/assets/polyfork/world-war-ii-ba2289.glb` |

Source GLB SHA-256s (raw downloads, before normalisation) are in `polyfork/manifest.json` and `source_meta/kit_parts_sha256.json`:

- pillbox `5664cea5c9f15cb3c4579d5968634bb6344d0765f57b45b092c79c8de57ef5a2` (91,512 B)
- stair `62e3714544ec4547668e45ccafd486c21c63b288f50672241587bf9311c165ce` (206,472 B)
- ammo crate `fe2a89eabf21effea3803e2a7951f1b7c3245ec2cf231ff8ece89ed763313d3d` (99,028 B)
- kit aggregate `8be810535162d82bb041d261f81e55df9a9f4a808a5b27131607f61fb4877d59` (60 files, 12,528,816 B)

Manifest: `$REBUILD/assets/polyfork/manifest.json` — entries carry `id`, `source`, `sha256`, `tri_count`, `bbox_m`, material/palette notes, `import_transform`, exact acquisition command, source SHA and probe measurements. Every GLB was exported twice from the same Blender scene and both SHA-256s matched (`deterministic_reexport: true`).

## 2. Palette, scale and import transform

Source convention (PolyFork/prompt.txt and per-asset API): **metres, real-world scale, Y-up, front +Z, model rests on `y=0`**. Blender's glTF importer converts Y-up to **Z-up**; no extra rotation or scaling is applied. On disk the GLBs use the glTF-spec Y-up; in the Blender scene they are Z-up, 1 unit = 1 m. `import_transform` in the manifest records this for each asset.

- Pillbox palette (share): `#9c8a80`(.551), `#7e6a62`(.205), `#3a3f45`(.187), `#a89a72`(.041), `#6e6244`(.015). 4×4 m footprint, 2.17 m high, 1 material, vertex colours, no textures, named `door` pivot.
- Stair palette: `#ded7cc`(.364), `#f0eae0`(.253), `#e7dfd2`(.124), `#ebe4d8`(.123), `#f4f0e8`(.101), `#bf8569`(.033). 4 m wide × 8 m long, bbox height 3.45 m, walkable rise 3.0 m, 20 steps of 0.15 m rise / 0.40 m going, 1 material, no textures.
- Ammo crate palette: `#45495d`(.405), `#4f6284`(.383), `#b2a299`(.142), `#c6ab55`(.067), `#d9dbe0`(.002). API `size_m {x:0.88,y:0.3,z:0.46}` maps to measured Z-up `[0.878434,0.464,0.3]`; 5 materials, vertex colours, no textures.
- WW2 kit: **one shared palette and scale for all 60 parts** (`get_kit` → `usage.parts_are_built_to_agree`: "the kit agrees on the knobs"; 4 m grid, 3 m floor height, 4×4 m tiles, 2.1 m doors, 1.8 m infantry, 90° rotations, floor top 0.05 m). Representative part palette from `api_ammunition-crate-a5c550.json`: `#c4b68c`(.285), `#2e3236`(.178), `#897a54`(.148), `#978558`(.119), `#4a5340`(.071), `#b7842f`(.059). Per-part `colorway` values differ (46 curated option sets on 56/60 parts), but all are built to the one kit palette.
- Kit composition metadata: `parts_published=60`, `parts_planned=60`, `composition.placements=553`, `distinct_parts=60` (the build code mentions 59 non-terrain parts; `get_kit` part rows sum to 552 placements plus the terrain row). **The authored 553-placement layout was not fetched**: it lives in the kit zip and requires a free account. The exported kit GLB is an honest one-instance-per-part 16 m catalogue grid (60 slots), not the composed place. No primitives were substituted.

## 3. Stair-scale discrepancy (quantified, no frozen files touched)

Source asset: 20 steps, 3.0 m rise, 8.0 m run → 0.15 m rise/step, 0.400 m going/step; bbox height 3.45 m. Frozen `scene/layout.json` reference anchors: 5 treads, 0.8508 m rise, 0.5672 m going, 4.254 m total rise, 2.836 m total run, rise/going 1.5.

Percent differences are `(source - reference) / reference × 100`:

| quantity | source | reference anchor | difference |
|---|---:|---:|---:|
| step/tread count | 20 | 5 | **+300.0%** |
| rise per step | 0.150 m | 0.8508 m | **−82.37%** |
| going per step | 0.400 m | 0.5672 m | **−29.48%** |
| total rise | 3.000 m | 4.254 m | **−29.48%** |
| total run | 8.000 m | 2.836 m | **+182.09%** |
| bbox height | 3.45 m | 4.254 m | −18.90% |

Uniform scale cannot reconcile both: matching the rise needs ×1.418 (run becomes 11.34 m, +300% vs reference); matching the run needs ×0.3545 (rise becomes 1.0635 m, −75% vs reference). Slopes differ (asset atan(3/8) ≈ 20.6° vs reference atan(4.254/2.836) ≈ 56.3°).

**Winning anchor: `rebuild/scene/layout.json`.** It is derived from the reference wireboard and feeds the frozen visual contract and camera solve; the PolyFork stair is a surface/detail source. For a reference match, build the visible stair from the 5 treads at 0.8508/0.5672 m, or use the PolyFork stair only as off-path detail. Evidence: `$REBUILD/assets/stair_discrepancy.json` (produced by `stair_discrepancy.py`; layout.json unchanged).

## 4. Reproducible commands

All commands were ≤330 s; exits noted. `REBUILD` is a shell variable set to the absolute rebuild path above.

```sh
# Offline catalog lookup (look up the three ids without network)
cd /workspace/tools/polyfork
python3 -c 'import json; d=json.load(open("catalog/catalog.json")); print([a for a in d["assets"] if a["id"] in ("concrete-pillbox-ea855a","sanctuary-stair-run-0a2120","ammo-crate-ee3ec0")])'

# Acquire the three models (CLI; no account needed for GLB). exit 0 each.
./node_modules/.bin/polyfork add concrete-pillbox-ea855a --dir "$REBUILD/assets" --first --json
./node_modules/.bin/polyfork add sanctuary-stair-run-0a2120 --dir "$REBUILD/assets" --first --json
./node_modules/.bin/polyfork add ammo-crate-ee3ec0 --dir "$REBUILD/assets" --first --json

# Per-asset provenance / palette / licence metadata (saved under source_meta/)
for id in concrete-pillbox-ea855a sanctuary-stair-run-0a2120 ammo-crate-ee3ec0 ammunition-crate-a5c550; do
  curl -s --max-time 30 -o "$REBUILD/assets/source_meta/api_${id}.json" "https://polyfork.dev/api/assets/$id"
done

# Kit: confirm it is absent from the offline catalog, then use MCP. exit 0.
python3 -c 'import json; print([k for k in json.load(open("catalog/catalog.json"))["kits"] if k["id"]=="world-war-ii-ba2289"])'
curl -s --max-time 60 -X POST https://polyfork.dev/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_kit","arguments":{"id":"world-war-ii-ba2289"}}}' \
  -o "$REBUILD/assets/source_meta/mcp_get_kit_world-war-ii-ba2289.json"

# Kit zip attempt (recorded failure, NOT substituted with primitives): exit 3.
./node_modules/.bin/polyfork add --kit world-war-ii-ba2289 --dir "$REBUILD/assets" --json
# stdout: {"error":"This one needs a free account (just an email). Run: polyfork login"}

# Free CDN parts, deterministic sha index; exit 0, 60/60.
cd "$REBUILD/assets" && python3 fetch_polyfork_kit.py

# Build/validate, no renders:
/usr/sbin/blender -b --factory-startup --python "$REBUILD/assets/build_polyfork_assets.py"
/usr/sbin/blender -b --factory-startup --python "$REBUILD/assets/import_check.py"
python3 "$REBUILD/assets/stair_discrepancy.py"
sha256sum "$REBUILD/assets/polyfork/"*.glb
```

MCP `list_kits` was also called with the same JSON-RPC shape and `{"name":"list_kits","arguments":{}}` (id 1); `tools/list` (id 3) confirmed `get_kit` takes `{"id": ...}` (an early `kit_id` attempt returned `No such kit: . Call list_kits.` and was discarded). Parsed MCP response: `source_meta/kit_world-war-ii-ba2289_parsed.json`; CLI kit error: `source_meta/cli_add_kit_stdout.txt` / `_stderr.txt`.

## 5. Import test result

`import_check.py` (Blender 5.0.0, headless, factory settings, **no `bpy.ops.render`**) imports all four GLBs, checks object/mesh counts exactly, triangle counts within ±2%, material presence on every mesh, zero image-texture nodes/file images, file SHA and bbox within ±2%; prints and writes a scene digest.

```
IMPORT_CHECK ammo-crate-ee3ec0 ok=True objects=8 meshes=5 tris=845 delta=0.0%
IMPORT_CHECK concrete-pillbox-ea855a ok=True objects=5 meshes=2 tris=780 delta=0.0%
IMPORT_CHECK sanctuary-stair-run-0a2120 ok=True objects=2 meshes=1 tris=1800 delta=0.0%
IMPORT_CHECK world-war-ii-ba2289 ok=True objects=632 meshes=214 tris=93276 delta=0.0%
SCENE_DIGEST 9d06feea1520542de5e3eba8a5e8e72c51bda475fcc491a04b48f3e40882e7dd
IMPORT_CHECK_RESULT ok=True passed=4/4 exit=0
```

Evidence: `import_check_stdout.txt`, `import_check_report.json`, `build_stdout.txt`, `probe_import.json`.

## 6. Shot usefulness (14-shot rebuild)

| asset | shots / use |
|---|---|
| `concrete-pillbox-ea855a` | doorway and cover in the courtyard approach; especially shots 3 (`red aim_crouch`), 8 (`cover_lean` / `stand_aim`), 10 (`blue cover_lean`, `red aim`), 12 (parapet track) and 14 (blast cover). |
| `sanctuary-stair-run-0a2120` | shots **1, 3, 4, 5, 9** (stair close-up, drift/pull-out, crouch creep, whip back to stairs). Use only after re-scaling to the layout anchors or as off-path detail. |
| `ammo-crate-ee3ec0` | courtyard cover/dressing and prop clusters: shots 3, 8, 10, 12, 13 (leap cover), 14 (blast debris). |
| `world-war-ii-ba2289` kit | walls/parapet/props across all 14: pillbox, sandbag-wall, revetted trench, battle-damaged wall module, dragon's teeth, barbed wire, dugout, cobblestone tiles, rifles/helmets/jerrycans; strongest in shots 1/4/5/9 stair-adjacent set dressing and 6–14 cover/parapet/explosion staging. |

`shot` descriptions are from `$REBUILD/camera/shots.json` (`move_type` and actor anchors); no reference pixels were copied, extracted or used as render inputs.

## 7. Exit codes and guardrails

| command | exit |
|---|---:|
| offline catalog lookups | 0 |
| three `polyfork add <id>` downloads | 0, 0, 0 |
| four `curl` asset metadata calls | 0 each |
| MCP `list_kits`, `tools/list`, `get_kit` | 0 each |
| `polyfork add --kit world-war-ii-ba2289` | **3** (recorded: needs a free account; no substitution) |
| `python3 fetch_polyfork_kit.py` | 0 (60/60 parts) |
| Blender `build_polyfork_assets.py` | 0 (4/4 deterministic GLBs) |
| Blender `import_check.py` | 0 (4/4 passed) |
| `python3 stair_discrepancy.py` | 0 |

No still-render or critic-round budget was used: no `bpy.ops.render`, no PNG/JPG/EXR outputs in `rebuild/assets/`, no package installs, no network pushes, and `git diff` against the frozen contract/measure/gates/threshold/verify files is empty.
