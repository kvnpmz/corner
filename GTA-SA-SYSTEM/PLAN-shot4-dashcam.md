# SPEC & PLAN — shot 4: the bonnet cam

Status: **specification, not code.** Written from an interview, 2026-12-07 17:51 CST.
No source changed. The film tree was read only.

- **§3 (requirements) is the source of truth.** §5 (work order) and §6 (verification) are
  derived from it. If implementation and spec disagree, the spec is amended first and the
  amendment recorded here — code is never the silent authority.
- Read §3 and §4 and you can stop. §0–§2 say why, §7 says what is out of scope.
- Target tree: `/workspace/work/2026-12-06-gta-sa-corner/` — **read-only until §6 passes.**

---

## 0. What the user asked for, in their words

| the user said | what it means for the work |
|---|---|
| "its outside the car on the hood" | camera on the bonnet, outside the glass, aimed back through the windscreen |
| "carl and the driver, carl gets in passenger seat, driver is in driver seat. right hand drive" | two occupants, two distinct seats, steering on the **right** |
| "i think ur question was weird" | the question was asked badly, not the answer; no work implied |
| "it should be at the end … once they're both in the car. it can go past 30 s honestly" | **4th shot, appended**; runtime is not held at 900 frames |
| "the car is driving in the shot since they car in the first 3 shots picked up the guy on the corner … in the final scene they're talking to each other while car is moving" | continuous from shot 3's departure, and the car is in motion throughout |
| "lets do 8 seconds" | **240 frames** |
| "i think silhouttes only" | no modelled cabin; dark seat, dash and wheel shapes only |
| "none for now because that might have to be its own session, talking/mouth movement" | **no dialogue acting and no mouth animation**; the conversation is carried by framing alone |
| "engine vibration/tires bumping over the road? not too bumpy … 1-2 px" | rigid mount plus a 1–2 px jolt, tied to the car |

The one sentence that governs everything: **a silent two-shot of two men in a moving car, filmed
from the bonnet through the windscreen.** Every requirement below serves that sentence and
nothing else.

---

## 1. Target

**What the shot is.** Shot 3 ends with the car pulling away south, frames 660–899. Shot 4 begins
on frame 900 with the camera bolted to the bonnet, looking back at two seated men through the
windscreen, and runs 240 frames while the car continues south down the same street. It is the only
shot in the film where a face is larger than 100 px, and the only one shot from a moving mount.

**Where it sits in the grammar.** SA cutscene coverage almost always ends an exterior beat with a
two-shot before a cut away; a bonnet-mounted reverse is a car-advert grammar, not a SA one. That
is a deliberate departure and it is recorded here as a departure (the look — overcast, painted,
low-poly, flat-shaded — does not change, only the camera grammar does).

**What is not the target.** A car commercial. The bonnet, the hood ornament and the road ahead are
not the subject; the two men are. If a frame works as a shot of a car, it has failed.

---

## 2. Baseline measured (what the shot is judged against)

All numbers measured today on the tree at `/workspace/work/2026-12-06-gta-sa-corner/`.
Instruments: `kit/gate.py`, `kit/composition.py`, `kit/cast.py`, `tmp/dashcam_recon/recon.py`.

### 2.0 `media/car.glb` is under active change — re-measure before trusting §2.4

**This baseline has already gone stale once while it was being written.** The car GLB was read at
17:50:56 and remeasured at **18:20:42**, and it had moved: `car_glass` changed from 1.050–1.450 to
**1.030–1.470**. A concurrent session is editing `car.forma` (17:52:58) and `media/car.glb`
(18:20:42) now.

> **Rule for whoever executes this plan:** `media/car.glb`'s mtime is part of every car measurement.
> `kit/_dashcam.py` must print the GLB's mtime and size alongside its numbers, and §2.4 is
> **re-measured before V1 is believed**. A car-baseline number older than the GLB it describes is
> not a measurement, it is a memory.

What was true at 18:20:42, and what may change under it:

| part | y (up) | z (long) | changed since 17:50? |
|---|---|---|---|
| body | 0.360–1.100 | −2.150…+2.150 | no |
| glass | **1.030–1.470** | −1.130…+1.030 | **yes** (was 1.050–1.450 / −1.100…+1.030) |
| roof | 1.020–1.555 | −1.250…+1.130 | no |
| trim | 0.370–0.900 | −2.270…+2.270 | no |
| tyres | −0.021–0.619 | −1.724…+1.724 | no |

Still true at 18:20:42 and central to the plan: the car has **no seat, dashboard or wheel** (§2.4,
R3).

### 2.1 The film is further along than its own spec says

`SPEC-overcast-rebuild.md` still reads "specification, not code. No source changed. Awaiting
approval", but the overcast rebuild **has landed**. `out/master.mp4` is a fresh
720×1280 / 900-frame / silent build and `kit/gate.py` reports **15/15**:

| check | measured |
|---|---|
| building height | 14.05 / 17.25 m (was 4.9) |
| sky share, both wides | 0.109–0.182 (was 0.470) |
| sat / p50 / flat | 0.261–0.294 / 92.3–137.7 / 0.125–0.252 |
| shot-2 subject | found 11/11, travel 0.145 |
| shot-3 car + driver | 8/8 and 8/8 |
| figures / depth bands | 11/11 frames ≥ 5 figures; near+mid+far |

`evidence/TRACE.md` is the current record. **No work below is planned off the stale SPEC.**

### 2.2 The shot table is owned by `blocking.json`, not `src/scene.ts`

`edit.tsx` imports `blocking.json`; it does **not** import `src/scene.ts`. `scene.ts` still holds
the pre-rebuild three-shot table and is now documentation. Anyone editing timing there changes
nothing. The real table:

| shot | from | dur | end | lens |
|---|---|---|---|---|
| arrival | 0 | 330 | 329 | 22 mm |
| walk | 330 | 330 | 659 | 30 mm |
| departure | 660 | 240 | 899 | 24 mm |

### 2.3 The largest head the film has ever shown is 80 px

`evidence/cast-v2.txt`, shot 2 frame 539: head **80.7 px** at figure 0.445 of frame. The wide
shot is ~40 px. The owner's standing complaint about this film is the face. Shot 4 (§3 R2) puts
the head at **~234 px** — 2.9× the current maximum and the first time in this project that a face
is larger than the reference corpus's own characters.

### 2.4 The car has no interior

> **SUPERSEDED 2026-12-08 08:48. Read this box before using anything below it.**
>
> Everything in §2.4 was measured on **`media/car.glb` sha `df72315d…`** — the OLD car,
> 26 parts, exported 2026-12-07 22:56. It is **not** the car the film will use.
>
> The film's car is being replaced by the coupé: `car_v3.forma` / `media/car_v3.glb`,
> 13 parts, 4.50 × 1.90 × 1.485, `WT=ok`. The roof is **1.485**, not 1.020–1.555. There is
> no separate `car_roof` part — the roof is folded into `car_body`.
>
> **These specific claims below are withdrawn and must be re-measured against the coupé
> before any of them is used as a design input:**
>
> - *"the body's top surface at 1.100 is a solid slab"* — not measured on the coupé.
> - *"**There is no cabin volume to sit in**"* — **unverified on the coupé.** The coupé is a
>   single lofted watertight shell whose upper bands taper (full width 0.95 at y 1.0–1.2,
>   narrowing to 0.74 at y 1.4–1.5), which is the shape of a closed greenhouse with volume
>   inside it. Whether a seated man fits inside that shell is an open question, not a known no.
> - The part table above (body/glass/roof/trim/tyres extents) — OLD car. Do not project from it.
> - *"§3 R4 is therefore not optional"* — R4 still stands as a requirement, but its
>   justification is now unproven. Re-derive it.
>
> **Status of §3 R3** (interior silhouettes, "in `car.forma`", ≤ 100 tris): the target file is
> **wrong**. `car.forma` is the old car's file, sha `3321aadf…`, unchanged since 01:51, and is
> out of bounds to every session. Interior work must target `car_v3.forma`, and the 100-tri
> budget was derived against a car of small box parts — it is not meaningful against a
> 22,562-face lofted body. Re-derive before designing.
>
> **Do not start §5 step 4 against `car.forma`.** Re-measure the coupé first, then amend §3
> R3/R4 and record the amendment here.

