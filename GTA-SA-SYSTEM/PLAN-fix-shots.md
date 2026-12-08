# PLAN — fix the three shot defects (walker backwards, car backwards, actors through the ground)

**Spec, then code.** Every requirement has a number measured **today**, an instrument that decides it,
and a pass condition that is a number or an observable frame fact. A number I did not measure is not in
this file.

Target tree: `/workspace/work/2026-12-06-gta-sa-corner/`
Delivered master: `out/master.mp4` — **1170 frames, 39.0 s, 720×1280, h264 yuv420p, silent**
(`evidence/gate.txt` **15/15**, `evidence/anim-gate.txt` **11/12**, C2 the only red).

Status: **approved — owner interview 2026-12-08 11:22–11:58. All three decisions taken (§5).
Ready for one worker, end to end, no questions back.**

---

## 0. SKILLS AND INSTRUMENTS — load each one before its step

**Load the skills first, in this order. Do not work from memory of any of them.**

| when | what | where | why it matters here |
|---|---|---|---|
| **first** | `make-the-film` | skill, and `/workspace/tools/make-the-film/` | the working method: prove your biggest doubt before building, keep a workprint, **look → name → change**, deliver what you saw |
| **before any image question** | `vision-skills` → then the `glance` CLI | `/workspace/tools/agent-vision-toolkit/skills/vision-skills/SKILL.md` then `/workspace/tools/agent-vision-toolkit/bin/glance` | answers "which way is he facing", "does the shoe sit on the ground" **from the frame**, not from the numbers. Use `--region X1,Y1,X2,Y2` to crop first. `glance` = what; `ground`/`detect` = where; `trace` = exact geometry |
| **before reading any .forma or car number** | `forma-check` | `/workspace/tools/forma-check/SKILL.md`, entry `forma_check.py` | the numbers beat your eyes. Run **`--up y`** (the car GLB is Y-up). `--baseline` / `--expect-change` proves an edit changed what it claimed |
| **before touching a model or a modelling step** | `blender-modeler` | `/workspace/tools/blender-modeler/SKILL.md` | **METHOD ONLY — there is no blender binary on this machine** (`which blender` → not found). Use its **Forma-native path** (`forma_check.py` + `forma_views.py`) and its *edit the script, never regenerate* rule. Never invoke blender |
| **before any raea render or TSX edit** | `raea` skill | `/workspace/tools/raea-dist/raea/share/raea/skills/raea/SKILL.md`, plus `craft/` (`story/`, `checks/`, `rubric.md`), and `raea guide motion/3d`, `raea guide motion/animating` on demand | `edit.tsx` is raea TSX. The camera, `position`, `rotation` and `staticFile` semantics are raea's, and the skill's `checks/` is what a "does the shot read" verdict is measured against |
| **when a verdict on the delivered file is needed** | `watch-skill` / `rea-video` | skills | the film still reads as a GTA-era cutscene; no frame was smeared or AI-smoothed |
| **for the era's look and ground contact** | `gta-sa-film` | skill | PS2-era silhouette and foot-plant conventions for a crowd figure |

### Instruments — exact paths, what each proves, where its output lands

| # | instrument | exact path | proves | evidence file |
|---|---|---|---|---|
| I1 | **forma** | `/workspace/tools/forma/target/release/forma` (`eval --scene --out X.glb`) | the car/set meshes are the ones measured; every part bbox in the GLB the render draws | `out/forma-car.txt` |
| I2 | **glance** | `/workspace/tools/agent-vision-toolkit/bin/glance --query "…" [--region X1,Y1,X2,Y2]` | what a frame *looks like*: facing, foot contact, which end of the car | `evidence/D1-glance.txt`, `evidence/D3-glance.txt` |
| I3 | **forma-check** | `/workspace/tools/forma-check/forma_check.py --up y [--baseline R.json] [--expect-change part:NAME:volume]` | mesh health of `car_v3.forma` **read-only**, and that a change did something | `evidence/forma-check-car.json` |
| I4 | **raea** | `/workspace/tools/raea-dist/raea/bin/raea render edit.tsx -o DIR --w 540 --h 960 --fps 30 --frames N` | the film's pixels; the only truth about how `position`/`rotation` reach the screen | `out/eng/frame-*.png` |
| I5 | **glb read-back** | `kit/glbmesh.py` (`read`, `node_mats`, `acc`) via `python3` | part bboxes and lowest-vertex `y` **in the exported GLB** — the frame the render actually sees | `evidence/D2-car-bbox.txt`, `evidence/D3-cast-ground.txt` |
| I6 | **blocking trace** | `python3 kit/blocking_trace.py` | B5b (heading vs travel), C3/C6, seat side, door, per frame | `evidence/blocking-trace.json` |
| I7 | **the two gates** | `python3 kit/gate.py out/master.mp4 --json evidence/gate.json` · `python3 kit/anim_gate.py --json evidence/anim-gate.json` | 15/15 and 11/12 — the regression floor (§4) | `evidence/gate.txt`, `evidence/anim-gate.txt` |
| I8 | **ffprobe** | `ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0` | frame count / duration / 720×1280 / h264 / silent | `evidence/format.txt` |
| I9 | **review stills** | `ffmpeg -i out/master.mp4 -vf "select=eq(n\,F)" -frames:v 1` + matplotlib plan view | the picture the owner judges | `scratch/fix/*.png` |

