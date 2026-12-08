# SPEC & PLAN — the coupé interior

Status: **specification, not code.** Written from an interview, 2026-12-08 11:38 CST.
Nothing implemented. No tree copied. The target tree was read only.

- **§1 (requirements) is the source of truth**, each row carrying a number. §2 (work order) and
  §3 (verification) are derived from it. If implementation and spec disagree, the spec is amended
  first and the amendment recorded here — code is never the silent authority.
- Target tree: `/workspace/work/2026-12-06-gta-sa-corner/` — **read-only until §3 passes.**
- **Scope agreed: Gate A only.** The car becomes an interior you can see into. Shot 4 (the bonnet
  camera) is explicitly **deferred**; its numbers are recorded in §6 so the next session does not
  re-derive them, and nothing in this plan touches a film frame.
- This plan supersedes `PLAN-shot4-dashcam.md` **§2.4, §3 R3, §3 R4, §5 step 4** and its SUPERSEDED
  box. That file's §2.4 numbers were measured on the old sedan (`media/car.glb` sha `df72315d…`),
  which is not the film's car and which no longer exists in the tree as `car.forma`'s output.

---

## 0. Instruments — exact paths

Every number in this plan was produced by one of these. Any claim in a worker's report that is not
traceable to one of these is not a measurement.

### The tree

| path | what it is |
|---|---|
| `/workspace/work/2026-12-06-gta-sa-corner/` | the film tree. Root of everything below |
| `…/car_v3.forma` | **the car.** The only `.forma` this plan edits |
| `…/car.forma` | the OLD sedan. **Out of bounds.** `edit.tsx` still binds its material names |
| `…/blocking.json` | the shot table + per-frame car/camera. Owned by `kit/blocking.py` |
| `…/build.sh` | the chain: set → cast → forma → uvbake → raea → encode → gates |

### Geometry (Forma)

| path | what it answers |
|---|---|
| `/workspace/tools/forma/target/release/forma` | the engine. `forma eval --scene --out X.glb Y.forma` |
| `/workspace/tools/forma-check/forma_check.py` | **entry point for any car edit.** mesh health, watertightness, floating parts, silent no-op |
| `/workspace/tools/forma-check/forma_views.py` | 4-view review sheet, the no-Blender replacement for `render_views.py` |
| `/workspace/tools/forma-check/README.md` | spec keys, check codes, exit codes |

Exit codes, because the worker must branch on them: `0` clean, `1` tool/IO, `2` usage, `3` geometry
findings, `4` **expected change not detected**, `5` strict/invariant. `4` means the edit did nothing —
that is a failure, not a pass.

### The film's own instruments

| path | what it answers |
|---|---|
| `kit/gate.py` | the 15 delivered-film checks. `python3 kit/gate.py out/master.mp4 --json evidence/gate.json` |
| `kit/anim_gate.py` | 12 rig/animation checks, A1/B1–B7/C1–C3/C6. **C2 is the one this plan re-specs** |
| `kit/_coupe.py` | C2's in-shot half: `cabin_check`, crown vs projected roofline |
| `kit/blocking.py` | the shot table, `SHOT_DEF`, `FRAMES`, `SEAT_DX/SEAT_DZ`, `CAR_H/CAR_L/CAR_W` |
| `kit/cast_export.py` | `CLIPS`, `POSE_SPECS`, `ACTOR_BAKE`, G-CAST 5 checks. **The only cast exporter the build uses** |
| `kit/uvbake.py` | world-scale UVs + faceted normals. Must run after every car export |
| `kit/glbmesh.py` | triangle/vertex access on a `.glb`. How every in-mesh measurement is made |
| `kit/car_audit.py` | car landmark audit (bumper, grille, lights, wing) |
| `kit/measure.py`, `kit/seat_margin.py`, `kit/probe.py` | seat margin, per-part measurement, three-frame probe |
| `/workspace/tools/raea-dist/raea/bin/raea` | the renderer. `build.sh` line 19 |

### Eyes

| path | what it is |
|---|---|
| `/workspace/tools/agent-vision-toolkit/bin/glance` | `glance <img>` — describe / Q&A / OCR. Used for the reference and for acceptance frames |

**Known-bad, do not trust:** `kit/preview.py` for colour or brightness (flat ambient 0.86 — it
manufactured the false "white doll eyes" in an earlier pass). `src/scene.ts` as a source of truth for
anything — `FRAMES = 900` there is dead code, `edit.tsx` reads `blocking.json`.