**— the following is the original text, measured on the OLD car, kept as record —**

`car.glb`, measured primitive by primitive:

| part | local y (up) | local z (long) |
|---|---|---|
| body | 0.360–1.100 | −2.150…+2.150 |
| glass | **1.030–1.470** | −1.130…+1.030 |
| roof | 1.020–1.555 | −1.250…+1.130 |
| trim | 0.370–0.900 | −2.270…+2.270 |
| tyres | −0.021–0.619 | −1.724…+1.724 |

**Front is −z** (headlights at z −2.155…−2.085, taillights at +2.135…+2.205). There is no seat,
no dashboard and no wheel. The body's top surface at 1.100 is a solid slab and the glazed band is
only 0.40 m tall, closing at the roof. **There is no cabin volume to sit in** (§3 R4 is therefore
not optional).

**The pane names are inverted against the lights.** `car.forma` calls the pane at forma y −1.02
`_sf` ("front") and the one at y +1.16 `_sb` ("back"); the headlights prove the opposite. The
windscreen is the pane at **+1.16**, 1.44 m wide × 0.36 m tall, centred 1.24 m up.

### 2.5 The seated figure pokes through the roof, and floats

`CLIPS["Drive"]` rotates `thigh` +72° and `shin` −78° but **never lowers the hips**, so
`driver_Drive0.glb` measures **1.752 m tall** — the same as standing. Placed at y −0.10 as
`edit.tsx` does, the crown lands at 1.654 m, which is **99 mm above the car's roof top (1.555)**
and above the glass, with the feet at y ≈ 0.40 in mid-air.

This is invisible today: the car is only ever seen from behind at 24 mm through 45 %-tinted glass,
and frames 660–899 show only a head crest over the rear deck. From the bonnet at 234 px of head it
would be the first thing anyone sees.

### 2.6 Right-hand drive contradicts the film's own blocking

The car parks at the west kerb facing south (yaw π). Facing south, the vehicle's **right** side is
the **west** side — the kerb. So in a right-hand-drive car **the driver's door is the kerb-side
door**, and Carl, the passenger, must reach the **east / road-side** door. But `PATH` in
`kit/blocking.py` walks him to `(−4.52, 71.40)`, the west side. **The current film seats Carl
behind the wheel.**

Independently, `edit.tsx` places the seated actor at `[c[0] + 0.34, −0.10, c[2] + 0.16]` — a
**world-space** offset. At yaw π the car's own +x maps to world −x, so the actor is on the wrong
side of the car, which is why `raea` reports `man, car: 0.11 m into car` on frames 629–657.

### 2.7 The cast rework is finished but not landed

`tmp/castv2/` holds verified work: `cast_v2_measure.py` **10/10**, R12 proved lenny/driver/wes/rosa
byte-identical, the R10 "77 px ceiling" correctly withdrawn after the rebuild, value range 93.7 at
80 px against 52.6 before.

But live `kit/cast.py` is still v1 (md5 `73cda7d2…`, 3300 tris) while `kit/cast_export.py` calls
`C.V2_CARL` — which does not exist there. **Running the live exporter today raises
`AttributeError`.** The film builds only because `build.sh` step 3 uses
`scratch/cast_export_local.py`. This is a live landmine and §3 R7 makes it explicit.

*Recorded defect found while reading:* `tmp/castv2/evidence/cast-v2.txt` says carl is **4004** tris
and `cast-gcast.txt` says **4380**; the GLB on disk measures **4380**. One evidence file is stale
by an edit. Re-run the instrument on landing; do not copy the number.

### 2.8 The framing arithmetic — and the correction it forced

A first pass of this plan proposed 28–35 mm. That was wrong, and the geometry says so. The lens
sits on the bonnet, and the bonnet's leading edge is only 2.27 m ahead of the car centre while the
faces are ~0.85 m ahead of it — so **the lens is 1.4 m from the faces, not 2.4 m.** At 1.4 m a
28 mm lens frames 1.16 m of height and the two heads clip out of the sides.

Solved with `frame_w = 2d·tan(fov/2)·9/16`, two heads needing 0.91 m of span. **Every number in
the lens columns is a frame WIDTH in metres, not a car dimension** — "fits" and "clips" are
horizontal:

| camera (from centre) | d | 18 mm | 20 mm | 22 mm | 24 mm |
|---|---|---|---|---|---|
| +1.90 m | 1.05 m | 0.89 clips | 0.79 clips | 0.71 clips | 0.64 clips |
| **+2.10 m** | **1.25 m** | **1.05 fits** | **0.94 fits** | 0.84 clips | 0.77 clips |
| **+2.27 m (the nose)** | **1.42 m** | **1.20 fits** | **1.06 fits** | 0.96 fits | 0.87 clips |
| +2.45 m | 1.60 m | 1.35 fits | 1.20 fits | 1.08 fits | 0.98 fits |

So the lens is **18–20 mm with the camera at or just behind the nose**, giving a head of **234 px**
at 1.42 m. The margin is real but thin: 1.06 m of frame width carrying 0.91 m of heads is a 14 %
margin at 20 mm; 18 mm is the safe choice. §6 V1 does the projection; this table only bounds it.

### 2.9 Eight seconds is the longest duration that fits the world

Shot 4 continues `depart_state`. At frame 1139 the car is at forma y ≈ **−30.2**; the street runs
to forma y **−46**, so there is a **15.8 m margin**. Longer, or a slower car, runs into empty
world. Recorded so a later session does not lengthen this shot into nothing.

---

## 3. Requirements

Each is a property of **the delivered film** or of the exported geometry, and each is checkable
without an opinion. R1–R2 are the shot, R3–R4 the car, R5 the mount, R6 the cast, R7 the chain.

### The shot

**R1 — It is a bonnet shot, and it is a two-shot.**
The camera is mounted on the car's own bonnet, forward of the windscreen, aimed back at the two
occupants; the bonnet's leading edge or the windscreen frame is visible at the frame edge so the
fiction of the mount is legible. **Both heads are fully inside frame for ≥ 95 % of the shot**, and
their centres are ≥ 120 px apart.
*Instrument* §6 V1 `both_heads`, `head_gap`. *Today: shot does not exist.*

**R2 — The head is large enough to be the point of the shot.**
Each head measures **170–260 px** in the delivered master (solved at ~234 px, §2.8).
*Instrument* §6 V1 `head_px` by projection, V2 `two_busts` on the decoded frame.
*Today: 80 px maximum anywhere in the film.* Acceptance is both numbers agreeing within 10 %.

### The car

**R3 — The cabin exists as silhouette.**
Seat pans, seat backs, a dash top and a wheel rim, ≤ 100 additional triangles, no transparent
parts, materials limited to ones `edit.tsx` already binds (`metal_trim`, `car_paint`).
*Acceptance* the tris count from the GLB, and `interior_reads` in V2: the dash top edge and the
wheel rim each resolve as a dark region in their declared x-ranges on the delivered frame.

**R4 — A seated man fits inside the car.**
With the `Seat` clip applied, every vertex of each occupant is **inside the car's own box**
(crown below the roof underside, hips on the seat pan ±20 mm, no foot below the floor), and no
part of either man is visible through the body panels.
*Instrument* §6 V1 `seat_contact`. *Today: the crown is 99 mm **above** the roof and the feet are
0.40 m in the air.*

### The mount

**R5 — The camera is bolted to the car, with a 1–2 px jolt.**
The camera's transform is the car's transform composed with a **constant car-local offset**, so it
cannot drift relative to the body; on top of that a jolt of **RMS 1.0–2.0 px, no axis above
2.5 px**, driven off the car's own speed (suspension working, not a hand-held sway).
*Instrument* §6 V1 `jolt` and `mount_rigid`. *Today: n/a.*

**R6 — It continues shot 3 without a jump.**
Car centre position changes by **< 1 mm** and speed by **< 1 %** across the 899→900 boundary; the
car's heading is unchanged; the street behind them is the same street.
*Instrument* §6 V1 `cut_continuity`. *Today: 899 is departure's last frame at forma y −27.60.*

### The cast and the chain

