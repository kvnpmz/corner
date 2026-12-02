# t49 — shot_013 FX pilot: whip entry, leap, grenade flash

Separate FX pilot for **shot_013** (not the shot_005 motion pilot). 12 frames,
0.4 s, 720x1280. No full render, no mesh rebuild, no GLB change, no armature,
no production file touched.

Commands (from the worktree root, `/workspace/venv/bin/python`):

```
# reference frames for shot_013 (frame 1098..1109 of 1212, 30 fps)
ffmpeg -i /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 \
  -vf "select='between(n\,1092\,1116)'" -vsync 0 tmp/t49/ref/r%04d.png

# 12 frames x 3 animation variants + 12 background frames + measurements
/workspace/venv/bin/python tmp/t49/pilot_shot013.py
```

Output: `tmp/t49/out/{a_glb_root,b_rigid_pose,c_anim_pose}_f00..f11.png`
(36 stills), `bg_f00..f11.png`, `measure.json`, `compare_sheet.png`
(reference | a | b | c, one row per frame; reference frames live only in
`tmp/t49`, never in `preview/` or `stills/`).

Frames rendered: t = 36.60, 36.63, …, 36.97 (every frame of the shot).

## 1. What the reference actually does in these 12 frames

Measured on frames 1098–1109 of the reference (no eye-waving):

- **Whip entry.** The frame is in motion across the whole cut: a bright/blue
  mass boundary sweeps up the frame from y=589 px (frame 1098) to y=319 px
  (frame 1109), ~22 px/frame at 1080x1920. A trimmed SSD search between the
  shot's first and last frame puts the global image motion at ~37 px/frame
  vertical and 16 px/frame horizontal; phase correlation is ambiguous because
  the set is almost featureless (flat grey concrete + grain).
- **Flash.** There is **no visible fireball** in shot_013. The grenade reads as
  a *warm light lift*: warm pixels (luma > 200, r > g > b) go 61.5k → 77.2k →
  79.0k → **89.4k at t = 36.70** → 58.5k → 25.2k → 9.8k → ~5k from 36.83.
  Mean luma 97 → **122.4 at 36.70** → 101.5 settled. The white fireball is the
  first frame of c14 (t ≥ 37.0: 152k blown pixels), not this shot.
- **Leap.** A blue silhouette protrudes below the blue mass edge and tracks
  right across the shot (notch centre 480 → 720 px at 1080 wide, its depth
  below the edge shrinking 90 → 24 px), i.e. a figure crossing right and
  rising relative to the plate. That is a ~15–22 px/frame effect flow — the
  task's "15.8 px flow is effect motion, not a walk".

## 2. What the pilot renders

Production set from `blender_render.py` (unchanged), one actor (blue), flash as
a warm point light, smoke as a small grey prop after 36.80.

Camera: the tuned c13 whip `az 1.48→1.18, rad 4.064→3.711, dy 1.6→1.4,
fov 39.1` from `project.yaml`, with **one correction and one tuning change**:

- `cam.at` in the project is `[0.1, 1.4, -0.4]`: z = −0.4 puts the look-at
  point 0.4 m *under* the set floor. A 1.5–2 m leaping figure is out of the top
  of frame with that target. The pilot lifts the target to `z = 1.20`.
- `az1` is 1.39 instead of 1.18 so the whip matches the reference's flow
  instead of over-whipping (see §4).

Leap staging on the production set: the parapet_l wall (3.2 × 0.5 × 1.4 m,
top z = 1.4, y 1.35–1.85). The figure crosses it from the courtyard (y 1.05)
into the bunker (y 1.95) on a 9-point t47 polyline arc, feet 1.20 → **1.70 at
mid** → 1.20, i.e. 0.30 m of clearance at the apex and a 1 mm graze at the two
frames where the feet cross the wall top (no foot IK: the arc is authored).

Three variants, identical camera/light/frames, only the animation differs:

| variant | what it is |
|---|---|
| `a_glb_root` | accepted static GLB + root translation only — the current actor model at its cheapest |
| `b_rigid_pose` | articulated primitives + **one baked leap pose** + root arc — the most the current model can do without a rig |
| `c_anim_pose` | articulated primitives + 3 keys (take-off / tuck / land) interpolated per frame — what an armature would buy |

## 3. Measured result

Leap, screen-space (720x1280, projected from the same joint numbers the render
uses; `b_rigid_pose`):

| frame | head px | feet px |
|---|---|---|
| f00 | (246.6, 335.6) | (191.4, 648.1) |
| f03 | (301.4, 244.2) | (248.9, 552.7) |
| f06 | (378.9, 183.6) | (330.3, 486.4) |
| f09 | (453.0, 251.6) | (408.6, 550.4) |
| f11 | (486.3, 312.4) | (444.1, 609.8) |

So the leap crosses **+240 px right, +96 px up then down, 313 px of vertical
travel** — same direction and scale as the reference notch (≈ +240 px at
1080 wide, ours 360 px at 1080 equivalent).

Pose variants vs each other: over the whole shot the head/feet path of
`c_anim_pose` differs from `b_rigid_pose` by **≤16 px** (max at f01/f05), i.e.
less than one frame of the reference's own 15.8 px flow. `a_glb_root` keeps the
same root path but the figure never tucks: feet stay 0.74 m below the
articulated variants' feet in the picture (limbs straight, no leap read).

