# PLAN — character animation: the walk, the door, the driver

**Spec, then code.** Every requirement below has a number, a value measured today, a target and the
name of the instrument that decides it. A requirement without all four is not in this plan. Steps
are implemented *against* the requirements, never the other way round: if a number turns out to be
wrong, it is amended here, visibly, with the reason — a target is never quietly moved to fit a gain.

Status: **approved (owner interview 2026-12-07, 17:04–19:03), not started.**
Target tree: `/workspace/work/2026-12-06-gta-sa-corner/` (live tree, 15/15 gates, master 16:39).

**Hard ownership boundary (owner, 19:03):** the exporter fix lands **in `kit/`** and this plan
**never edits `car.sculta`** — the **car session** owns it and builds the door together with the
coupe. This plan owns **the exporter and the rig**. C2, C4 and C5 are therefore *split*; §4 is the
hand-off card.

---

## 0. Skills to load before starting (each one, once, in this order)

| when | skill | what it is for here |
|---|---|---|
| first | `make-the-film` | the working method: proof your biggest doubt (§2) before building, keep a workprint, look → name → change, deliver what you saw |
| before reading the car's exported door | `sculta` | only to **read** what the car session produced (`media/car.glb` parts, hinge, roof height). `car.sculta` itself is the car session's file and is not opened for editing |
| before re-springing anything | `gta-sa-film` | the era's spring and settle constants for a PS2 walk cycle, so the clip timing is inherited, not invented |
| when a frame needs a verdict | `watch-skill` | look at the rendered clip and answer "does he plant his feet" from the footage, not from the numbers alone |
| last, on the delivered file | `rea-video` | check the master reads as a GTA-era cutscene and that no frame was AI-smoothed or altered |

`raea`'s own guides are read on demand, one at a time: `raea guide motion/animating`,
`raea guide motion/3d`, and `/workspace/tools/raea-dist/raea/share/raea/skills/raea/3d/animation.md`.

## 1. One-shot rules

This plan is executed **once, end to end, with no questions back.** On ambiguity take the first
listed option. Three rules bind every step:

1. **Prove before proceeding.** Each step ends with a still in `scratch/fix/` and the number its
   instrument prints. A step whose proof is missing is not done.
2. **Never leave the tree worse.** `cp out/master.mp4 out/master.prev.mp4` before the first build.
   At every checkpoint there is a master on disk that passes 15/15.
3. **Stop the chain on red.** `kit/anim_gate.py` (§3) is added to `build.sh` so a failed requirement
   stops the build and the previous master stays.

## 2. Owner decisions (the interview record — these are constraints, not preferences)

| # | decision | value |
|---|---|---|
| D1 | the walk gets room | shot 2 **longer** |
| D2 | who is in the film | **two men**: one walks to the car and gets into the **passenger** seat; a **driver is already in the driver's seat**; both drive off |
| D3 | getting in | **a real door** that opens and closes |
| D4 | walk style | **halfway** — swagger in shoulders and hips, nothing in the face |
| D5 | length | longer than 30 s is fine (~34 s) |
| D6 | fitting the cab | **C — both**: roof +6 cm, both men seated 5 cm lower |
| D7 | smooth motion | fix the exporter so raea plays the clip; baked poses are the fallback only (§8) |
| D8 | where the fix lives | the real `kit/cast_export.py`; `scratch/cast_export_local.py` deleted |
| D9 | how far | correct first, then one polish pass, gated by the same instruments |
| D10 | who edits the car | **the car session** owns `car.sculta` and builds the door together with the coupe. **This plan owns the exporter and the rig** and never edits `car.sculta`. Exporter/rig work lands in `kit/` |

## 3. Requirements

Format: **ID — requirement — instrument — today — target.**
"Today" values were measured on `out/master.mp4` (900 frames, 16:39) unless stated.

### Group A — playback (the engine must actually animate)

| ID | requirement | instrument | today | target |
|---|---|---|---|---|
| **A1** | raea plays the exported clip | render 40 frames of `carl.glb` with `animation="Walk"`; mean \|Δ\| between frame 0 and frame *n* | **0.000 on all 39 pairs** (frozen) | ≥ 0.5/255 mean on every pair ≥ 3 frames apart |
| **A2** | the skeleton survives the loader | `struct` dump: node with `mesh` must have no `children`; joints present as scene roots | mesh node owns all 20 joints → Bevy drops the skeleton; skeleton moved to scene roots → animates | mesh node `children == []`, `scenes[0].nodes` contains the mesh node and the root joint |
| **A3** | no leg tearing | mid-cycle still at 3× | spikes between thigh and shin (`/workspace/tmp/animport/fixstrip.png`) | no isolated triangles outside the body silhouette; `interpen.py`-style check returns 0 |
| **A4** | the bake is gone | `ls media/cast/*_Walk*.glb` | 5 actors × 4 walk meshes + 5 idle meshes | 0 files; every actor drawn through `animation="..."` |