**R7 — Shot 4 is not shot on the rejected face.**
`kit/cast.py` in the live tree is the v2 file and `kit/cast_export.py` runs from the live tree
without `AttributeError`; `cast_v2_measure.py` reports **10/10** on the live tree, not on `tmp/`.
*Instrument* md5 of `kit/cast.py`, the exporter's exit code, and `evidence/cast-v2.txt`.
*Today: the exporter raises `AttributeError` on the live tree (§2.7).*

**R8 — Nothing that passes now may regress.**
`kit/gate.py` stays **15/15** over shots 1–3 with shot 4 added as a fourth bucket, on **1140
frames** at 38.000 s. `cast_export.py` stays 5/5. Carl's tris ≤ 5000. Two builds byte-identical.

**R9 — Carl reaches the passenger door.**
In a right-hand-drive car parked at the west kerb facing south, the passenger door is the **east
(road-side)** door; shot 2 must put him there and the two seats must be ≥ 0.60 m apart.
*Instrument* §6 V1 `seat_a`, `seat_b`, and shot 2's own gate numbers re-measured.
*Today: he walks to the driver's door (§2.6).*

**R10 — No dialogue.** No mouth animation, no jaw bone, no new mouth shapes, no visemes. The
conversation is carried by framing, seating and the two heads in one frame. Recorded as a
requirement so a later pass does not read the omission as an oversight.

**R11 — The car's dimensions are measured, never declared.** Every number the film uses for the
car's size — `CAR_H`, `CAR_L`, `CAR_W` in `kit/blocking.py`, and anything in `gate.py` that
projects a car box — equals the built `media/car.glb` to within 1 mm on height and 5 mm on length
and width. *Instrument* §6 V1 `car_dimensions`.
*Today: `CAR_H = 1.61` against a roof top of `1.555` — a 55 mm phantom car that `gate.py` has been
using.* This requirement exists because the owner's "coupe height 0.77" flagged a numeral conflict,
and the check that followed found a real one behind it.

---

## 4. Design direction (how to satisfy R3 and R5 without guessing)

**The interior is negative space, not furniture.** At 234 px of head, the space between the two
men is about 0.35 m — the dash and wheel occupy the bottom ~20 % of frame and exist only to say
"car interior". Three shapes, all dark:

1. **Dash top** — one box, full cabin width, its top at the beltline (y 1.10) and 0.12 m deep,
   so its edge cuts across the bottom of both men at chest height. This single edge does most of
   the work of selling the cabin.
2. **Wheel rim** — an 8-sided torus-ish ring, 0.36 m diameter, in front of the driver only,
   centred ~0.30 m above the dash top. Welsh: in the current `Reach`/`Drive` poses the forearms
   already sit at wheel height, so the rim lands where the hands already are.
3. **Seat backs** — two boxes, 0.50 m wide, behind the shoulders, dark, catching almost no light.
   They give the two men the "sitting" read that the pose alone cannot, because the pose is
   invisible at this angle.

**The jolt is a suspension, not a shake.** Drive it from the car's speed with a slow vertical bob
(≈1.4 Hz, the wheelbase over road speed), a smaller roll, and the smallest amount of yaw. It must
read as *the car working*, which means the frequency is tied to distance travelled, not to time —
so the same stretch of road produces the same bump every time and the shot is reproducible.

**Light.** No change to the sun or the ambient. The cabin is lit by the same key as everything
else, but the roof occludes it, so the faces will sit 1.5–2 stops under the street. That is
correct and it is what makes the shot read as an interior rather than a cut-out — but it is also
where R2's `faces_lit` floor comes from, and if it fails the fix is the ambient, not the glass
tint.

---

## 5. Work order

One change → one probe → one measurement. If a step fails its check, revert it and record why; do
not carry a broken step forward.

1. **R8's instruments first, showing red.** Write §6's V1 and the extended `gate.py` buckets and
   show them failing on today's tree. **No set, car or camera change until this prints.**
   `_dashcam.py` prints `media/car.glb`'s mtime and size on every run (§2.0), and its
   `car_dimensions` key re-derives `CAR_H`/`CAR_L`/`CAR_W` from that GLB rather than asserting them
   (R11). Re-measure §2.4 in the same pass — the car has already moved twice today.