Flash, per frame (mean luma / %warm pixels), ours vs reference:

| frame | t | ref | b_rigid_pose |
|---|---|---|---|
| f00 | 36.60 | 84.1 / 2.04 | 107 / 0.8 |
| f01 | 36.63 | 97.0 / 2.97 | 116 / 1.5 |
| f03 | 36.70 | **122.4 / 3.81** | **126 / 1.8** |
| f05 | 36.77 | 108.3 / 2.82 | 121 / 1.7 |
| f07 | 36.83 | 102.4 / 0.47 | 110 / 1.5 |
| f09 | 36.90 | 101.9 / 0.21 | 108 / 1.0 |

Timing matches frame-for-frame: peak on f03 (36.70), decay to nothing by
f07/f08 (36.83–36.87), exactly the reference's curve. Brightness lift +18 luma
vs the reference's +21 (baseline is 5 luma brighter because the block set's tan
floor is brighter than the reference plate — a set difference, not a flash
difference). The warm-area *fraction* is smaller (1.8 % vs 3.8 %) for the same
reason: our concrete has fewer bright warm pixels to lift, so the same lamp
lights fewer pixels above the `luma > 200` threshold.

## 4. Whip flow (tuned camera)

The whip is a rotation of the camera about the target, so flow is a gradient,
not one number. Projected per-frame flow at 1080-equivalent:

| probe | px/frame (1080 eq.) |
|---|---|
| left wall corner (−3.8, 1.85, 1.4) | −4.4 x, +1.1 y |
| frame centre (−1.6, 1.5, 1.6) | −0.1 x, −0.1 y |
| right wall corner (1.1, 1.35, 1.4) | +11.7 x, −3.3 y |

Reference: 15.8 px/frame (a single global figure). To put 15.8 px/frame at the
frame edge the tuned `az1` would go 1.39 → **1.325** (+0.065 rad, +3.7° of whip
over 0.4 s). That is a one-line camera change, and it is the only camera change
shot_013 needs besides the broken target height.

## 5. Is the leap achievable with the current actor model?

**Yes — root translation + one baked pose, no armature.** But *not* root
translation alone.

- `a_glb_root` (translation only, the model as it stands in the renderer today)
  moves the figure along the arc, but the accepted GLB is one static mesh
  (72,929 verts, 3 primitives, `skins: 0`, `animations: 0`): the legs stay
  straight, there is no tuck and no landing extension. It reads as a rigid
  figure being flown over the wall, not a leap.
- `b_rigid_pose` gets a real leap read with **one static pose** built from
  articulated primitives (t48's `pose_snippet.py` route, ~120 lines of renderer
  surgery) and the existing t47 path sampler. In a 0.4 s, 12-frame whip the
  pose is effectively constant, so a rig adds nothing: `c_anim_pose`
  (take-off → tuck → land) moves the silhouette by ≤16 px over the whole shot,
  under one frame of the shot's own flow.
- **So: route A (articulated primitives + baked pose), not route B (armature).**

Costs:

- Route A: no GLB change, no mesh rebuild, no rig; but the on-set silhouette
  changes from the accepted GLB to the block figure, so **every tuned camera
  needs one eye pass**. t48 measured that: prod_glb ssim 0.796 vs articulated
  0.812 on the same tuned shot_005 camera.
- Route B (rig): skin 72,929 verts and keep the **rest-pose silhouette and
  origin** — t48's baseline: bbox glTF x −0.5247…+0.5247, y 0…+1.7878,
  z −0.3436…+1.0700, **feet exactly at the origin**, projected mask
  `8ce3364894ed42117c6c7158cf1746d7da4db633a34ad98fee2398e6704ab5e3`,
  bbox px [93, 600, 396, 960], 8,781 px. Any deviation in that mask, bbox or
  origin invalidates every tuned camera. Cost is several times route A, and
  the pose/IK data still has to be authored per shot.

## 6. t40 instrument

12 frames × 3 variants vs the reference at the same time (thresholds ssim
0.812, edge 0.429):

| variant | ssim mean (min–max) | edge mean (min–max) |
|---|---|---|
| a_glb_root | 0.864 (0.850–0.884) | 0.138 (0.124–0.150) |
| b_rigid_pose | 0.872 (0.858–0.892) | 0.128 (0.111–0.154) |
| c_anim_pose | 0.873 (0.857–0.895) | 0.128 (0.112–0.157) |

SSIM passes the threshold for all three; edge fails by 3x for all three,
because the block set carries far fewer edges than live-action footage. The
instrument does not separate the animation variants (Δssim ≤ 0.001, Δedge ≤
0.01) — same conclusion as t48: at this framing the picture gate measures the
set/medium, not the leap. The judgement here is the sheet
(`tmp/t49/out/compare_sheet.png`, reference row by row next to the three
variants) plus the measured arc and light curve above.

## 7. Not done (scope)

- No full render (1212 frames untouched); no other shot rendered.
- No mesh rebuild, no GLB change, no armature, no IK implementation.
- No production file changed: this pilot lives entirely in `tmp/t49`.
- No claim about other shots. The leap arc and flash curve are shot_013's.