**Exclusions — stated so nobody goes looking:**
- **No blender binary.** `blender-modeler` is a method; its Forma-native path is the only executable part.
- **`car.forma` is out of bounds** and is not opened. `car_v3.forma` is the **car session's** file: read
  it, run I3/I5 against its export — **do not edit it** (§5 decision 1).
- `kit/gate.py` thresholds are untouched. Frame-count-dependent rows are re-derived, not relaxed (§4).
- No new dependencies. `numpy`, `PIL`, `scipy`, `matplotlib` are already present.

---

## 1. REQUIREMENTS — one row per defect

| id | requirement | instrument | today (measured, §2) | PASS — a number or a frame fact |
|---|---|---|---|---|
| **D1** | **the walker faces his direction of travel.** The rig's forward is **−z** (`kit/cast_rig.py:24` `TOE_Z=-0.118`, `HEEL_Z=+0.075`), so a raea yaw θ points the body at bearing **−θ** | I6 B5b + I2 on 3 stills | `blocking.json` yaw == travel bearing **exactly (0.0°)** at f360/f400/f480, so the *number* is right; but drawn facing − travel = **−2θ**: **142.6°** at f360, **164.6°** at f440, **110.3°** at f520. He is moon-walking | **\|drawn facing − travel\| ≤ 12° on every walking frame**, and **no frame > 20°**; and glance on the mid-walk still answers "his **back** is to the camera" |
| **D2** | **the car faces the way it drives, and its near-side door is on the kerb side.** Nose leads (nose centre z toward travel); the door hardware sits on the **west/kerb** face, where the passenger now walks to | I5 on `media/car.glb`, I1, I3, I2 on a shot-1 and a shot-3 still | nose bbox centre z **+2.165**, tail **−2.260** — mirrored against `PLAN-shot4-dashcam.md:167` ("front is −z"). Drawn with `caryaw = π` on **all 1170 frames** while travelling south ⇒ **tail-first**. Door hardware exists only at local x **−0.965…−0.890**, which under `yaw = π` is world x **−2.37 = the EAST/road side** — the far side from the wall | exported **nose centre z < 0**, **tail centre z > 0**; **all door hardware world x < −3.30** (kerb side); `car_tyres` \|x\| ≤ **0.950**, whole width **1.960 ≤ 2.000**; and glance on the f900 still answers "we see the **back** of the car driving away" |
| **D3** | **no actor's mesh goes below the surface it stands on — all six actors.** `block_y − min_y(drawn glb) ≥ ground_top(x,y) − 0.002` | I5 on every drawn pose glb, `kit/street.py:438 ground_top`, I2 on f0 and f620 | every actor gets the same typed `z = 0.16`. Measured sunk depth: **rosa 0.137 m**, **lenny 0.118**, **wes 0.086**, **carl2 0.075**, **carl 0.040**, **rosa2 0.040**. `rosa`'s lowest vertex is **−0.1351**; the pavement is **0.162** | **all six** actors: no vertex more than **2 mm** below the local surface, on every frame drawn; glance on f0 and f620 finds **both shoes with ground below them** |

---

## 2. THE MEASUREMENT THAT PROVES EACH DEFECT EXISTS TODAY