Correction on record: an earlier claim in this session that "all inverse bind matrices are identity"
was **wrong** (read transposed). They are correct. The owner's independent check agrees.

### Group B — the walk

| ID | requirement | instrument | today | target |
|---|---|---|---|---|
| **B1** | feet plant: a sole does not slide during stance | `kit/anim_gate.py` V1: world travel of each sole in stance keys, forward motion removed | **≈ 0.6 m slide** per cycle | ≤ 0.02 m |
| **B2** | soles never go through the pavement | V2: lowest skinned vertex y per walk frame | **−0.005 m** | ≥ −0.002 m |
| **B3** | he walks, he does not shuffle | speed = path length ÷ walk time | **0.87 m/s** (stride 1.04 m/cycle) | **1.25–1.45 m/s** |
| **B4** | the body has weight | V3: hip-height range over one cycle | **0.000 m** (hips held at 0.920 in every key) | 0.025–0.060 m |
| **B5** | he faces where he walks | V4: heading vs path tangent | frozen at 90°, path tangent swings 30°→84° | ≤ 12° every frame |
| **B6** | the walk has the owner's swagger | hip roll (±), chest counter-roll, arm swing (°) | hips 0°, arms ±18°, chest 1–3° | hips 3–6°, chest counter 2–4°, arms ±20–26° |
| **B7** | a foot is on the ground, always | V1b: ≥ 1 sole within 2 cm of ground in ≥ 95 % of walk frames | not measured today | ≥ 95 % |

### Group C — getting in and sitting

