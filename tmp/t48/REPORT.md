# t48 · shot_005 pilot — blocking vs 3-pose vs 3-pose+in-between

Time-boxed pilot. Three (four) ways to animate one shot, same set, same camera,
same numbers behind both the picture and the measurements. **No production file
was changed** (`git status` clean apart from this `tmp/t48/` directory): the
pilot copies `blender_render.RENDER_SCRIPT` at run time, swaps the placeholder
soldier for an articulated one and injects a per-frame `pose_apply()` call. The
accepted model `/workspace/assets/blender/soldier.glb` is never modified.

- Shot: **shot_005 / scene c05**, spec t 8.1–11.4 (3.267 s, 98 frames at 30 fps),
  reference t 8.133–11.4 of `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`.
- Actor: blue soldier, `pose: "creep"`, `scale: 1.15` (2.06 m), yaw 0 (faces
  down-stairs).
- Root motion: **t47's `path`/`speed`/`t0` only**. `actor_states.blue.at` is
  removed for these variants, exactly as Juniper's t47 note requires; the
  per-shot `at` would otherwise pin the actor as a blocking pose.
  Path = the stair line: `[[-0.325, 1.95, 1.36], [-0.325, -0.35, 0.0]]`,
  `speed = 0.55 / 2.67 ≈ 0.206` (0.55 m/s along the stair line), `t0 = 8.1`,
  `loop: false`.

## Commands (exact)

```bash
cd /root/.agentcraft/goose/worktrees/workspace/kit-t48

# 1. the three variants + production frame, 4 frames each, 720x1280
/workspace/venv/bin/python tmp/t48/pilot_shot005.py
#    -> tmp/t48/out/<variant>_t<time>.png, measure.json, scores.json

# 2. rest-pose baseline of the accepted GLB (armature criterion)
/workspace/venv/bin/python tmp/t48/rest_base.py
#    -> tmp/t48/out/rest_glb.png, rest_empty.png, rest_baseline.json

# 3. side-by-side sheet: reference row + one row per variant
/workspace/venv/bin/python tmp/t48/sheet.py
#    -> tmp/t48/out/sheet.png  (1104 x 3316)
```

Files used by the pilot: `tmp/t48/pilot_shot005.py` (model + driver),
`tmp/t48/pose_snippet.py` (articulated primitive soldier, injected),
`tmp/t48/sheet.py`, `tmp/t48/rest_base.py`.

Frames rendered per variant (720x1280, EEVEE 16 samples, 2.4 s/frame):

| variant | files |
|---|---|
| a_blocking | `a_blocking_t{8.30,9.87,10.80,11.30}.png` |
| b_3pose | `b_3pose_t{…}.png` |
| c_3pose_inbetween | `c_3pose_inbetween_t{…}.png` |
| c+ (extra, see below) | `cplus_swing_key_t{…}.png` |
| production truth | `prod_glb_t9.87.png` (accepted GLB, tuned blocking `at`) |
| rest pose | `rest_glb.png`, `rest_empty.png` |

## The variants

All four use the **same articulated pilot soldier** (rigid primitives on one
root empty, no armature, no skin, no new mesh) so that only the animation
differs. The production GLB is one static mesh (72,929 verts, 3 primitives,
`skins: 0`, `animations: 0`) — it cannot hold a pose, so a pose cycle has to be
built on articulated geometry for this test to mean anything.

Gait model, local metres on the 1.8 m figure, forward = −y, hip 0.86 m:

- 3 keys per cycle: contact-L, passing, contact-R at phases 0, 1/3, 2/3.
- Stance is 2/3 of the cycle; the foot travels 2F backwards, so with
  **cycle travel `D = 3F`** (`D = 1.10 m`, `F = 0.367 m`) a stance foot is
  world-stationary while the root covers `D`.
- Phase is driven by **horizontal travel**, not wall clock:
  `u = (y_start − y_root)/D`. This is the cheap substitute for foot locking.

| variant | pose at frame time |
|---|---|
| a_blocking | one pose (`pose_at(0)`), held for all 98 frames; root still moves |
| b_3pose | 3 keys, **snapped** to the nearest key (pose-to-pose, no in-betweens) |
| c_3pose_inbetween | 3 keys, **linear in-between** between the two neighbouring keys |
| c+ (extra) | 3 keys **+ one extra in-between key** at mid-swing (`K=4`), linear |

`c+` was added because `c` revealed the actual defect of a 3-key cycle: with
keys only at 0/1/3/2/3 the swing foot has no lifted key, so the in-between drags
it along the ground. The task's "one in-between" can mean either an interpolated
frame (c) or one extra key pose (c+); both were rendered.

## Measurements (same joint numbers the frames are rendered from)

Stance foot, per frame over the whole 98-frame shot:

| variant | horizontal slip, mean | max/frame | sole vs tread, min…max |
|---|---|---|---|
| a_blocking | **15.8 mm/frame** (0.47 m/s, always sliding) | 15.8 mm | −0.448 … +0.404 m |
| b_3pose | 31.5 mm/frame | **405.9 mm** (teleport) | −0.448 … +0.404 m |
| c_3pose_inbetween | **2.4 mm/frame** (7 cm/s) | 2.4 mm | −0.439 … +0.376 m |
| cplus_swing_key | 5.3 mm/frame | 15.8 mm | −0.326 … +0.381 m |

Reference for scale: f = 1907 px, subject depth ≈ 5.5 m, so 1 mm ≈ 0.35 px,
0.35 m ≈ **120 px** (≈ 9 % of frame height). Slip of 2–5 mm/frame is invisible;
405 mm in one frame is a visible pop; 0.35 m of sole/tread error is a foot
floating above or sinking through a step.

Root height error against the treads it walks over: **−0.205 … +0.162 m**
(because the path is a ramp through the nosings, not a staircase).

## t40 instrument (picture_gate.compare / two_time_consistency)

ssim / edge per frame, against the reference at the same time
(thresholds ssim 0.812, edge 0.429, two_time 0.833):

| variant | 8.30 s | 9.87 s | 10.80 s | 11.30 s | two_time |
|---|---|---|---|---|---|
| a_blocking | 0.863 / 0.195 | 0.809 / 0.209 | 0.804 / 0.202 | 0.809 / 0.174 | 0.33 (2/6) |
| b_3pose | 0.863 / 0.195 | 0.812 / 0.206 | 0.804 / 0.202 | 0.810 / 0.177 | 0.50 (3/6) |
| c_3pose_inbetween | 0.863 / 0.197 | 0.812 / 0.210 | 0.804 / 0.206 | 0.811 / 0.178 | 0.50 (3/6) |
| cplus_swing_key | 0.863 / 0.198 | 0.812 / 0.209 | 0.804 / 0.205 | 0.811 / 0.178 | 0.50 (3/6) |
| prod_glb (GLB, tuned blocking) | — | 0.796 / 0.177 | — | — | — |