Reproduce from `blocking.json` (mtime 10:43) and `media/car.glb` (mtime 10:43).

### 2.1 D1 — he walks backwards

The script's yaw **is** the travel bearing, exactly:

```
frame  travel bearing   man yaw   error
  360            71.3°     71.3°     0.0°
  400            71.3°     71.3°     0.0°
  480           114.8°    114.8°     0.0°
```

But the rig's forward is **−z** (`kit/cast_rig.py:24`). Under a raea Y rotation, local `(0,0,−1)` maps
to `(−sinθ, −cosθ)`, i.e. bearing **−θ**. So the drawn facing is the **negation** of the travel:

```
frame   yaw θ    drawn facing   travel bearing   error
  360    71.3°        −71.3°           71.3°     142.6°
  440    93.3°        −93.3°           71.3°     164.6°
  520    −4.5°          4.5°          114.8°     110.3°
```

**Fix:** `man yaw = −bearing` (the sign, in `kit/blocking.py`). Nothing else moves.

### 2.2 D2 — the car is backwards

```
part              z range (GLB, m)
car_bumper_nose   +2.015 … +2.315
car_grille        +2.095 … +2.270
car_taillights    −2.285 … −2.215
car_wing          −2.230 … −1.930
```

`car_v3.forma:13` documents the bake `rot(90,0,0) | rot(0,0,180)` ⇒ `(u,v,z) → (x=−u, y=z, z=v)` with
the loft running `−y (nose) → +y (tail)`. The **nose ends at +z**. Every frame uses `caryaw = π`
(`blocking.py`, shots 1/2/3) and travels **south**, so local `+z` → world `−z` = north, against the
motion. **Tail-first on all 1170 frames.**

**The door side.** `car_hinge` local x **−0.965…−0.890**, `car_swing` **−0.920…−0.890** — hardware on
**one side only**. Under `yaw = π` that is world x **−2.37**, i.e. **east = the road side**, while the
passenger now walks east from the **kerb/wall**. So the same edit has to move the door to the **west**
face.

**Why the naive fixes are refused (measured, car centre x −3.30, travel +z):**

| case | nose z | hinge world x | verdict |
|---|---|---|---|
| today: mesh as-is, `yaw = π` | −2.16 | −2.37 | **backwards**, door road side |
| placement `yaw = 0`, mesh as-is | +2.16 | −4.23 | nose OK, **door kerb side** — actually what he needs, **but see below** |
| remove the bake, `yaw = π` | +2.16 | −4.23 | nose OK, door kerb side |
| remove the bake, `yaw = 0` | −2.16 | −2.37 | **backwards** |

Row 2 looks like it solves both — and it is the **only fix this plan may land**, because it touches
only `blocking.json`'s `caryaw`. But it moves the whole car's facing 180°, which also moves the **seat**
(`SEAT_DX 0.73` → seat world x **−4.03**, inside the pavement) and the **driver** (`SEAT_DRIVER.x
0.34`). So if the worker takes row 2, `SEAT_DX` and `SEAT_DRIVER.x` must be re-derived and
`blocking_trace.py` D2 must print the walker at local x **±0.73 ± 0.05**. Rows 3 and 4 are the car
session's business (§5.1).

### 2.3 D3 — actors through the ground

Lowest vertex per drawn pose glb (I5), against the typed block height `0.160` and the pavement
`ground_top = 0.162`:

| actor | glb drawn | lowest vertex | lowest point in world | sunk below surface |
|---|---|---|---|---|
| rosa | `rosa_Idle0` | −0.1351 | 0.0249 | **0.137 m** |
| lenny | `lenny_Idle0` | −0.1157 | 0.0443 | **0.118 m** |
| wes | `wes_Idle0` | −0.0844 | 0.0756 | **0.086 m** |
| carl2 | `carl_Idle0` | −0.0727 | 0.0873 | **0.075 m** |
| carl | `carl_Walk*` | −0.0376 | 0.1224 | **0.040 m** |
| rosa2 | `rosa_Walk*` | −0.0376 | 0.1224 | **0.040 m** |

`ground_top(x,y)` returns **0.16** pavement, **0.17** kerb strip, **0.0** carriageway.
`blocking.CROWD` sets **every** actor's `z = 0.16` — one typed constant, never a ground sample.
Fix: `block_y = ground_top(x,y) − min_y(drawn pose glb)`, sampled **per pose** (`carl_Walk0` −0.0376 vs
`carl_Stand0` −0.0747 — they differ).