2. **R7 — land cast v2.** Swap `kit/cast.py` from `tmp/castv2/`, add the one line `build.sh` is
   missing per `tmp/castv2/evidence/LANDING.md`, re-run `cast_export.py` and
   `cast_v2_measure.py` on the live tree. This is independent of everything else and it is the
   face the shot is built to show.
3. **R4 — the `Seat` clip.** Add `CLIPS["Seat"]` to `scratch/cast_export_local.py` (hips lowered
   ~0.45 m, spine reclined ~10°, thighs forward, shins down, forearms to wheel) plus
   `POSE_SPECS["Seat"] = [1.0]` and the `ACTOR_POSES` entries. **Do not touch `CLIPS["Drive"]`** —
   it is used by shots 2 and 3, which are green. Verify the crown now clears the roof underside.
4. **R3 — the interior silhouettes** in `car.forma`. Seats, dash, wheel. ≤ 100 tris. Re-run
   `uvbake.py`; the car must stay one GLB and keep its material names or `edit.tsx`'s `CarBody()`
   breaks.
   > **HELD 2026-12-08 08:48 — do not do this step as written.** `car.forma` is the OLD car
   > (sha `3321aadf…`, unchanged since 01:51) and is out of bounds to every session. The film's
   > car is the coupé, `car_v3.forma` → `media/car_v3.glb`. The ≤100-tri budget was derived
   > against the old car's small box parts and is not meaningful against the coupé's 22,562-face
   > lofted body. Re-measure the coupé, then amend §3 R3 and this step. See §2.4's SUPERSEDED box.