| ID | requirement | instrument | today | target |
|---|---|---|---|---|
| **C1** | the driver is seated, not a standing man | glTF bbox of the seated actor's baked pose: hip-joint height and crown above it; `kit/seat_margin.py` reads both | hips at **0.92 m** (the rig's rest pose), figure 1.81 m tall | **the seat height is the rig's, not a pan's**: measured on `cast_rig`, the seated body puts the hip joint **0.51 m above its shoe treads** (0.45 to the rig's foot joint) and the crown **0.892 m above the hip** (1.82 m man; 0.833 for the stockier driver). The car has **no interior** — the owner ruled "i think silhouettes only" (`_87`, 17:38, confirmed 18:05; PLAN-hero-coupe §0) — so there is **no floor pan, no seat, no dashboard, no wheel** to seat him on, and no 0.69 m reference exists or will. The figure is placed on the car's own ground line and the two numbers above are what `seat_margin` must keep honest. A hip forced onto a pan figure (0.44 m) is *wrong by construction*: it puts his hip 0.25 m below his kneecaps — **rig, this plan** |
| **C2** | no head above the roofline, in shot | V5 (in-shot): the seated crown's screen y against the car's roof part silhouette, on the delivered camera at 720×1280, shots 2 and 3 — `kit/_coupe.py` `cabin_check`, narrowed to the roof part's underside | **+0.11 m above** (measured as a world height against a bounding box, which is not what the audience sees) | **no crown pixel breaks the car's roofline on any sampled frame** (fails when the crown projects above the roof polyline drawn by the camera at 720 px; the check reports the pixel gap). The cabin is silhouette only: there is no ceiling to compare a world height against, and `car_glb.hi[1]` is the whole car's bounding box (wing included), not the roof. **This plan** owns the in-shot check; the car session owns the shape it is drawn against. **Roof re-specified 02:00:** PLAN-hero-coupe §4.1 was re-derived from the measured seated crown (**1.342 m**, not the 1.115 it stated) — roof top is now **1.40**, underside **1.35**, which clears the crown by **7.9 mm**. Do not fail C2 against the withdrawn 0.72/0.771. |
| **C3** | one person per seat | V6: count of figures inside the car volume per frame | **2 for ~24 frames** (walker lerps into the seat while the driver is drawn) | ≤ 1 per seat at all times; the walker disappears at the frame he sits — **this plan** |
| **C4** | a door exists and opens | V7: door part present; angle | no door at all | 0° closed, **70–85°** open; closed in shot 1 — **car session builds it, this plan reads its angle** |
| **C5** | he does not pass through metal | V7b: door angle ≥ 60° on every frame his body crosses the sill | n/a today | holds on ≥ 95 % of those frames — **this plan** (timed to the car session's hinge) |
| **C6** | the two men stay two men | cast roster in `blocking.json` | walker `carl`, sitter `driver` | `carl` walks → passenger; `driver` seated whole film, never the walker |

### Group D — film-level

| ID | requirement | instrument | today | target |
|---|---|---|---|---|
| **D1** | the walk has time to happen | route length ÷ speed | 3.7 m in 4.3 s | ≥ **5.2 m at ≥ 1.25 m/s** ≈ ≥ 4.2 s of walking, plus 0.9 s stop, 1.2 s door, 1.6 s in, 0.8 s settle |
| **D2** | the film is longer, and says so | `ffprobe` | 900 frames / 30.000 s | ~1 020 frames / **34.0 s** (± 0.5 s) 720×1280, 30 fps, silent, h264 (I1 of the corner spec) |
| **D3** | nothing that passed regresses | `kit/gate.py` | **15/15** | **15/15** on the new length; thresholds untouched (sample frames move with the length — re-check each target before the first green build) |
| **D4** | the film is still a GTA-era cutscene | `rea-video` on the master | — | same look, same grade; no smooth/film/interpolated frames; character motion only from the new clips |
| **D5** | the tree still rebuilds in one command, under 15 min | `build.sh` twice; sha256 of 10 frames | passes | passes |

## 4. Ownership — who lands what (owner, 19:03)

Two sessions, one boundary. **`car.sculta` is the car session's file and is never opened by this
plan.** Everything this plan lands lives in `kit/` (plus the composition's references to it).

| owner | file | what they land |
|---|---|---|
| **this plan (exporter + rig)** | `kit/cast_export.py` | skeleton beside the mesh (A2), drop `export_poses`/`POSE_SPECS` (A4), `CLIPS["Walk"]` (B1–B7), `CLIPS["Sit"]` + `Drive` (C1) |
| **this plan** | `kit/cast.py` | `weights()` — rigid per bone, narrow band at joints (A3) |
| **this plan** | `kit/anim_gate.py` (**new**) | A1, B1–B7, C1, C2, C3, C5, C6 |
| **this plan** | `build.sh` | step 3 → `kit/cast_export.py`; `anim_gate.py` after `gate.py`; frame count |
| **this plan** | `blocking.py`, `edit.tsx`, `src/scene.ts` | re-time (D1, D2), heading (B5), cast roster (C6), walker removed at the sit (C3), `animation=` instead of baked mesh names; **reads** `door_open[f]` — it does not author the door |
| **car session** | `car.sculta` | **the coupe and its door** (`car_door_psg`, passenger side, hinged at the front edge, open 70–85°); roof height as it decides; `--scene` export so both parts survive |
| **car session** | the car's placement/hinge arithmetic | the hinge origin the door rotates about, published as numbers |

**Hand-off (this plan to the car session):** the animation worker needs three numbers and nothing
else — the **door hinge position** (raea x, y, z), the **door width** it occludes, and the
**passenger sill** height he must step over. It reads them from `blocking.json` (`door` block) and a
`door_open[f]` curve that this plan writes. If the car session publishes different numbers than the
targets in C2/C4/C5, **the car session's numbers win** and those targets are amended here with the
reason, visibly.

If the door is not in `car.sculta` by the time this plan reaches Step 5, this plan **still ships**:
the walker is removed at the sit (C3 holds), C4 and C5 are reported **blocked on the car session**
in `evidence/WORKLOG-animation.md`, and no door is faked.

`src/scene.ts` is dead config for shots and blocking (it says 330/300/270; the build renders
330/330/240 from `blocking.py`). Update it to agree, but change `blocking.py` first.

## 5. Order of work

### Step 1 — build the instrument first (`kit/anim_gate.py`, new)
V1–V7 from §3, plus A1's playback check. **Show every one red on `out/master.prev.mp4`** and save
`evidence/anim-gate-before.txt`. This file is the proof the checks are real. Then wire it into
`build.sh` after `gate.py`.

### Step 2 — exporter, to A1–A4
Skeleton beside the mesh; weights re-based; the bake deleted; `build.sh` calls the real exporter;
`scratch/cast_export_local.py` deleted. Proof: 40-frame loop of `carl.glb`, every pair differs, no
spikes, `cast_v2_measure.py` still 10/10 (the face keys must not regress).

### Step 3 — the clips, to B1–B7 and C1
`Walk`: stride **1.50 m**, cycle **1.11 s** (32 frames) at 1.35 m/s; 8 keys — contact, down, passing,
up, contact, down, passing, up; hip bob 0.045; hip roll 4.5°, chest −3°; arm 22°; every stance key
has its planted foot's world position held.
`Sit`: hips 0.44 m, thighs horizontal, shins down, feet on the pan — the C1 fix.
`Drive`: `Sit` + hands on the wheel at the column (z 0.80, y 0.86) + one breathing key.
Proof: strip of 8 poses at 3×, plus `anim_gate` V1–V4 green on full length.

### Step 4 — take the car session's numbers (C2, C4, C5) — **do not open `car.sculta`**
Read the hinge position, door width and sill height the car session publishes (or the door part's
bounds from the exported `media/car.glb`). Write them into `blocking.json`'s `door` block and
`door_open[f]`; place both men against them; export the door's own piece from `car.sculta`'s output
if it exists (`car.glb` carries `car_door_psg` as a named part — pick it out of the GLB in
`edit.tsx`, the car file itself is not edited).
Proof: the cab render with both men fully inside and the door at 0° and its open angle. If the door
part does not exist yet, record C4/C5 as blocked and move on.

### Step 5 — blocking, to C3, C6, D1, D2
`SHOT_DEF` = **330 / 390 / 300** = 1 020 frames = 34.0 s. Route re-measured to ≥ 5.2 m; heading =
path tangent (the `Turn` clip covers the corner); stop at the passenger door; the door opens during
the stop and closes as the car pulls away; the walker is removed at the sit; the driver never moves.
Proof: `blocking.txt` traces for the walker, the door angle and the driver.

### Step 6 — polish (owner's "correct, then polish"), one still per item
Hand **on** the handle for 6 frames; 4 frames of settle weight when he lands; 2° head turn from the
driver toward the passenger in shot 3; arm swing checked at film size (the hand is ~7 px wide —
exaggerate only what reads).

### Step 7 — build, measure, deliver
`build.sh` end to end, twice (D5). `gate.py` 15/15, `anim_gate.py` all green, `ffprobe` 34.0 s,
`rea-video` pass (D4), six stills in `scratch/fix/`.

## 6. Files touched

`kit/anim_gate.py` (new) · `kit/cast_export.py` · `kit/cast.py` · `kit/blocking.py` ·
`edit.tsx` · `build.sh` · `src/scene.ts` (agree with blocking) · `scratch/cast_export_local.py`
(deleted) · `media/cast/*_Walk*.glb`, `*_Idle0.glb` (deleted).

**Never opened by this plan: `car.sculta`.** It belongs to the car session.
Untouched: `kit/street.py`, `kit/textures.py`, `kit/uvbake.py`, `kit/glb.py`, `kit/gate.py`
thresholds, `src/grade.py`, `src/metrics.py`, `media/set.glb`, `media/tex/*`.

## 7. Gotchas

- `staticFile()` resolves **beside `edit.tsx`**; models are `staticFile("cast/carl.glb")`. Probe
  renders need a folder with `media/` beside them — `/workspace/tmp/animport/` is a working harness.
- `raea render --frame 0` with only a `time=` prop snapshots **one** pose. Playback is tested with a
  sequence (`--frames N`) where `time` is driven by `useCurrentFrame()`.
- `editing scene.ts` alone changes nothing; `blocking.json` is what renders.
- Joint index 0 is `root`; `skins[0].joints` and each vertex's `JOINTS_0` must agree after any
  re-indexing.
- At 1 020 frames `gate.py`'s sample rows land on different shots. Re-check each target against the
  new boundaries before the first green build.

## 8. Fallback (only if Step 2 fails A1 after two attempts)

Bake **one pose per film frame** from the *fixed* skeleton (32 per cycle) and step the film through
them. A1 is then met by construction; A2–B7 are unchanged and every other requirement stands. Record
which path was taken in `evidence/anim-gate-after.txt`.

## 9. Definition of done

1. `evidence/anim-gate-before.txt` — A1, B1–B7, C1–C5 **red** on the old master.
2. `evidence/anim-gate-after.txt` — A1–A4, B1–B7, C1–C6 **green** on the new one.
3. `evidence/gate.txt` — **15/15**.
4. `out/master.mp4` — **1 020 frames, 34.0 s**, 720×1280, 30 fps, silent, h264.
5. Six stills: mid-stride (both feet on the ground), door open at the passenger side, hand on the
   handle, seated with the crown below the roof, the driver from the film's camera, the car leaving
   with two men inside.
6. `evidence/WORKLOG-animation.md` — what was done, what was measured, what was **not** achieved and
   why, in that order, the shape of the tree's existing `TRACE.md`.