### 2.4 The walk is 12.4 m, starts inside a building, and doubles back

```
building face  FACADE_L = x −7.00
start          START_W  = x −9.20      <- 2.20 m INSIDE the wall
leg 1  f351–530  east along the pavement      8.13 m
turn   f530      direction reverses           114.8 deg IN ONE FRAME
leg 2  f530–620  back WEST to the car          4.29 m
total                                         12.42 m (40.8 ft)
walk time                                     6.83 s (205 frames)
```

`rosa` at `forma x −8.90` is also behind the facade, but `rosa` is **not** the walker — the walker is
`carl` (`blocking.json` `man[]`). Both facts matter: §3 step 1 re-derives the route from the street.

### 2.5 What changed while this was being measured — D4 (the wheels) is CLOSED

Re-measured on `media/car.glb` mtime **10:43**; the pre-fix numbers are discarded:

```
part          x range          width     was (DO NOT USE)
car_body      −0.950 … +0.950  1.900     1.900
car_tyres     −0.920 … +0.920  1.840     2.400
car_hubs      −0.935 … +0.935  1.870     2.430
whole car                      1.960     2.430
```

**Wheels now sit inside the body. D4 is fixed and is not in this plan.** Also: the old "width 1.900
PASS" measured `car_body` only — that is how a 2.43 m car passed a 1.90 m check. §4 R5 makes that
impossible to repeat.

---

## 3. WORK ORDER — each step ends in a number or an image

`cp out/master.mp4 out/master.prev.mp4` **before the first build** (§4 rule 1).

### Step 0 — load the skills (no output, but no shortcuts)
`make-the-film` → `vision-skills` (read `SKILL.md`, then use the `glance` CLI) → `forma-check` →
`blender-modeler` (**method only; no blender**) → `raea` (`SKILL.md` + `craft/checks`, `craft/rubric.md`).
Write one line in `evidence/WORKLOG-fix-shots.md` naming each skill and the one rule you are taking from it.

### Step 1 — establish the "before" evidence (no edits)
For each defect capture the pixel that proves it: f500 walk still, f900 car still, f0 + f620 ground
stills at 4×. Run `glance` on each and save `evidence/D1-glance.txt`, `evidence/D2-glance.txt`,
`evidence/D3-glance.txt`.
**Ends in:** six stills in `scratch/fix/` and three glance transcripts, **each stating the defect in words**.

### Step 2 — D2, the car (read the decision first: §5.1)
The fix lives in `blocking.json`'s `caryaw` **only** (this plan may not edit `car_v3.forma`):
`caryaw = 0` in shots 1/2/3 so the nose leads, **plus** `SEAT_DX` and `SEAT_DRIVER.x` re-derived so
the walker sits at world x **> −3.30** (kerb side) and the driver on the other seat. Re-run I5 on the
car to confirm the door hardware ends on the **kerb** face.
**Ends in:** `evidence/D2-car-bbox.txt` — nose centre z **< 0**, tail **> 0**, door hardware world x
**< −3.30** — and `blocking_trace.py` D2 printing the walker at local x **±0.73 ± 0.05**.
**If the car session re-exports before this step, use their GLB and re-verify the same four numbers.**

### Step 3 — D1, the facing (one sign)
`man yaw = −bearing` in `kit/blocking.py`. Do **not** touch `kit/animate.py`'s stride in this step.
**Ends in:** `blocking_trace.py` printing **max facing error ≤ 12°** over the whole walk, and glance on
the mid-walk still answering "back to the camera".

### Step 4 — the walk itself: 2.75 m, straight, from the wall
§5 decision 3, drawn in `scratch/plan/topdown_final.png`. Start at the wall (**x −6.65**, i.e. leaning
on the facade at −7.00) at about `forma y 71.0`; a **single straight leg east** to the kerb-side door
(**2.75 m**); no westward leg, no turn.
- drop `START_W`/`PATH` and author `PATH = [(−6.65, 71.00), (−4.25, 71.00)]` in forma coords;
- `WALK_T = 2.75 / 1.364 = 2.02 s` = **60 frames**;
- re-time shot 2: wait 0.7 + walk 2.02 + hand 0.35 + open 0.2 + sit 2.0 + shut 0.4 = **5.67 s =
  170 frames**; `SHOT_DEF = [(arrival,0,330,22.0), (walk,330,170,30.0), (departure,500,300,24.0)]`
  ⇒ **800 frames / 26.7 s**;