### The reference

`/workspace/work/2026-12-06-gta-sa-corner/windshield_scene.jpg` — the owner's reference for **what
the cabin looks like**, provided 11:28. It is a **landscape** frame and it is **not** a framing
reference; the film is portrait and its framing is unchanged. Read from it: glass is essentially
clear, faces inside are at street brightness, and the black surround + dash + mirror are what make
the shot read as a car interior.

---

## 1. Requirements

Each is a property of the **delivered car** or of an **export**, and each is checkable without an
opinion. R1–R9 are the car. R10–R14 are what must not regress.

### The car's orientation

**R1 — The nose leads.**
After the flip, the car's nose is at car-local **−z** and its tail at **+z**. Verified twice, both
required:
- *geometry* — `car_bumper_nose` and `car_grille` occupy car-local z **< 0**, `car_bumper_tail`,
  `car_wing` and `car_taillights` occupy z **> 0**; body extent stays **±2.25 m**.
- *world* — at every frame, the nose's world position is **≥ 1.90 m ahead** of the car centre along
  the car's travel vector, and the tail's is behind it. Measured, not asserted.

*Today:* nose at local **z +2.315**, tail at −2.335, `blocking.json` yaw **π** on every frame, travel
**world +z**. Yaw π maps local +z → world −z, so the nose points opposite to travel. **The car drives
tail-first in all three shots.**

