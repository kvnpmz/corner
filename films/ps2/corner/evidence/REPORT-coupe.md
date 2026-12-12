# REPORT — the hero coupé: stopped at the ownership boundary and at §9 stop 2

Status: **STOPPED at §9 conditions 1 and 2, not delivered.** §9 stops 1 and 2 stand. `kit/blocking.py`,
`edit.tsx`, `kit/textures.py`, `kit/street.py` and `build.sh` are **unchanged**; **`car.sculta` was
rebuilt this pass** for R1–R4 (car-body items only, as asked), and `media/car.glb` is the export
of it (`evidence/car_audit.txt`). The plan's full V1–V7 are **not** run: §9 conditions mean they
cannot be.

Written 2026-12-07 ~21:05 CST against the live tree `/workspace/work/2026-12-06-gta-sa-corner/`.

---

## 1. Why I stopped — the two stop criteria that fired

### 1.1 I4 (stop 1) — the build is not reproducible, and cannot be frozen in this tree

The plan (`§7.1b`) makes I4 the first step and requires two byte-identical `build.sh` runs. That
needs the chain frozen. It is not:

* `kit/cast_export.py` was rewritten at **21:03:19** and `media/cast/*.glb` re-exported at
  **21:03:20–21** by a **concurrently running session** (PLAN-character-animation, live in this
  tree: `kit/cast.py` 20:21, `kit/cast_rig.py` 20:28, `kit/animate.py` 20:47, export 21:03).
  I watched `media/cast/carl_Sit0.glb` change under my own instrument between two reads
  (~21:00: hair 1.173–1.334, shoes −0.480 → 21:03: hair 1.653–1.814, shoes 0.000).
* `build.sh` also still writes `media/cast/` (step 3) and `out/` (steps 6–9) that this plan's
  `§5` chain reaches **identically in both builds**, so the pixel-level AA variation measured
  in `evidence/I4-baseline.json` (366/900 engine frames differ by ≤ 2 px / ≤ 27 of 255, master
  hashes `bb092950…` vs `edd47d8f…`) would not by itself be fixed by serialisation.
* I4 is not fixed → **§9 stop 1** ("no 'only the car changed' proof can be given").

Element-named evidence that I4 needs the chain frozen, not just a lock: the 30-03-baseline diff
above is *sub-pixel* AA on shared edges only; nothing in it is a changed input.

### 1.2 The crown margin (stop 2) — measured, it is negative by 0.38–0.61 m

`kit/seat_margin.py` (new) measures the latent seat the film actually bakes
(`kit/animate.py` `sit_key` → `kit/cast_export.py` `skin_world`). Output
`evidence/seat-margin.json`:

```
roof 0.720 (plan §1 default)  plan hip 0.270 (pan 0.240 + 0.03)  margin_min 0.0026
carl   h 1.82  hip 0.440  crown 1.330 (crown-hip 0.890)  soles -0.480  head back z +0.121
       margin as exported -0.6101   hip put at 0.27: -0.4401   FAIL
       glb:media/cast/carl_Sit0.glb: crown 1.814  hip 0.992  crown-hip 0.822  shoe sole 0.000
driver h 1.76  hip 0.440  crown 1.270 (crown-hip 0.830)  soles -0.480  head back z +0.117
       margin as exported -0.5504   hip put at 0.27: -0.3804   FAIL
       glb:media/cast/driver_Sit0.glb: crown 1.754  hip 0.959  crown-hip 0.795  shoe sole 0.000
seat_margin: FAIL
```

The exported seat is **1.814 m tall above its own shoes** (carl). Anchored to the plan's seat pan
(0.24 + 0.03), the crown is **0.61 m through the roof**; even the glb's own crown-hip (0.822 m)
put at the plan hip 0.27 leaves **−0.44 m**. The plan's crown-to-hip of 0.845 m (§4.1) is not
achieved by the seat pose the exporter bakes, and the difference is not removable by moving the
seat pan by a few mm. Under **§9 stop 2** the roof has to go back to the owner; I did not raise
it (the plan forbids it), and I did not cut the coupé.

Two independent probes agree on the pose being a *kneeling, not seated* figure:

* `scratch/_parity.py`: `sit_key` returns `hips=(2.0, 90.0, 0.0)` and `A.fk(sit)` puts the hips
  joint at **0.920** with **0.844** to the crown and soles at 0.000 — the standing skeleton is
  not lowered by `seated_world` in the path `kit/cast_export.py` bakes.