- `SH2_START = 330`, `SH3_START = 500`, `FRAMES = 800`;
- **`startblocking.json` re-derived**, `kit/street.py` ground sampled, no point behind `FACADE_L`.
**Ends in:** `blocking_trace.py` — path length **2.75 ± 0.05 m**, **total turning ≤ 12°** (monotone
bearing, no reversal), walk **60 ± 2 frames**; and `evidence/blocking.txt` re-traced.
**Then** update `PLAN-coupe-swap.md` R8's frame count to **800**, because `build.sh` asserts equality.

### Step 5 — D3, the six actors stand on the ground
Replace the typed `cz = 0.16` in `CROWD` with a per-actor, per-pose sample:
`block_y = ground_top(x,y) − min_y(media/cast/<glb>_<pose>.glb)`.
**Ends in:** `evidence/D3-cast-ground.txt` printing, for **all six**, `sunk ≤ +0.002 m` on every drawn
frame; and `scratch/fix/D3-after.png` (f0, f620 at 4×) where glance finds both shoes with ground below.

### Step 6 — the walker's own ground crossing
`man y` goes 0.16 → 0.08 → 0.0 across the kerb while `carl_Walk*` hangs **−0.0376** below its origin.
Apply the same rule: `man y = ground_top − min_y(drawn pose)`, per frame.
**Ends in:** max per-frame `|Δ(y − ground)|` **≤ 0.005 m** over the walk; and **B2 ≥ 0.000** (it is
**+0.0016** today — only 1.6 mm of headroom, see §4 R3).

### Step 7 — rebuild and measure
`bash build.sh`, then I7 twice, then I8.
**Ends in:** `evidence/gate.txt` **15/15**; `evidence/anim-gate.txt` **12/12 or 11/12 with C2 the only
red and no worse than −27.3 / −39.9 px**; `evidence/format.txt` **800 frames / 26.667 s / 720×1280 /
h264 / yuv420p / no audio**; `sha256sum` of 10 frames identical across two builds.

### Step 8 — the six deliverable stills
mid-walk from behind (facing proven), the car from behind while driving away (nose proven), a
background actor's feet on the pavement, the seated passenger, the wall-to-door walk from the side,
and the film's own opening frame.
**Ends in:** `scratch/fix/` holds all six, each with its glance answer saved beside it.

---

## 4. WHAT COULD REGRESS — and how each is re-checked

| # | at risk | why this fix could break it | re-check | must read |
|---|---|---|---|---|
| **R1** | **gate 15/15** | step 2 turns the car ⇒ `car_95pct_shot3`, `car_last_third_shot1`, `car_absent_first_10pct_shot1`, `driver_in_car_shot3` (skin inside the car box) all read the car's projected box; step 3 flips the walker ⇒ `subject_90pct_shot2`, `subject_travel_ge_12pct`; step 4 re-times the shots | `python3 kit/gate.py out/master.mp4 --json evidence/gate.json` after **every** step | **15/15**, check names unchanged |
| **R2** | **crowd rows** | step 5 lifts six figures by up to 0.137 m | same run, read `rows[].people` for all wide samples | **≥ 5 figures on ≥ 60 %** of wide frames, and near+mid+far all present |
| **R3** | **anim_gate 11/12** | step 6 changes `man y`; **B2 is +0.0016 m — 1.6 mm of headroom**. B1 0.0074, B3 1.361, B4 0.0441, B7 1.00 | `python3 kit/anim_gate.py --json evidence/anim-gate.json` | **B1 ≤ 0.0074**, **B2 ≥ 0.000**, **B3 1.25–1.45**, **B4 0.025–0.060**, **B7 1.00** |
| **R4** | **C2 (already red)** | steps 2 and 6 move both seated men; C2 is **−27.3 px (carl) / −39.9 px (driver)** today and is the **car session's** cabin to fix | same run | C2 may stay red; **its `min_gap_px` must not get worse than −27.3 / −39.9.** If it does, a man moved into the roof — stop |
| **R5** | **the wheels** (§2.5) | step 2 turns the car; a worker may "just re-mirror" the mesh | I5 on `media/car.glb` every build | `car_tyres` \|x\| ≤ **0.950**, `car_hubs` \|x\| ≤ **0.950**, whole width **≤ 2.000** |
| **R6** | **`car_v3.forma` and `car.forma` untouched** | step 2 tempts a mesh edit | mtime + `git status` | both files **unchanged** |
| **R7** | **format and build assert** | step 4 changes `FRAMES`; `build.sh` asserts `blocking.json frames == PLAN-coupe-swap.md R8` | build's own assert, then I8 | **800 frames, 26.667 ± 0.02 s**, 720×1280, h264, yuv420p, silent |
| **R8** | **the shot is still a shot** | dropping 12.3 s of film can leave shot 2 too thin to read, or cut the sit | `raea` skill `craft/checks` + `rea-video` on the master | shot 2 still contains **a full walk, a hand to the door, the open door, the sit and the close**; the film still reads as a GTA-era cutscene with no smeared frames |

