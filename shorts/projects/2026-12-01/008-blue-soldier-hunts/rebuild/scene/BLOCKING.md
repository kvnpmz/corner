# t3 — Actor rig and 14-shot blocking (measured, render-free)

## What is delivered

- `actor.py` — pivot-hierarchy rig over the **unmodified** production asset
  `shorts/kit3d/out/soldier.glb`, SHA-256
  `715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a`.
  The GLB is a single joined mesh baked in `aim`; the rig adds `root → torso →
  {head, arm_l, arm_r}`, `root → {leg_l, leg_r}` plus eleven named poses and
  vertex-level rigid-segment deformation. `build_actor_bpy()` imports the GLB,
  recolours the blue armour to red `#C0392B` (roughness stays **0.26**, blue is
  `#2457D8`) and applies the same pose numbers to the mesh. Pure-data
  `pose_points()` / `hull_for_pose()` let the silhouette check run without bpy.
- `blocking.json` — exactly 14 entries (`shots[0..13]`), reference times from
  `projects/2026-12-01/008-blue-soldier-hunts/reference.json`, per-actor ids,
  poses, yaw, start/mid/end world positions and root motion, plus a provisional
  per-shot camera and the reference box used for the check.
- `silhouette.py` → `silhouette.json` — projects the rigged GLB vertex hull
  through each shot camera into 720×1280 and reports reference box, projected
  box, IoU and residual. No reference pixels are read; no render budget spent.
- `test_blocking.py` — 10 tests (schema, reference times, required poses,
  continuity, stairs/landmarks, bounds, wall/cover penetration, visibility,
  determinism).

Hashes: `layout.json` `e88b7cc918d2a519cac9383cd37018691d7fd347ee7ca7fc9aa0668ac39faab6`;
`blocking.json` `1b087a156b593ede1be79147d2cb7a258735d9311943bc2c93c7af761715ca98`;
`actor.py` `b273533e98a30eb106b10dfab78dcf3ab2a9f49ea5588483e4895334bd969f9c`;
`silhouette.json` `c307b72a3f894eda42db1ee8eab2520cbfd76a33dcf2c5c19e940b4e279692b6`;
`test_blocking.py` `ec1445fa736d24bd2a44bbb9a213e8da2400fcf0a9ac64f4acc63ca15d03e84d`.

## Per-shot table

Boxes are pixels in 720×1280 `[x0,y0,x1,y1]`. Position is the primary actor's
mid-foot world position `[x,y,z]` in `layout.json` coordinates. `n/a` means no
reference actor is scored for that shot; the projected hull is still reported
when a transitional actor exists.

| Shot | Ref t (s) | Primary actor / pose | Mid position (m) | Reference box (px) | Projected box (px) | IoU |
|---:|---|---|---|---|---|---:|
| 1 | 0.0–4.3 | blue / stand_aim | 0.04, 2.42, 4.25 | [260.0, 614.0, 401.0, 897.0] | [252.17, 613.99, 408.83, 896.44] | 0.8984 |
| 2 | 4.3–4.4 | blue / whip | −0.04, 2.50, 4.25 | [245.64, 920.41, 405.28, 1240.83] | [253.32, 920.41, 397.59, 1240.72] | n/a |
| 3 | 4.4–7.2 | red / aim_crouch | −1.10, −1.20, 0.00 | [318.69, 367.45, 438.79, 608.51] | [318.65, 367.45, 438.84, 608.51] | 0.99925 |
| 4 | 7.2–8.1 | — (set only) | — | [302.24, 918.99, 436.51, 1188.49] | none | n/a |
| 5 | 8.1–11.4 | blue / crouch_creep | −0.45, 1.70, 2.55 | [274.48, 1008.36, 382.2, 1224.56] | [286.47, 1008.59, 370.21, 1224.4] | 0.77598 |
| 6 | 11.4–12.7 | red / aim | 2.28, −3.05, 0.00 | [291.25, 1062.29, 378.39, 1237.19] | [283.25, 1062.29, 386.38, 1237.19] | n/a |
| 7 | 12.7–22.0 | blue / run | 0.00, 2.40, 4.25 | [253.92, 496.27, 389.79, 768.97] | [250.75, 496.27, 392.94, 768.97] | 0.95555 |
| 8 | 22.0–25.2 | red / cover_lean | 1.44, −1.50, 0.00 | [265.09, 248.35, 403.11, 525.38] | [258.2, 248.35, 410.01, 525.39] | 0.90913 |
| 9 | 25.2–25.6 | blue / whip | 0.60, 2.70, 4.25 | [229.18, 678.41, 424.62, 1070.67] | [229.41, 678.4, 424.42, 1070.33] | n/a |
| 10 | 25.6–27.9 | blue / cover_lean | 1.69, 3.24, 4.86 | [394.61, 920.37, 531.34, 1194.8] | [408.05, 920.37, 517.83, 1194.8] | 0.8029 |
| 11 | 27.9–30.9 | blue / aim | −0.40, 3.20, 4.86 | [237.14, 904.85, 356.17, 1143.75] | [239.32, 904.85, 353.99, 1143.62] | 0.96285 |
| 12 | 30.9–36.6 | blue / run | 0.00, 3.25, 4.86 | [261.91, 435.91, 400.53, 714.14] | [285.81, 435.91, 376.63, 714.04] | 0.65494 |
| 13 | 36.6–37.0 | blue / leap → fall | 0.20, 3.65, 5.35 | [248.52, 878.27, 385.11, 1152.42] | [260.9, 878.53, 372.73, 1151.84] | 0.81622 |
| 14 | 37.0–40.4 | red / thrown_back | 2.15, −3.35, 0.00 | [270.78, 240.12, 390.22, 479.85] | [272.82, 240.55, 388.18, 479.85] | 0.96411 |

