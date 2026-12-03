# t10 — REAL PolyFork world assembly (build only)

## Scope and rule

This is a fresh `rebuild2/` world assembled **only from the four authorized PolyFork
GLBs**. No primitive mesh, no copied/extracted reference frame, no render, no
edit to `rebuild/scene/layout.json`, `rebuild/camera/shots.json`, g1 contracts,
measure.py, gates/thresholds/profiles or publish outputs.

Files owned by t10:

| file | SHA-256 |
|---|---|
| `rebuild2/scene/build_real_set.py` | `adefdc7a687e2e38e2850ec421e705aa604f57a338bc2d14026181253774619d` |
| `rebuild2/scene/world.json` | `83bfe15b8df9dffe815c976556077127807909bb07fc057af677d15d0fe56cea` |
| `rebuild2/assets/polyfork_manifest.json` | `92b899cbf4de6cdcca8ead9b74a5f35d9f39b49287df4ca4e92ca5a1384812e1` |
| `rebuild2/scene/evidence/build_audit.json` | `67f69506ddb90e169813e6582608bd9b9f2234262271e0030872e74f78ce6049` |

The manifest copy is byte-identical to the t9 source
`rebuild/assets/polyfork/manifest.json`; it retains every asset ID, GLB SHA-256,
knob, catalogue grid placement and provenance record. All four GLB digests were
recomputed from the files at build time and matched the manifest.

## Build result

```
/usr/sbin/blender -b --factory-startup --python \
  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/scene/build_real_set.py
REAL_SET_BUILD {"assets":4, "placements":38, "vertices":96171,
  "triangles":32057, "frustum_min_visible":4599, "frustum_pass":true,
  "pass":true, ...}
Blender exit 0; wall time < 200 s; no bpy.ops.render.
```

* World bounds: min `[-4.836, -6.138570, -0.050000]` m, max
  `[4.836, 5.443714, 6.263110]` m, size `[9.672, 11.582284, 6.313110]` m.
  Blender Z-up, metres, origin = lower landing centre at the stair foot.
* 38 placements: 4 cobblestone courtyard tiles, lower/upper landing tiles,
  five wall segments, the pillbox doorway, 4 parapets, 4 shot-anchored cover
  blocks + sandbag caps, 3 ammo crates, 3 dragon's teeth, 4 rubble clusters,
  2 track-rut decals, 2 trench sections and the real cropped stair.
* One material `MAT_PolyFork_OnePalette`: source vertex colours (kit tan/grey
  palette) plus one procedural noise/roughness/dirt chain; no image textures,
  no recolouring, one PolyFork unit = 1 m, kit grid = 4 m.
* Lighting: frozen `rebuild/scene/lighting.py` spec — hard upper-right sun
  (`LGT_Sun_HardUpperRight`, energy 3.45, angle 0.8°, shadow on), low cool fill,
  warm doorway bounce, dim world. Contact occlusion comes from real rubble,
  rut decals, cover junctions and hard shadowing, not primitive shadow cards.

## Real stair transform and residual

The authored 553-placement kit composition is account-gated and was never
fetched; the kit GLB is a 60-part catalogue grid, so all placements above are
authored here. The stair asset is the real `sanctuary-stair-run-0a2120` mesh:
20 steps, 0.15 m rise, 0.40 m going, 4 m width.

The imported triangle bands were measured, then the **last five real steps**
were cropped to source `y ∈ [2.00, 4.00]`, `z ∈ [2.25, 3.00]` using triangles
fully inside that slab (344 of 1800 source triangles retained; the long crossing
stringer triangles are excluded rather than stretched below the floor). The
crop was transformed by

```
scale       = [1.418/4 = 0.3545, 2.836/2 = 1.418000, 4.254/0.75 = 5.672000]
pivot       = [0.0, 2.0, 2.25] m
target base = [0.0, 0.0, 0.0] m
```

which maps source pitch 0.40 → 0.5672 m going, 0.15 → 0.8508 m rise,
4.0 → 1.418 m width and the top to 4.254 m. **No primitive treads were used.**

Residual discrepancy (also in `world.json`): the source has no vertex exactly
at crop z=2.25 m, so the lowest kept real triangle starts at world z =
**0.22688 m** above the lower landing; the tread pitch/going/width and upper
landing height remain exact. Source nosing 0.04 m scales to 0.05672 m versus
the reference 0.03 m (residual +0.02672 m). The t9 whole-asset factors
(rise ×1.418, run ×0.3545) do not describe this five-step crop: they would leave
20 steps, whereas the reference and `layout.json` require five.

## Frustum audit (no renders)

`build_audit.json` projects all 96,171 placed GLB vertices through 14 solved
cameras from `rebuild/camera/shots.json` (SHA-256
`42e53c7af77ffb4312a70b9fc2179325a6a35094a9dd2fb2de633242fe39c6f0`).
Forward is written with `Vector.to_track_quat('-Z','Y')`, the t8 180° fix, with
roll preserved. A cached camera projection matrix is used; no image is read or
written. Pass criterion: ≥400 placed vertices and ≥2 geometry groups inside
each shot frustum (normalized UV within ±0.02, positive depth).

| shot | visible vertices | pass |
|---:|---:|:---:|
| 1 | 9827 | yes |
| 2 | 4810 | yes |
| 3 | 15634 | yes |
| 4 | 28859 | yes |
| 5 | 8385 | yes |
| 6 | 42670 | yes |
| 7 | 18549 | yes |
| 8 | 24946 | yes |
| 9 | 4599 | yes |
| 10 | 60932 | yes |
| 11 | 38831 | yes |
| 12 | 56227 | yes |
| 13 | 60926 | yes |
| 14 | 17455 | yes |

Minimum 4599 vertices (shot 9); all 14 pass. t12 can re-run the same builder
with `--cameras <final-camera-json>` to re-audit its solved cameras; accepted
keys are `shots`/`cameras` with `position` plus `look_at` or `forward`,
`lens_mm`/`focal_px` and optional `roll`.

## What this task does not claim

This is a build-only world. It does not re-solve per-shot cameras (t12), render
stills, judge visual similarity, or change any frozen contract/threshold. The
hard-sun look, material variation and frustum coverage are scene evidence only;
visual acceptance remains t13's job against a frozen new contract. `layout.json`
was read, never copied or edited.