Read this honestly: the instrument is **not applicable to the animation
question at this framing**. Our pilot camera is wide and static against a set
whose stairs/background differ from the reference's; ssim is ~0.80 for every
variant and edge ~0.2 for every variant (edge < 0.429 fails across the board),
so the deltas between variants are inside the noise of the set mismatch. The
two-time score (0.33–0.50 < 0.833) says the pilot track does not move like the
reference track — again dominated by framing (reference is a pull-out medium
tracking shot: analysis/breakdown.json `camera_traj: pull_out`, `net_zoom_pct −7.74`,
`pan_px_per_s 55.6`, `pose_change 0.481`). t40 can rank variants only after the
camera/framing work (Juniper's) lands. What it *does* establish: none of the
four variants moves the number, so motion alone will not buy the picture gate —
framing/set parity has to.

Frames genuinely differ (mean |Δ|, 0–255 scale): within a variant across the
four times 6.3–10.6; between variants at t = 9.87, 3.30–3.41 (blocking vs any
posed variant), 1.39–1.40 (snapped vs interpolated), 0.56 (c vs c+). Only the
actor's pixels move, so these are small numbers on a 720x1280 frame — the same
magnitude the reference shows between its own consecutive frames.

## Judgement by eye (sheet.png)

Row 1 reference @ 8.30/9.87/11.30; rows 2–5 the four variants at the same times.

- **a_blocking** — the figure glides down the flight without a step. Feet are
  welded to the root: over 3.27 s each foot travels the whole 1.56 m of root
  travel. Silhouette is static, so at 27 % frame height the descent reads as a
  statue on a conveyor. Fails the shot.
- **b_3pose** — three poses held and swapped: contact-L → passing → contact-R.
  It reads as a strobing mannequin: the stance foot jumps 0.41 m in one frame
  (405.9 mm, ~140 px) every 0.18–0.37 s, and between snaps the feet slide with
  the root exactly like (a). Worse than (a), not better.
- **c_3pose_inbetween** — smooth, and the stance foot is genuinely planted
  horizontally (2.4 mm/frame). The creep reads. Defect: with no swing key the
  in-between drags the swinging foot along the ground (it never lifts), so on
  frames where one leg should be in the air both feet are on the treads. Legible
  at this size, but wrong if the shot is ever framed tighter.
- **c+ (3 keys + one swing key)** — best of the four: stance planted, swing foot
  lifts 0.14–0.30 m, silhouette cycles convincingly at 27 % frame height. This
  is the cheapest variant that reads as "creeping down stairs".
- All four still **clip the steps**: sole vs tread error −0.33 … +0.38 m. On the
  c+ row you can see the down foot hanging in front of a riser instead of on the
  tread, because the root rides the ramp while the treads are stepped.

## Verdict

**Pose-to-pose survives. IK/armature is required only for foot contact, and an
armature is not the cheapest way to get it.**

1. A limb pose cycle does not need an armature. Three keys survive if (i) the
   cadence is locked to root travel (`D = 3F`), and (ii) a fourth, swing key is
   added. With those two, stance slip drops from 15.8 mm/frame (blocking) to
   2.4–5.3 mm/frame — sub-pixel at the pilot's framing. Without them, blocking
   and snapped 3-pose both fail visibly (full slide / 0.41 m pops).
2. Stair contact does need foot targets: the `at`/`path`/`speed` model moves a
   *point*, and the pose places feet relative to that point. The path can carry
   z, so the root descends the stair line (here a ramp through the nosings), but
   nothing knows where a tread is. Measured sole-vs-tread error: **−0.45 … +0.40 m**
   (≈ 120 px) on every variant including c+. Root-vs-tread error alone is
   −0.21 … +0.16 m. Fixing this needs a per-frame foot target pinned to the
   tread plane (2-bone analytic leg IK, ~40 lines of math) or a hand-authored
   per-tread root/pose table (works for one flight, does not generalise).
3. Since the accepted GLB is a single static mesh (no joints), any pose cycle or
   IK needs articulated geometry. Two routes:
   - **A. Articulated primitives in `blender_render.py`** (what this pilot
     renders): joints + pose keys + 2-bone IK, ~150 lines in the renderer,
     pose/stride data in the job. No GLB regeneration, no asset invalidation, no
     camera invalidation *by construction* — but the picture changes (different
     silhouette from the GLB: `prod_glb` ssim 0.796 vs pilot 0.812 here), so
     every tuned camera needs one eye pass.
   - **B. Rig the GLB** (armature + skin on 72,929 verts, rest pose = bind pose,
     then key poses + IK): regenerates `soldier.glb`, invalidates the
     "model accepted AS-IS" record and touches every tuned camera. Cost is
     several times route A.

**Recommendation: stop here and take route A; do not rig the GLB** unless Root
wants the accepted GLB silhouette preserved at the cost of the rig.

## Armature acceptance criterion (checked, nothing to test yet)

No rig was built, so the criterion is not yet exercised — but its baseline is
measured and stored, so route B starts from a hard number instead of an opinion
(`tmp/t48/out/rest_baseline.json`):

- accepted model `/workspace/assets/blender/soldier.glb`: 72,929 verts,
  3 primitives, `skins: 0`, `animations: 0`.
- rest-pose bbox (glTF, y-up): x −0.5247 … +0.5247, y 0 … +1.7878,
  z −0.3436 … +1.0700; **feet at the origin** (min y = 0 exactly).
- rest-pose silhouette through the pilot camera (projected vertex mask,
  720x1280): bbox px `[93, 600, 396, 960]`, 8,781 px,
  `mask_sha256 = 8ce3364894ed42117c6c7158cf1746d7da4db633a34ad98fee2398e6704ab5e3`.
- Criterion for a proposed rig: same mask hash, same bbox, same bbox origin,
  and `y_min == 0` in the rest pose. Any deviation = fail (cameras would need
  re-tuning).

## Stair planting: what the chosen approach does and does not solve

- **Horizontal (y): solved.** Root follows the stair line via `path` waypoints
  sampled at frame time; the pose phase is derived from horizontal travel with
  `D = 3F`, so a stance foot's world y is constant to 2.4 mm/frame (c) /
  5.3 mm/frame (c+) while the root moves 1.56 m. Blocking has no such mechanism
  (15.8 mm/frame = full slide); snapped 3-pose has the right idea but no
  in-betweens (405.9 mm jumps).
- **Vertical (z): not solved.** `path` z is the body's height only. Following
  the stair line as a ramp gives root-vs-tread error −0.21 … +0.16 m; the foot
  adds the pose's own z, giving −0.45 … +0.40 m sole-vs-tread. This is the one
  thing left for IK (or an authored per-tread table).
- The production set's own stair run (four 0.55 × 0.68 m blocks at y 2.5–4.7)
  is **~25° off the tuned c05 camera axis and 5 m behind the actor's tuned
  position** (projected at px (977, −23) — off frame). The pilot therefore
  staged the descent on a pilot-only flight (`pose_snippet.build_pilot_stairs()`,
  4 treads of 0.55 × 0.34 m at x −0.325, y −0.05…2.15) and a pilot camera
  (`at [-0.3, 0.7, 1.4], az 1.0, rad 6.0, dy 3.6, fov 52`), because a 2.06 m
  figure on any raised step is cropped by the tuned camera (its head leaves the
  top of frame from feet-v ≈ 700 upward). Staging the reference's "creeps down
  the stairs" on the production set is therefore a **set/camera placement** task
  for whoever owns t25/t36, not an animation task.

## What this pilot did not do

- No full render (17 pilot frames + 2 rest frames only, 2.4 s each).
- No mesh rebuild, no GLB change, no armature, no IK implementation.
- No camera re-tuning for production; the pilot camera is explicit and static.
- No claim about other shots; the cadence constants (`D`, stance duty 2/3) are
  shot_005's, not a general gait.
