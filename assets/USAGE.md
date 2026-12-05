# Asset usage — which assets the shipped films actually load

Last audited: 2026-12-05.

Evidence is byte identity: every `media/*.glb` a film ships was md5-matched against
the files here. Path strings in `src/` were used as a second check; the last five
films load their models only through `staticFile(...)`, so the md5 match is
authoritative.

## The last five films (006, 007, 008, 009, 011)

All five ship the same two meshes:

| Film media file | Source here | md5 |
|---|---|---|
| `blue-soldier.glb` | `film-kit/kit_parts/infantry-rifleman-c1c0a5.glb` | `72422ce8…734e` |
| `rifle.glb` | `film-kit/kit_parts/bolt-action-rifle-2f1793.glb` | `ca8f1bba…3f02` |

Nothing else is read. There is no `.hdr`, no texture file and no props tree in
use: ground, walls, crates and lights are built in code (`src/set.ts`,
`src/scene.tsx`).

## Earlier films still in the repo (002–005)

| Film media file | Source here |
|---|---|
| `crate.glb` | `film-kit/polyfork/ammo-crate-ee3ec0.glb` |
| `bunker.glb` | `film-kit/kit_parts/concrete-pillbox-ea855a.glb` |
| `panel.glb` | `film-kit/kit_parts/public-notice-board-d21c89.glb` |
| `blue-soldier.glb`, `red-soldier.glb` | `film-kit/kit_parts/infantry-rifleman-c1c0a5.glb` |
| `rifle.glb` | `film-kit/kit_parts/bolt-action-rifle-2f1793.glb` |

## What moved out

Everything below had no reference from any film under `films/` and no reference
from live tooling. It is in `archive/assets-unused/` (gitignored), not deleted.

| Path | Size | What it was |
|---|---|---|
| `shelf/` | 1.1 G | 23 PolyHaven prop sets, 221 files; `fir_tree_01` alone is 933 M |
| `film-kit-extra/` | 60 M | staging copies of prop GLBs for `900-t2-raea`, `001-3d-explainer-streetrace`, `902-video-by-murphmaxxing`, `004-enemy-live-action` — none of those dirs exist |
| `tex/` | 6.2 M | 3 PolyHaven PBR sets: `concrete_wall_008`, `grass_medium_01`, `rock_ground_02` |
| `env/` | 3.1 M | 2 1k HDRs: `studio_small_08`, `kloofendal_48d_partly_cloudy` |
| `potted_plant_04/` | 2.1 M | PolyHaven model |
| `blender/` | 1.5 M | `soldier.glb`, the old Blender actor. Only a stale README line in `tools/video-pass/` pointed at it; its `blender_render.py` is gone |
| `ArmChair_01/` | 764 K | PolyHaven model |
| `baseball_01/` | 208 K | PolyHaven model |
| `pencil_01/` | 84 K | generated model |
| `drone/` | 52 K | generated model |
| `fetch_model.py`, `make_drone.py`, `make_pencil.py` | 20 K | the generators for the three models above |

Restore any of them with `mv archive/assets-unused/<name> assets/<name>`.