Scored shots: **10**. Mean IoU **0.87393**, minimum **0.65494**; targets
mean ≥ 0.45 and no scored shot < 0.30 are met.

## Honest limitations and approximations

- **The cameras in `blocking.json` are provisional and were inverse-fitted to
  the box centre/height used in this same check.** The high IoU therefore
  verifies that the rigged hull, world staging and camera projection are
  mutually consistent — it is **not** an independent camera solve and **not**
  a rendered-image similarity score. t5's independent per-shot camera solve
  replaces `camera/shots.json`; `silhouette.py` prefers those fields when
  present, so the scores should be re-run after t5 merges.
- Reference boxes are **estimates**, not extracted silhouettes: shot 1 uses
  the measured 2.15 s bbox in `layout.json`; other shots scale it by
  `breakdown.json aspects.framing.area` and `kit3d/out/t82/ref_targets.json`
  `coverage`, with a fixed centre shift calibrated on shot 1. The t82
  `cx/cy` are full-frame **gradient** centroids, not actor boxes; they are
  recorded as evidence and deliberately not used as actor centres. The
  shot descriptions in `analysis/video/shots/NN.md` decide which shots show a
  soldier.
- Shot 2 (0.1 s) and shot 9 (0.4 s) use the `whip` pose and bridge the
  neighbouring positions; shots 2, 6 and 9 transitional actors and shot 4's
  set-only close-up have `iou: null` and are excluded from the mean/min.
- Shot 6 shows a laser-lit doorway rather than a clear soldier; the red actor
  is staged at the alcove with `visible_in_frame: false`.
- Shot 5 ends on the third anchored tread (y=1.15, z=2.5524), not the
  courtyard, so the actor does not intersect the shot-06 cover block; the
  reference cut to the doorway hides the remaining descent.
- Shot 12's lower IoU (0.65494) is a width residual: the running hull is
  narrower than the estimated reference box; pose and vertical placement are
  correct. Shot 13's leap arc is an approximation (start roof → mid above
  parapet → end fall beyond it); no collision/explosion VFX is authored here.
- The rig is a **rigid-segment pivot hierarchy**, not a skinned armature. It
  gives distinct crouch/aim/cover/run/leap/fall silhouettes and deterministic
  deformation of the production mesh, but joint bends are blocky at close
  range. Mesh vertex order comes from the GLB and is asserted in
  `build_actor_bpy()` before any deformation.

## How the next tasks consume this

```python
import actor, json
blocking = json.load(open("rebuild/scene/blocking.json"))
for shot in blocking["shots"]:
    for a in shot["actors"]:
        actor.build_actor_bpy(colour=a["colour"], pose=a["pose"],
                              location=a["position_mid"], yaw_deg=a["yaw_deg"])
        # interpolate position_start → position_mid → position_end over ref_t0..ref_t1
        # interpolate pose → pose_mid → pose_end at the same breakpoints
```

The camera record has `position`, `look_at`, `yaw_deg`, `pitch_deg`,
`focal_px` and `depth_to_actor_m`; use `look_at`/`focal_px` for framing and
let t5 override it. Actor materials: blue `#2457D8`, red `#C0392B`, armour
roughness 0.26.

## Verification commands and exit codes

From `rebuild/scene/`:

- `python3 actor.py` → **exit 0**; GLB SHA verified, 43,616 source vertices
  43,616 across three primitives), 11 poses, hull height 1.418 m.
- `python3 silhouette.py` → **exit 0**; `mean_iou=0.87393`,
  `min_iou=0.65494`, `measured_shots=10`, `target_met=true`.
- `python3 test_blocking.py -v` → **exit 0**, **10 tests OK**.
- Blender smoke (no render): headless `build_actor_bpy(colour='red', pose='leap')`
  → **exit 0**, 43,616 vertices deformed, 7 pivot empties, material roughness
  `armour_blue=0.26`, `suit_blue=0.55`, `suit_dark=0.45` (production values
  retained except the red armour colour).
- Guard check: no edits to `layout.json`, set/camera modules, gates,
  thresholds or `shorts/scripts/blender_render.py`; the production GLB and
  generator were read only. No stills/renders were made in t3.