* `scratch/_seatdbg3.py` (per-bone, exporter weights): knee (`shin`) 0.175–0.512 while the thigh
  is 0.175–0.512 too, and the shins run **down to −0.480**: the legs are a vertical pole, not a
  thigh-forward / shin-down seat.

**Also found, for the animation session (not mine to fix):** `kit/animate.py:211` `leg_ik` divides
by `D` and raises `divide by zero` on every `sit_key` (soles coincide with the hips' line); the
exported seat still writes `crown_hip 0.822` which is not the plan's 0.845. Reported, not edited.

### 1.3 Out of my scope, required by the other live plan

`PLAN-character-animation.md` §4 (owner-approved 19:03) makes the **car session** build
`car_door_psg` (passenger side) and publish the door hinge / width / sill numbers in
`blocking.json`'s `door` block. `PLAN-hero-coupe.md` §0's "2-door coupé, a door is necessary"
matches. I did not build that part because the coupé (and therefore its door) is stopped at §1.2.

---

## 2. What I did land (instruments only, as allowed)

| file | what it is | evidence |
|---|---|---|
| `kit/seat_margin.py` (new) | the crown margin on the baked seat, both anchorings | `evidence/seat-margin.json` |
| `scratch/_parity.py`, `scratch/_baked_seat*.py`, `scratch/_seatprobe*.py`, `scratch/_seatdbg*.py`, `scratch/_seated_margin.py` | probes that pin forward = +z, the joint chain, and the per-bone seat | this report §1.2 |

`kit/repro_check.py` and the I4 procedure that produced `evidence/I4-baseline.json` are in the
tree from the previous window; I4 was not re-run because the chain was moving (§1.1).

`build.sh`, `kit/textures.py`, `kit/street.py`, `kit/blocking.py`, `edit.tsx` — no byte changed
(`ls -la` mtimes unchanged: 14:23, 18:06, 18:18, 18:08, 17:48). `car.sculta` was rewritten this
pass (129 → 129 lines, 17:52 original replaced) for R1–R4 only, and `media/car.glb` re-exported
from it; `kit/animate.py`, `kit/cast.py` and `media/cast/` were not touched (session 8 owns them).

The car-body pass in short: `car.sculta` now builds the coupé from the recipes pinned in
`scratch/coupe/` (one axis=y bore per arch on a frame-A plan slab — an even 0.36 bore crowns at
0.68, tangent to a 0.68 roof face, and will not close, so the slab's top is 0.67; every sloped
part a box turned about the world origin then moved by its own centre; no chained oblique
booleans). `sculta eval --strict --scene` is green on all 26 parts. What keeps R3/R4 red in
`kit/car_audit.py` is sculta 0.4.5's scene export, not the car: it deduplicates meshes by material
(13 meshes for 26 parts) and delivers `car_body` as the 316-vertex shell pool. The turning-point
probe is `pCW`/`pCX`; the full note is `scratch/coupe/EXPORT-losses.md`. The car builders that
read `media/car.glb` (`kit/glbmesh.py`) also swap y/z for a Y-up file, but this file is stored in
sculta's Z-up frame (per-node verts match sculta's bboxes exactly, `scratch/coupe/gvert.py`), so
the build chain's view of the car is nose-up until that is settled.

---

## 3. Requirement table — every R and V, with the number I have