**Stop rule:** a master that passes 15/15 is on disk at every checkpoint (`out/master.prev.mp4`); a step
that turns a gate row red is reverted, not argued with. A target is never quietly moved to fit a gain —
if a number here turns out to be wrong, it is amended **in this file, visibly, with the reason**.

---

## 5. OWNER DECISIONS (interview record, 2026-12-08 11:22–11:58 — constraints, not preferences)

| # | asked | decision | lands in |
|---|---|---|---|
| **1** | who edits `car_v3.forma` to fix the backwards car — this plan, or the car session? | **the car session.** This plan does **not** edit `car_v3.forma` or `car.forma`, and asks for no exception. | step 2, §5.1 |
| **2** | the sunken background men — all six, or only the one noticed? | **all six.** One rule applied to the whole roster; no special case for `rosa` | §1 D3, step 5 |
| **3** | the walk — leave the overshooting route, or shorten it? | **shorten it.** He is a **passenger** and gets into the **kerb-side door**, walking from where he **leans on the wall**, **5–6 ft** (measured: **2.75 m / 9.0 ft**; the extra 3 ft is the kerb strip and the pavement he stands back on) | step 4, `scratch/plan/topdown_final.png` |

### 5.1 D2 hand-off to the car session

D2 is fixed **twice over** here, and the worker must know which half is whose:

- **This plan may land** the `caryaw = 0` fix in `blocking.json` (step 2). It makes the nose lead
  **without touching the mesh**, and it is the only reason the walk works with the kerb-side door.
- **The car session owns** the mesh-side truth: that the nose is authored at −z (matching
  `PLAN-shot4-dashcam.md:167`) and that **door hardware exists on the kerb/west face**, since
  `car_hinge`/`car_swing` are currently modelled on one side only (local x −0.965…−0.890).

**Hand-off card** → `evidence/WORKLOG-fix-shots.md`, four numbers and one constraint:

1. exported nose bbox centre z **+2.165**, tail **−2.260** — mirrored against the shot-4 spec;
2. door hardware local x **−0.965…−0.890** (one side only); under the film's `yaw = π` that is world
   **x −2.37 = east/road** side;
3. the passenger now walks **east from the wall** to the **kerb (west)** door ⇒ the hardware must end
   at world **x < −3.30**, i.e. local x **positive**;
4. constraint: **do not** fix this by rotating the car — a 180° turn (in the mesh *or* in `caryaw`)
   moves the door **1.7 m** to the far side and moves both seats (`SEAT_DX` seat world x −2.57 → −4.03,
   inside the pavement). See §2.2's table.
5. acceptance this plan runs when a new `media/car.glb` lands: nose < 0, tail > 0, all door hardware
   world x < −3.30, `car_tyres` \|x\| ≤ 0.950, whole width ≤ 2.000, and the f900 still reading "back of
   the car, driving away".

### 5.2 Known open item, carried deliberately

The master's `anim_gate` is 11/12 with **C2 red** (`min_gap_px` −27.3 / −39.9). That is a **cabin
shape** defect in the car, not a pose, and it is the car session's. This plan reports it and does not
tune it. If the car session reshapes the cabin, step 7 re-reads C2 and the target moves to green — in
this file, with the reason.