5. **R6 — the seat offsets go car-local.** Replace the world-space `+0.34` with a car-local seat
   pair in `edit.tsx` (fixes §2.6's clip error), and give shot 4 two occupants instead of one.
6. **R9 — Carl's door.** Mirror `PATH` so he walks round the rear of the car to the east door.
   Then re-measure shot 2's `subject_90pct_shot2` and `subject_travel_ge_12pct`.
7. **R1, R2, R5 — the shot, in `kit/blocking.py`.** Append `("cabin", 900, 240, 18)`;
   `FRAMES = 1140`; keep `depart_state` running; solve the camera as
   `car_transform ⊕ local_offset` with the jolt term; write per-frame `cam`/`target` as today so
   `gate.py` projects the same data. Prove `both_heads` and `head_px` by projection before
   rendering a frame.
8. **R8 — the runtime, in five places, all of them.** `kit/blocking.py:FRAMES`,
   `src/scene.ts:FRAMES` (even though it is dead, so the next reader is not misled),
   `kit/gate.py` `FRAMES` **and** its `fmt` check (`frames == 1140`, `duration ≈ 38.0`),
   `build.sh` (`--frames 1140`, `seq 0 1139`, the three `= "900"` assertions, the poster frame
   index `f0481`), and `G-FMT`'s text in `GTA-SA-SYSTEM/03-ACCEPTANCE.md`. **This is the item
   that silently half-lands**: a missed `= "900"` aborts the build *after* the render, and a
   missed `fmt` check passes a 1140-frame master against a 900-frame criterion.
9. **Full build, then measure everything.** 240 extra frames at the measured ~0.47 s/frame is
   +2 min on a build that must stay under 15 (I7). Then §6 V1–V4.

---

## 6. Verification

**V1 — `kit/_dashcam.py` (new): geometry and continuity, no pixels.**

| key | target | why it can fail |
|---|---|---|
| `windscreen_pane` | the pane facing the camera is the one at local z −1.02 | `car.forma`'s `_sf`/`_sb` names are inverted vs the headlights |
| `car_dimensions` | `CAR_H` in `kit/blocking.py` equals the GLB's roof top to ±1 mm; `CAR_L`/`CAR_W` likewise to ±5 mm | they do **not** agree today: `CAR_H = 1.61` against a measured roof top of **1.555 m** (55 mm of phantom car), and `gate.py` projects the car's presence box with the stale number. Re-derive from `media/car.glb`, never from a constant |
| `seat_a`, `seat_b` | two centres ≥ 0.60 m apart, both within x ±0.72 | the offset is applied in world space today |
| `seat_contact` | hips on the pan ±20 mm, back within 60 mm, no vertex below floor, crown < 1.52 | "Drive" sits at full standing height and 99 mm through the roof |
| `head_px` | 170–260 px | §2.8's solve, measured not assumed |
| `both_heads` | both boxes inside 5–90 % of frame, ≥ 95 % of frames | a 9:16 frame at 18 mm is still narrow |
| `mount_rigid` | camera-car offset constant to 1e-6 m | the mount must not drift |
| `jolt` | RMS 1.0–2.0 px, no axis > 2.5 px | owner's "not too bumpy" |
| `cut_continuity` | position < 1 mm, speed < 1 % across 899→900 | shot 4 continues shot 3 |
| `clip_report` | 0 `raea` man/car clip errors in frames 900–1139 | 629–657 already reports 0.11 m |

**V2 — `kit/_cabin.py` (new): the delivered frame.**

| key | target |
|---|---|
| `two_busts` | two figure-shaped regions, head-width 40–70 px, centres ≥ 25 px apart |
| `faces_lit` | each face's L p95−p05 ≥ 60 (v2 measured 93.7 at 300 px; the floor through a tinted cabin is set by measurement, then frozen) |
| `interior_reads` | dash edge and wheel rim each present as a dark region in their declared x-ranges |
| `glass_present` | the faces' local contrast is measurably lower than the same faces through open air — proves the pane is in shot rather than skipped |
| `no_black_quad` | 0 (existing check, must not regress) |

**V3** `kit/gate.py out/master.mp4` → **15/15**, four buckets, 1140 frames, 38.000 s.
**V4** `kit/cast_export.py` → 5/5, carl ≤ 5000 tris; `cast_v2_measure.py` → 10/10.
**V5** Visual: one 1:1 delivered frame from shot 4 beside one from shot 2 at matched head height,
so R2's improvement is seen rather than asserted. And one frame answered by `glance`: *"is this
two men in a car, or a car with something in it?"*

---

## 7. Out of scope

- **Dialogue, mouth movement, visemes, a jaw bone.** Owner: "its own session." (R10)
- **Audio.** The master stays silent (`-an`); audio is a later optional pass (ADR-08).
- **A modelled cabin.** Silhouettes only: seats, dash, wheel. No door cards, no carpets, no
  headliner, no mirrors.
- **Any change to shots 1 and 3.** Shot 2 changes only through R9.
- **Re-timing, re-grading or re-lighting the existing film.** Shot 4 uses the existing sun,
  ambient, grade and street.
- **A second location, a second car, more cast.** The six background figures stay in shots 1–3.
- **Re-editing the film's order.** Shot 4 is appended; nothing is reordered.

---

## 8. Stop conditions

Stop and report rather than iterate if:

- **`both_heads` cannot be met at ≥ 170 px from a mount that is actually on the bonnet.** Then the
  shot the owner asked for does not fit the car, and the owner is told — not handed a hidden
  400 mm lens from across the street that is not a bonnet shot.
- **The `Seat` pose tears the hip.** The exporter uses rigid single-bone skinning precisely
  because a linear blend spikes a 10-ring limb; if the folded hip exposes that limit and two
  attempts do not fix it, it is a rig limit and the fix belongs in a later rig pass.
- **The glass cannot be made to sort stably** as a `Blend 0.45` material with a second character
  behind it. Re-authoring the pane is a stated change to the car's material, not a silent one.
- **The build exceeds 15 min** (I7). Reduce the interior silhouette detail before the shot length.
- **Two consecutive attempts to satisfy R2 and R4 together fail** — that pair is where the shot's
  whole value sits, and failing it twice means the approach, not the numbers, is wrong.
- **`media/car.glb` changes under the build twice more with no `car.forma` change to explain it.**
  That is not a car being edited, it is a car being regenerated non-deterministically, and it breaks
  I3 (byte-identical rebuild). Stop and report; do not make the plan chase it.

---

## 9. Instruments to reuse

Already in the tree and read-only for this pass:

| file | answers |
|---|---|
| `kit/gate.py` | the 15 checks, per-frame rows, projection from `blocking.json` |
| `kit/composition.py` | `subject()` and `horizon_row()` from the cast's declared palette |
| `kit/probe.py` | three frames through the real chain in seconds instead of a 900-frame build |
| `kit/_accept.py` | geometry from `scene/scene.json` (heights, palms, junction) |
| `kit/cast_export.py` | tris, head ratio, foot, neck seam, G-CAST 5 checks |
| `kit/uvbake.py` | the UV/normal pass that binds images in `raea` |
| `src/metrics.py` | `vector()`, `flat_fraction()`, `subject_box()` |
| `tmp/castv2/kit/cast_v2_measure.py` | the V2-10 cast instrument, exits non-zero on FAIL |
| `tmp/castv2/audit/project_head.py` | head px by projection — the method §2.8's check must reuse |
| `tmp/dashcam_recon/recon.py` | the car/driver/seat geometry this section is built on |

**Known-bad, do not trust:** `kit/preview.py` for colour or brightness (flat ambient 0.86 — it
manufactured the false "white doll eyes" in the last pass); `src/scene.ts` as a source of truth for
anything (§2.2).

---

## 10. Recorded, out of scope, so it is not rediscovered later

- **`src/scene.ts` is dead code.** `edit.tsx` reads `blocking.json`. It still carries the
  pre-rebuild three-shot table. It is updated in §5 step 8 only so the next reader is not misled;
  nothing reads it.
- **Right-hand drive is a departure from the reference world.** SA's cars are left-hand drive.
  The owner chose RHD; it is recorded as a deliberate difference from the reference corpus, not as
  a claim about SA.
- **A bonnet-mounted reverse is car-advert grammar, not SA cutscene grammar** (§1). The look is
  unchanged; the camera grammar is the departure.
- **`G-FRAME`'s subject band does not apply to this shot, and the instrument must not be bent to
  pretend it does.** `G-FRAME` wants subject 0.22–0.45 of frame found by a denim-colour mask; two
  men behind a dash and 45 %-tinted glass have almost no denim in frame, so the old instrument
  would measure the dashboard. Shot 4 is judged by V2 (§6) and `gate.py`'s shot buckets are
  **extended**, not reinterpreted. Per the project's own rule — "record it and ask, do not
  silently amend a gate to make the number" — **this is the one item that needs the owner's
  explicit yes before §5 step 7.**
- **The film is 1140 frames from here on.** `G-FMT`'s 900/30.000 s is the old spine; the new one
  is 1140/38.000 s. Recorded in §3 R8 and in the invariant table below.

- **`media/car.glb` is a moving target (19:06).** Another session has changed `car.forma` at
  17:52:58 and the GLB at 18:20:42 since this plan's first read, and may still be changing it. The
  plan does **not** reduce the shot because of it, and does **not** freeze a car number usefully —
  R11 makes the car's size measured-at-build-time rather than declared, which is the only form that
  survives a car that changes underfoot. If the other session's work lands before §5 starts,
  §2.0's re-measure is the first task and the plan is amended, not reinterpreted.

- **The "0.77" numeral (owner, 19:02) was reconciled and was not a car height.** It is a frame
  *width* in §2.8's lens table — "at 20 mm and 1.25 m, the frame is 0.77 m wide, so the heads
  clip horizontally". Chasing it found a real defect behind it (`CAR_H = 1.61` vs a 1.555 m roof
  top, now R11), so the query was worth making and is recorded as having been answered.

| id | was | becomes | authority |
|---|---|---|---|
| I1 / G-FMT | 900 frames, 30.000 s | **1140 frames, 38.000 s** | "it can go past 30 s honestly" |
| I3 | byte-identical rebuild | unchanged — must still hold at 1140 | — |
| I5 | cast proportions/atlases unchanged | unchanged; `Seat0` is a **new clip file**, no actor reshaped | §5 step 3 |
| G-FRAME | 0.22–0.45 subject, denim mask | shots 1–3 unchanged; shot 4 judged by V2 | **needs the owner's yes** |
| G-COMP | compares to the frozen 3-shot baseline | compares shots 1–3 only; shot 4 has no baseline | stated, not hidden |

Nothing else moves. **No change to `kit/textures.py`, `kit/street.py`, `uvbake.py`'s algorithm,
`src/grade.py`, or any existing threshold in the 15 checks.**