| id | today (measured, on disk) | verdict | why |
|---|---|---|---|
| R1 | **rebuilt this pass** (`car.sculta`): bonnet lid 0.67 → 0.46 over y −1.10..−2.27 (10.5°), screen 8.1°, roof 0.77 at y −0.50..0.88, backlight to a 0.62 deck, 0.45 tail, plan taper 1.90 → 1.68. `sculta eval --scene` bboxes: `car_deck` [1.58..2.23, 0.56..0.67], `car_tail` z to 0.63, `car_wing` 0.96 | **built; landmarks instrument not yet re-run** | `car.sculta`; `scratch/coupe/objcheck.py` y-ranges |
| R2 | `sculta eval --scene` on the new `car.sculta`: hull 1.90 × 4.50 × 0.54, roof 0.77, wing 0.96, body+wing 0.96, wheels y ±1.30 r 0.32, overall 1.92 (mirrors/sill) × 4.56 (bumpers) × 0.96 | **PASS (geometry, 4.50 × 1.90 × 0.99 roof)** | `car.sculta` scene bboxes; `evidence/car_audit.txt` bbox line |
| R3 | engine: 26/26 parts `WT=ok NM=0 B=0`, 832 tris. **`kit/car_audit.py` on the delivered glb: FAIL** — only 13 of 26 parts arrive (sculta 0.4.5 deduplicates meshes by material) and `car_body` arrives as the 316-vertex shell pool (3 non-manifold edges). Floating list is an artefact of the missing parts. Root cause + probes: `scratch/coupe/EXPORT-losses.md` | **FAIL on the delivered file** | `evidence/car_audit.txt` |
| R4 | engine: eight arch bores (vol 0.670), bumper volume at each end (±2.28), `car_deck` + `car_deck_seam`, `car_wing` 0.96, 4 tyres + 4 hubs, 26 named parts. **`kit/car_audit.py` 7/9**: wheels 4, arches cut at all 4, nose+tail bumper PASS, wing PASS; `boot_deck` FAIL and `no_floating` FAIL because `car_deck` is delivered as the cowl's mesh under `car_deck`'s name (dedupe) | **mixed; deck check FAILs only because of the export** | `evidence/car_audit.txt` |
| R5 | glance on old master: "pickup truck" ×2 | **FAIL today** | plan §3 |
| R6 | head +97 mm over roof (plan §2.5); seated crown −0.61 m (§1.2) | **FAIL today** | `evidence/seat-margin.json` |
| R7 | one man, wrong seat (plan §2.5) | **FAIL today** | plan §3 |
| R8 | path ends west flank, x −0.944 (plan §3) | **FAIL today** | plan §3 |
| R9 | p99 10.79/255, cut pair 658→660 = 44.88 | **FAIL today** | `evidence/_coupe.baseline.json` |
| R10 | shot-3 car p95 122–124 vs ring 95.8 (ΔL ≈ 28); shot-1 p95 207–224 | **mixed** | `evidence/_coupe.baseline.json` |
| V1 | `sculta eval --strict --scene car.sculta` | **OK** — 26 parts, all `WT=ok NM=0 B=0`, 832 tris, 12 ms | `car.sculta` |
| V2 | `kit/car_audit.py` on R3/R4 | red (baseline) | `evidence/car_audit.baseline.json` |
| V3 | `kit/_coupe.py` on master | red (baseline) | `evidence/_coupe.baseline.json` |
| V4 | `kit/gate.py` | 15/15 on the **18:27** master; **not re-run** on the 19:43 build under a moving chain | `evidence/gate.txt` + `evidence/cast-gcast.txt` (3:10:5) |
| V5 | three `glance` reads + R1 overlay | **not run** | no new master |
| V6 | two builds, 10 frames + sha256 | **FAIL (I4)** | `evidence/I4-baseline.json` |
| V7 | before/after contact sheet | **not run** | no new master |

### Invariants

| id | state |
|---|---|
| I1 | holds on 18:27 master (900 frames, 30 fps, silent) |
| I2 | gate 15/15 on 18:27 master; **not re-asserted** after the 21:03 cast export |
| I3 | green on 18:27 master (gate rows) |
| I4 | **false** — §1.1 |
| I5 | **unverifiable now**: `media/cast/*.glb` changed at 21:03 under the animation session |
| I6 | textures untouched |
| I7 | 18:27 build ≈ 8 m 36 s; not re-timed |
| I8 | street untouched; car not rebuilt |

---

## 4. What would unblock this plan (for the owner)

1. **Serialise the two plans.** `PLAN-character-animation` owns `kit/cast_export.py`, the rig and
   `blocking.py`/`edit.tsx` and is live now; `PLAN-hero-coupe` owns `car.sculta`/`build.sh` and
   needs a frozen chain for I4 and a finished seat for §4.1. One of them has to land first.
2. **The seat pose is the roof question.** Until `sit_key` puts the crown 0.845 m over the hip
   (and the export lowers the seated meshes so the shoes land on the floor), §4.1 cannot be met
   at 0.77 m. That is `kit/animate.py` (`SIT`, `leg_ik`, `seated_world`) — the animation
   session's file — not `car.sculta`.
3. Then re-run `kit/seat_margin.py --glb --json evidence/seat-margin.json`. It is the gate for
   §9 stop 2 and prints PASS/FAIL by itself.

## 5. Files in `evidence/` that this pass wrote

`seat-margin.json` (new) · `car_audit.baseline.{txt,json}` (new) · `I4-baseline.json` · `_coupe.baseline.json` · `baseline/seat-margin.json`
(the broken `Drive` clip, kept as the "before") · `baseline/` (18:27 master copy).