**R2 — The flip is one rotation, in the forma, and the consequences are re-derived, not hand-flipped.**
The change is the terminal rotation on the car's parts in `car_v3.forma` (today `rot(0, 0, 180)` on
several parts), so the nose lands at local −z. Then, **because a 180° flip mirrors both x and z**:
- the driver's seat moves from car-local x **+0.34** to **−0.34**, which is the **kerb side** —
  x −3.30 car centre against pavement at x −7.05 — and matches `PLAN-shot4-dashcam.md` §2.6's RHD
  finding (the driver's door is the kerb-side door);
- `SEAT_DX`, `SEAT_DZ` in `kit/blocking.py`, the `seat` block in `blocking.json`, the door hinge,
  and `CAR_H`/`CAR_L`/`CAR_W` are **re-measured from the flipped GLB**, never sign-flipped by hand.
*Acceptance* the seat/landmark table in §3 V1, plus R14.

### The cabin

**R3 — A sealed hollow cavity exists where there was none.**
A vertical ray through `car_body` at both seat stations returns **≥ 4 crossings**, i.e. at least one
hollow interval bounded by paint above and below. The open volume is **≥ 1.15 m tall** at the driver
station and **≥ 1.25 m** at the passenger station.
*Today:* exactly **2 crossings** at both stations (passenger 0.234→1.485, driver 0.277→1.455) — a
solid block, not a shell.

**R4 — Four apertures are cut, and each one actually reaches the interior.**
Windscreen, side glass L, side glass R, backlight. For each: a ray fired from outside along its
normal reaches the cavity **without hitting paint**. Tri zones as measured on the 45,308-tri body:
windscreen (z 0.30–0.80, y > 1.05) **935 tris**, side L (x > 0.60) **195**, side R (x < −0.60) **196**,
backlight (z −0.90…−0.50) **1,593** — **2,653 tris, 5.9 % of the body**. The roof panel (94 tris at
z −0.50…0.10, y > 1.43) is **kept**.
*Note:* these zone bounds were measured **before** the flip. Re-derive them in the flipped frame; the
counts should be identical or near-identical.

**R5 — The body is watertight after the carve, with an inner tub.**
A hole alone leaves the part non-watertight and `forma_check` says so. `forma_check.py` exits **0**
with **0 errors**, `WT=ok` on every part, no floaters, and the aperture rims are closed by the tub.
*Instrument* `forma_check.py --spec <spec> --json`; exit 4 on any edit that claims to change volume.
*Today:* `WT=ok` because the shell is **closed** — closing it is exactly what makes it solid.

**R6 — Both men are wholly contained in the car, in every seated frame.**
**This replaces `anim_gate` C2's verdict.** Every vertex of each seated occupant satisfies all of:
- **no vertex below the floor pan** (y ≥ the car's own underside, 0.125 m, except inside a footwell
  the tub genuinely provides);
- **no vertex outside the paint laterally** — not visible protruding through a body panel;
- **crown below the roof underside** at that station;
- **20 mm clearance** to the nearest shell surface, not zero.

Both men. All frames of shot 2's sit and all of shot 3.
*Today:* 94–95 % of each man's vertices are already **inside the paint solid**; the remaining 5–6 %
is their **feet and shins at y −0.06…0.30, poking out under the car** — and C2 calls it a pass
(`level1_world_pass: true`) because the sole sits at **−0.057 m**, 57 mm below the road. That false
pass is the defect this requirement exists to kill. Put the soles where they belong and Carl's crown
is **1.525 m** — 40 mm through the roof.

**R7 — A seated man fits, via the `Seat` pose only.**
The shortfall is closed in `CLIPS["Seat"]` / `POSE_SPECS["Seat"]` **only**:
driver must lose **30 mm**, Carl **60 mm** of soles-to-crown stack (driver stack 1.340 under a 1.455
roof; Carl 1.400 under 1.485; floor 0.125; 20 mm clearance).
Two halves, both in the `Seat` spec: **~10° of extra recline** and a **shallow footwell (~25 mm)** that
the tub already has to contain. `CLIPS["Drive"]` and the `Sit` clip used by shots 2–3 are **not
touched** — the Drive/Sit exports must stay byte-identical.
*Instrument* `kit/anim_gate.py` C1 (hip over soles, crown above hip) plus R6's containment.

**R8 — The interior is five pieces of dark furniture, ≤ 400 additional triangles.**
1. windscreen surround / A-pillars + roof edge — **comes from the carved aperture's own rim**, not new
   geometry;
2. dash top — one box, full cabin width, top at the beltline, 0.12 m deep;
3. rear-view mirror — hanging top-centre, small and legible;
4. seat backs — two boxes behind the shoulders;
5. wheel rim — 8-sided ring, 0.36 m diameter, driver only.
No door cards, no carpets, no headliner. Materials limited to names `edit.tsx` already binds:
`car_paint`, `metal_trim`. *Acceptance* the tri count from the GLB **and** that the dash edge, mirror
and wheel rim each resolve as a dark region in their declared x-ranges on a rendered frame.

**R9 — The glass is clear and the faces are lit like the street.**
`carglass` moves from `Blend: 0.42` to **`Blend: 0.10–0.14`** in `edit.tsx`'s `<StandardMaterial>` —
essentially specular only, so the reference's clear pane is reproduced and no veil sits over a face.
With a figure behind it, each face's mean luminance is **within 15 %** of the same face in open air
(same pose, same key), and its L p95−p05 is **≥ the frozen floor** measured on a delivered frame.
The old direction — "the cabin sits 1.5–2 stops under the street" — is **the opposite of the
reference** and is withdrawn.
*Why not leave 0.42:* it produces a veiled, moody interior; the reference has faces at street
brightness and lets the black surround do the work.

### What must not regress

**R10 — `kit/gate.py` stays 15/15** on `out/master.mp4` at **1170 frames / 39.000 s**, with its
`fmt_1170_30_h264_yuv420p_silent` check **unreinterpreted**. The car appears in all three shots, so
the flip and the carve are re-verified against every existing bucket.

**R11 — `kit/anim_gate.py` goes 11/12 → 12/12**, and the only change to it is C2's verdict (R6). C2
keeps its **level-1 world check** (crown ≤ roof underside — passes today, must keep passing) and
gains a **level-2 containment check**; the gate becomes **stricter**, not looser. Every other check
(A1, B1–B7, C1, C3, C6) is unchanged and green.

**R12 — `kit/cast_export.py` stays 5/5 (G-CAST)**, Carl ≤ **5,000 tris**, and the **Drive0..Drive2**
and **Sit0** exports are byte-identical to today's. The film builds from `kit/cast_export.py` now;
`scratch/cast_export_local.py` is gone (D8) and must not come back.

**R13 — Two builds are byte-identical.** The car is not regenerated non-deterministically. If
`media/car.glb` changes twice with no `car_v3.forma` change to explain it, **stop and report** — that
is a determinism break, not a car being edited.

**R14 — The car's dimensions are measured, never declared.** `CAR_H`, `CAR_L`, `CAR_W` in
`kit/blocking.py` and anything in `gate.py` that projects a car box equal the built `media/car.glb` to
**±1 mm on height, ±5 mm on length and width**. `PLAN-shot4-dashcam.md` §3 R11 found `CAR_H = 1.61`
against a 1.555 roof top on the old car; the same re-derivation applies after the flip.

---

## 2. Work order

One change → one probe → one measurement. If a step fails its check, revert it and record why; do not
carry a broken step forward. **`car_v3.forma` is edited by one worker only, sequentially — no parallel
delegates on it.**

**A0 — Baseline, before anything is touched.**
`forma_check.py car_v3.forma --json evidence/interior/car.baseline.json` (commit all `evidence/`
outputs), `kit/gate.py out/master.mp4 --json`, `kit/anim_gate.py --json`, `kit/cast_export.py`,
md5 of `media/car.glb`, `media/car_v3.glb`, `kit/cast_export.py`. Record §0's four key numbers —
body tri count, roof underside, both seat stations, both seated stacks — so a later claim can be
diffed. **No edit until this exists.**

**A1 — R1/R2, the flip.** One rotation change in `car_v3.forma`. `forma_check` with
`--expect-change part:car_body:bbox` (a flip that leaves the bbox alone is a no-op and fails exit 4).
Then re-measure the landmark table (nose/tail/grille/wing/taillights/side) and the seat stations, and
update `kit/blocking.py`'s seat offsets and `CAR_*` from the measured GLB — never by sign.
`forma_views.py` for the 4-view, and `glance` on it: *"which end of this car is the front?"*

**A2 — R3/R4/R5, the carve.** Cut the four apertures, build the inner tub, close the rims. Re-derive
the aperture zones in the flipped frame first. `forma_check.py` after **every** edit, exit 0 required.
Rays in §3 V1 prove the cavity is hollow and each aperture reaches it.

**A3 — R7, the `Seat` pose.** `kit/cast_export.py` only, `POSE_SPECS["Seat"]` only, ~10° recline plus a
~25 mm footwell. Prove the stack dropped by 30 mm (driver) / 60 mm (Carl). **Do not touch
`CLIPS["Drive"]` or `Sit`** — diff their exported GLBs against A0's md5s and show them unchanged.

**A4 — R8, the furniture.** Five pieces, ≤ 400 tris, into `car_v3.forma`. `forma_check` again. Re-run
`kit/uvbake.py`; the car must stay **one GLB** and keep its material names or `edit.tsx`'s
`CarBody()` breaks.

**A5 — R9, the glass and the light.** `carglass` to `Blend: 0.10–0.14` in `edit.tsx`. One probe frame
with a man behind it, at the real camera and the real key. Measure the two numbers in R9. If the faces
do not reach street brightness, the fix is the **ambient**, not the tint — the reference has no tint.

**A6 — R6/R11, the new C2.** Rewrite `kit/anim_gate.py` C2's level-2 to containment, using
`kit/_coupe.py`. Prove it **fails** on A0's baseline (it must, the feet are under the car) and
**passes** after A2–A3. A gate that cannot be shown red first has not been written.

**A7 — Full rebuild and all gates.** `build.sh` end to end. R10, R11, R12, R13, R14. Two builds, diffed.

**A8 — Delivery.** `out/master.mp4` at **1170 / 39.000 s**, silent; the 4-view sheet; one full delivered
frame through `glance`. Written report of what changed, what was measured, and anything the plan got
wrong.

**Stop after A1 if the flip cannot be made without regressing the car's landmark audit** — report, do
not iterate. Same after A2 twice, and after A3 twice (see §4).

---

## 3. Verification

**V1 — geometry, no pixels.** `forma_check.py` exit 0, plus a `glance`-re-readable 4-view.

| key | target |
|---|---|
| `nose_leads` | nose at car-local z < 0, ≥ 1.90 m ahead of centre along travel in world |
| `landmarks` | grille + headlights at the leading end, wing + taillights at the trailing end, measured from the GLB |
| `cavity` | ≥ 4 vertical crossings at both seat stations; open height ≥ 1.15 (driver) / 1.25 (passenger) |
| `apertures` | 4 zones, each ray reaches the cavity without paint, ≈ 2,653 tris cut, roof 94 tris kept |
| `watertight` | `WT=ok` every part, 0 floaters, rims closed by the tub |
| `containment` | every seated vertex inside the shell, 20 mm clearance, no foot below 0.125 outside a footwell |
| `stack` | driver ≤ 1.310, Carl ≤ 1.340 (soles→crown) |
| `furniture` | ≤ 400 tris, names in `{car_paint, metal_trim}` |
| `car_dimensions` | `CAR_H` ±1 mm, `CAR_L`/`CAR_W` ±5 mm vs the built GLB |

**V2 — the frame.** One rendered frame with both men seated, through the real camera:

| key | target |
|---|---|
| `faces_lit` | each face within 15 % of the same face outdoors; p95−p05 ≥ the frozen floor |
| `interior_reads` | dash edge, mirror and wheel rim each a dark region in their declared x-ranges |
| `glass_present` | measurable glint on the pane, and **no veil** on a face behind it |
| `no_black_quad` | 0 (existing check, must not regress) |

**V3** `kit/gate.py out/master.mp4` → **15/15**, 1170 frames, 39.000 s.
**V4** `kit/anim_gate.py` → **12/12**, C2's level-1 still green and level-2 new.
**V5** `kit/cast_export.py` → 5/5; Carl ≤ 5,000 tris; Drive/Sit GLBs byte-identical to A0.
**V6** Two builds byte-identical.
**V7** `glance` on one delivered frame: *"is this two men inside a car, or a car with shapes in it?"*

---

## 4. Stop conditions

Stop and report rather than iterate if:

- **The flip breaks the car's landmark audit** (`kit/car_audit.py`) or R1's world check after two
  attempts. That is a forma problem, and a hand-patched `blocking.json` would hide it.
- **The carve cannot be made watertight** after two attempts at the tub. `WT=ok` is not negotiable;
  an open shell is a broken car, and every projection in `gate.py` assumes a closed box.
- **The `Seat` pose tears the hip** on two attempts. The exporter uses rigid single-bone skinning
  precisely because a linear blend spikes a 10-ring limb; if the fold exposes that limit, it is a rig
  limit and belongs in a later rig pass. **Fallback, recorded as a lie if used:** seat pan dropped
  below the car's own underside. Never silently.
- **Containment needs more than 60 mm** of stack from Carl. That means the approach is wrong, not the
  numbers.
- **The build exceeds 15 min.**
- **`media/car.glb` changes twice with no `car_v3.forma` change** (R13).

---

## 5. Out of scope

- **Shot 4 — the bonnet camera. Deferred, deliberately** (owner, 11:35: "gate a"). No new shot, no
  `blocking.json` shot-table change, no runtime change, no camera work. §6 carries its numbers.
- **Raising the roof.** Shots 2–3 photograph that silhouette and it is green.
- **Shrinking the men.** Heights are fixed by `kit/cast.py`.
- **A modelled cabin beyond five silhouettes.** No door cards, carpets, headliner, seats with cushions.
- **Dialogue, mouth movement, visemes, a jaw bone.** Owner: "its own session."
- **Audio.** The master stays silent (`-an`).
- **Anything in `car.forma`.** Old sedan, out of bounds, still bound by `edit.tsx`'s material names.

---

## 6. Deferred: recorded so it is not re-derived

The numbers a later shot-4 session will need. **None of these is a requirement of this plan.**

- Current film: **3 shots, 1170 frames, 39.000 s** — arrival 330, walk 540 (from 330), departure 300
  (from 870). Shot 4 would append 240 frames → **1410 / 47.000 s**.
- `PLAN-shot4-dashcam.md` §2.9's "only 15.8 m of road left" is **wrong now**: the car runs world
  z −72.0 → −13.2 across shot 3 and `kit/street.py`'s road runs `Y0, Y1 = -46.0, 186.0`, so there is
  **~47 m of clear road** ahead. The stale fear is dead.
- `build.sh` asserts its rendered frame count against **`PLAN-coupe-swap.md`'s R8 row**, parsed with a
  regex. A runtime change requires amending **that** row, not just `blocking.py`. A missed assertion
  aborts the build after the render.
- Sightlines are already proven: from a bonnet lens at (0.15, 1.15, z 1.75), the sightlines to both
  heads cross the cowl plane at y **1.178** / **1.150**, inside the 1.043–1.49 aperture, at 1.757 m /
  1.601 m.
- C2's existing in-shot numbers, for the record: driver **−39.9 px**, Carl **−27.3 px** — crowns
  projecting above the roofline in shots 2–3 today. R6 replaces this verdict.
- `PLAN-shot4-dashcam.md`'s R2 (~234 px head) is **unchanged** by this plan and was not re-litigated.
  Its §2.8 framing table stands.
