# PLAN — the hero car as a 2004 coupé, and the driver's head out of the roof

Status: **plan only. No source changed.** Target tree `/workspace/work/2026-12-06-gta-sa-corner/`.
Written 2026-12-07 18:40 CST, after a six-question interview (transcript in §0) and a read-only
survey of the live tree. Every number below was measured today on the delivered master
(`out/master.mp4`, 18:27 build, sha256 `c541bcae…`, `evidence/gate.txt` **15/15 PASS**) or on the
reference image `/workspace/ref/coupe.jpg`; where a number is a design choice it is marked
**[choice]** and has a reason.

Companion plan: `PLAN-shot4-dashcam.md` (same car, two men, bonnet camera). This plan exists so
that plan has a coupé to film. They share §3 R1–R5 and must not be worked in one window unless
serialised — both edit `car.forma`.

---

## 0. What the owner said, verbatim, and what it means

| said | means |
|---|---|
| "its not a pickup its just a blocky sedan... its supposed to be like a sports car" | the current body is wrong, not mislabelled; the target is a sports car |
| "i think a 2 door coupe would be good" | **2-door coupé** (interview option b: proper reproportion, not a reclad) |
| "i think a door might be necessary yeah" (session `_85`, 17:30) | doors: hinges/opening implied by a real door seam + handle, and **shot 2 needs one** |
| "i think silhouttes only?" (session `_87`, 17:38 → confirmed 18:05) | **no interior build**: no seat, no dash, no wheel. Dark shapes only, and only where a silhouette needs something behind it |
| "two men, yes like that plan intends" | **two occupants**, driver right (RHD), Carl passenger — the coupé must seat both |
| "our films surface is fine" | reference **shape**, the film's matte painted surface. No gloss, no specular, no PBR |
| `/workspace/ref/coupe.jpg` | the shape target: a Countach-style wedge, white body, dark glass, rear wing |

The one sentence that governs the work: **a low white wedge coupé, built in the street's own
matte language, that two men can sit inside without either head breaking the roof line.**

---

## 0.5 Skills, tools and instruments — what to load before you type

**Load these skills first. A step that has not loaded the one it needs is not begun.**

| skill | open | use it for |
|---|---|---|
| **forma** | `/workspace/tools/forma/SKILL.md` | before writing `car.forma`. `forma spec --topic curves\|deform\|scene` for loft/extrude (§4.2); `forma eval --strict --critique --scene` after every part; never omit `--scene` |
| **make-the-film** | `/workspace/tools/make-the-film/skills/make-the-film/SKILL.md` | step 4: *what you see decides what you do next*. Three probe frames (`kit/probe.py`) before any 900-frame build |
| **vision (glance/ground/crop)** | `/workspace/tools/agent-vision-toolkit/bin/` + `skills/vision-skills/SKILL.md` | `glance` judges R5/V5; `ground` locates the reference box; `crop` never hand-rolled |
| **recall** | `/workspace/tools/recall/recall.py` | before asking the owner anything again (`_85`, `_87` already answered Q3–Q4) |

**Instruments already in the tree — reuse, do not re-invent:**

| file | answers |
|---|---|
| `kit/gate.py` | the 15 checks, projection from `blocking.json` |
| `kit/probe.py` | three frames through the real chain in seconds |
| `kit/composition.py` | `subject()`, `horizon_row()` |
| `kit/_accept.py` | geometry from `scene.json` |
| `kit/uvbake.py` | world-scale UVs + faceted normals |
| `src/metrics.py` | `vector()`, `flat_fraction()`, `subject_box()` |
| `tmp/castv2/audit/project_head.py` | head px by projection — reuse for R6 |
| `scratch/cast_export_local.py` | the exporter `build.sh` actually runs |

**Known-bad — do not trust:** `kit/preview.py` for colour/brightness (flat ambient 0.86);
`src/scene.ts` as a source of truth for anything.

**New instruments this plan must write, and show red before any code changes (§5 step 2):**
`kit/car_audit.py` (R3/R4), `kit/coupe_landmarks.py` (R1), `kit/_coupe.py` (R5–R10).
Plus an **early crown gate**: the **7.9 mm** margin in §4.1 (revised 02:00) is measured on the
`Seat` pose alone (V1 step 2), before any car geometry is cut — if it is not there, the roof
height goes back to the owner (§9 stop 2).

**The standing spec** (`00-DECISIONS`, `01-REQUIREMENTS`, `02-ARCHITECTURE`, `03-ACCEPTANCE`,
`04-AESTHETIC-SPEC`, `05-ROADMAP`, `README`) was moved out of `GTA-SA-SYSTEM/` at **18:00** into
**`/workspace/archive/gta-sa-system-spec/`**. The plan cites them **in place**, by id:
`04-AESTHETIC-SPEC` §2–§7 (era rules, cast budget, post), `01-REQUIREMENTS` (the NFRs),
`03-ACCEPTANCE` (how a run is judged). If they are restored to `GTA-SA-SYSTEM/`, only the path changes.

---

## 1. Target (what "done" looks like)

A 2-door coupé, 4.50 m long, 1.90 m wide, **1.40 m to the roof, 0.99 m to the tip of the rear
wing**, wheelbase 2.60 m — the proportions traced from `ref/coupe.jpg` (§2.2). Two seated men,
crowns at ≤ 1.342 m, fully under the roof, both inside the glass. Shot 3 shows a white wedge with a
white wing against the street; shot 2 shows a car with a door, arch and wing.

---

## 2. Baseline (measured, today)

### 2.1 The car as built (`car.forma`, 15:00; `media/car.glb`)

| part | tris | extents (x, up, long) | note |
|---|---|---|---|
| body | 324 | ±0.90, 0.36–1.10, ±2.15 | one box + bonnet slab at 1.00–1.10 + boot slab at 1.00–1.10 (**same height as the bonnet**) + two arch boxes **buried inside** the body (0.40–0.70) |
| glass | 108 | ±0.755, 1.05–1.45, −1.10…+1.03 | **four 0.02 m panes**, no back panel, alpha 0.45 |
| roof | 444 | ±0.80, 1.02–1.555, −1.25…+1.13 | a slab plus **six 0.10 m posts**, front and rear posts floating over the panes |
| tyres | 432 | ±0.96, −0.021–0.619 | 10-sided, r 0.32, stub axles: no arch cut |
| hubs / lights / trim / taillights | 336/72/240/72 | | |
| **total** | **2028 tris** (1020 boxes + 1008 cyl) | 4.54 × 1.80 × **1.61 m** | |

What that geometry is: **a body box with a frame-cabin stuck on the back half.** The body's flat top
runs the whole length; the roof stops over the rear axle and the car closes with a flat vertical
tail and two red rectangles. There is no bonnet wedge, no rake, no visual door, no arch, no wheel
on the side, and the cabin is a see-through frame (re-cut and read again at 17:20:
`car-evidence/02`, `car-evidence/04` — glass with a flat cap on it, and the street visible through
the cabin).

**Why it does not read as a car** (diagnosis, each item measured):
1. **Greenhouse on top instead of beside** — glass 1.05–1.45 sitting *above* a body that tops at
   1.10, so the cabin is a separate object balancing on the body.
2. **A hole where the windscreen and backlight should be** — no back pane, short 0.36 m windscreen
   that does not reach the roof, so the silhouette never closes at the front or the back.
3. **No arch cut, no door, no seam, no handle** — `glance` on the shot-2 frame: *"completely flat
   and featureless. There are no visible lines, seams, handles"*.
4. **Bonnet, boot and beltline all at 1.10** — one horizontal line the length of the car.

Overcast reading has no highlight on any edge: the car is **blue-grey like the walls behind it**
(sky reflection, spot max sRGB (189,210,255), linear (0.51, 0.64, 1.00)). It reads as a texture
sample of the street, not as the hero object.

### 2.2 The reference, measured (`/workspace/ref/coupe.jpg`, 516 × 387)

Car only (backdrop and black bars ignored): `glance` box **(38, 116, 472, 281)**.

| measure | px | ratio it fixes |
|---|---|---|
| length, bumper to tail | 434 | 1.000 |
| height, ground to roof | **135** (y 146 → 281) | **h/L 0.311** |
| height, ground to wing tip | 165 (y 116 → 281) | 0.380 |
| ground clearance | 12 (under-sill dark to contact) | 0.028 L |

`glance`'s own reading of the reference, kept because each line is a thing to build: *"wedge-shaped
… sharp creases, flat planes … fastback … roof a flat horizontal plane … A-pillar steeply raked and
thin … B-pillar thick, body-coloured, leaning forward … flat wedge bonnet … pop-up headlight
wedges … thin horizontal grille slot … blocky protruding bumper slab with a flat lip … squared
trapezoidal arches with a flat top edge … horizontal crease along the rocker … NACA ducts ahead of
the rear wheels … rear wing on thin vertical supports … white 5-spoke alloys."* And on the cabin:
*"two dark, underexposed silhouettes … a rounded head and a small part of the shoulders … no arms or
hands … a dark dashboard band at the base of the windshield"*.

### 2.3 Scale problem in the reference — do not trace it blindly

At h/L 0.311 the car is **1.40 m tall at 4.50 m long**. This section used to override that ratio
to a 0.77 m roof, on the argument that *"a seated crown needs 1.07 m; 1.39 m roof would leave 15 cm
of glass"*. **The 1.07 was derived from a 0.27 m seated hip and is wrong** — the measured seated
crown is 1.342 m (§4.1). With the real crown the reference ratio is not merely possible, it is the
one that fits: 1.40 m roof, 1.35 m underside, 7.9 mm of clearance.

So the override is **withdrawn**. Height comes from the reference *and* the cabin, and the two
agree at **1.40 m** — h/L 0.3111, the reference's own measured value. Depth and width from the
reference: L/H 5.85, W/L 0.42.

### 2.4 The driver, as built

`media/cast/driver_Drive0.glb`, local: full 0.000–1.752 m; **head/hair skin** (y > 1.58) spans
x −0.095…+0.090 and **z −0.076…+0.150 → 0.226 m front-to-back**. The `Drive` clip rotates
`thigh` +72° / `shin` −78° **and never lowers the hips**, so the posed figure is 1.752 m tall — the
standing height. `edit.tsx:111` drops it to world y −0.10; crown lands **1.652** against a roof top
of **1.555**: **+97 mm**, 13.8 px at 24 mm / 9.03 m. Feet at 0.10 **below the road**
(`blocking.json` `man` y = 0.30 ≈ foot 0.40 for frames ≥ 700 — mid-air from the other side).

### 2.5 The cut-frame fault (independent of the car, fixed in the same pass)

`kit/blocking.py:188-190` lerps him into the seat with `k = ((t − 9.5)/1.2) ** 1.6` **unclamped**
(frames 615–660) while `driver[f]` turns true at `t ≥ 10.2` (frame 636). Frames **636–660 render
both the seated driver and the standing man**, the man overshooting through `SEAT`
(k = 1.42 at f660, pos x −2.66, y 0.355). Re-cut at 17:20 — `scratch/now/mc640.png`,
`mc655.png`: a standing figure inside the cabin with its arms and legs out through the roof and
the side. This is what a viewer sees when they say "the head pokes through the roof".

---

## 3. Requirements

Format — requirement — **instrument** — **today** — **target**. Every requirement is measured on
the **delivered master** (decoded frames, 720 × 1280) plus the **GLB**, unless marked design.

### Car proportions (design, measured on `media/car.glb`)

| id | requirement | instrument | today | target |
|---|---|---|---|---|
| **R1** | the body is a coupé wedge: roof line, bonnet rake, tail taper | `kit/coupe_landmarks.py` (new) reads normalised landmarks from the reference (§2.2) and the same landmarks off `car.glb`; reports Δ | no landmarks exist (no bonnet wedge, no rake) | source PNG + tuned GLB overlaid at 516 px wide, `s2h` Δ ≤ 0.02 and `s2h_roof` Δ ≤ 0.02 |
| **R2** | 2-door 4.50 × 1.90, roof **1.40**, wing 0.99, wheelbase 2.60 | `forma inspect --json` extents | 4.54 × 1.80 × 1.61, no wing | ±0.02 m on every dimension |
| **R3** | it is one **watertight closed shell**, a light year away from the frame-cabin: glass is one dark shell, the windscreen and backlight are real panes that meet the roof | `forma eval --strict` exit 0; `kit/car_audit.py` counts open edges | 4 unattached panes, 6 floating posts | strict passes, **0** open edges, **0** parts not touching another |
| **R4** | the body carries **real cut faces**: round arches cut through the sill, a bumper volume at each end, a boot deck, a wing | `inspect` per-primitive extents | both "arches" are boxes buried in the body (0.40–0.70) | arch cut faces visible from ±90°; ≥ 6 named primitives |

### The film

| id | requirement | instrument | today | target |
|---|---|---|---|---|
| **R5** | it reads as a **car** at 1:1 from the film's own angles | `glance` on three re-cut frames (shot 1 wide, shot 2 side, shot 3 rear) asked "what vehicle is this", plus the R1 overlay | "pickup truck" ×2 (16:xx reads) | all three answer *sports car / coupé*; recorded verbatim in `evidence/V5-glance.txt` whichever way it goes |
| **R6** | **no head above the roof, ever** | `kit/_coupe.py`: project every occupant vertex (crown, hair, head, all of them) through the frame's camera and **count the pixels which change against a car-only render** above the roof-line row in the car's column band | +97 mm; 13.8 px projected; large change in a car-only diff (frames 636–899) | **0 pixels changed in that window on any of the 30 sampled frames** |
| **R7** | **both men fully inside**, and two of them | same instrument, per seat | one man visible, wrong seat (`_87` §2.6), +97 mm | driver at the RHD seat, passenger at the other, no vertex outside the cabin volume |
| **R8** | **shot 2 puts him at the passenger door** — and there is a door for him to reach | `blocking.json` path ends at the road-side (east) flank; frame 600 crop shows a door seam + handle + wind-down glass line | `PATH` ends on the **west** side (the driver's door under RHD) | path end x ≥ car centre + 0.80 m; door seam on the east flank in the f600 crop |
| **R9** | **no second body, no pop** at the cut | frame-to-frame |Δ| budget in `kit/_coupe.py`: any frame pair whose difference exceeds the master's p99 | frames 636–660 double body; the man appears 17 m away at the cut | `diff(f, f+1)` for those 30 pairs ≤ p99 of the master's neighbouring-pair diffs; a static check that `driver_visible XOR man_visible` wherever the car is parked |
| **R10** | the **hero** reads as the hero | car region mean L against the street behind it, on shot-1 and shot-3 frames (car mask from the projected body box, background = ring around it) | ΔL **≈ 0** (blue-grey on blue-grey) | **ΔL ≥ 25/255** and the car's region p95 ≥ 200 (a white object under an overcast key) |

### Invariants (must not move)

| id | invariant | check |
|---|---|---|
| **I1** | 720 × 1280, 30/1, 900 frames, h264/yuv420p/faststart, silent | `G-FMT` (gate.py) |
| **I2** | the other 14 gates in `kit/gate.py` stay green | `gate.py` 15/15 |
| **I3** | palette `sat` 0.26–0.40, `p50` 90–140, `flat` ≤ 0.40 on every sampled frame | gate lines `sat/p50/flat` |
| **I4** | reproducible from `build.sh`; **two runs byte-identical** — currently **false** (see §7.1) | sha256 of 10 frames across two builds. Must be made true *before* this pass is judged, or every reproducible-checksum claim in the evidence is noise |
| **I5** | cast geometry and the v2 head unchanged (head 1/7.00; `cast.py` untouched) | sha256 of `media/cast/*.glb` + atlas |
| **I6** | textures: existing maps or `kit/textures.py`; nothing from `work/ref/`; nothing from `ref/coupe.jpg` enters a build path (I2, G-PURE) | `tex/manifest.json`, build grep |
| **I7** | build under 15 min (now 8 m 36 s) | `build.log` |
| **I8** | parked set cars come from the same new part (`kit/street.py parked_car`) | `scene.json` extents |

---

## 4. Design

### 4.1 The height, and the two heads

Seated geometry, from the posed mesh (§2.4) and standard spiral:

| quantity | value | how |
|---|---|---|
**REVISED 02:00 — the 0.27 hip was wrong and every number below it inherited the error.**
Measured on the exported seated rig (`evidence/seat-margin.json`, carl 1.82 m): hip **0.5073**
above the soles, crown−hip **0.8921**. A 0.27 hip is a child's seated height.

| quantity | value | how |
|---|---|---|
| hip pivot above sole, seated | **0.507** | measured, `evidence/seat-margin.json` (**was 0.27 — wrong**) |
| eye, seated | hip + 0.70 [choice, SA seated eye height] | |
| crown | **1.342** above the road | measured; crown−hip 0.8921 (**was 1.115 — wrong**) |
| floor | 0.13 | sill bottom ~0.14 |
| seat pan | 0.24 [choice] | hip = pan + 0.03 compression + spine; the pan is a *choice*, the hip is measured |
| **roof underside** | **1.35** | 1.40 top − 0.05 slab |
| **roof top** | **1.40** | see below |
| crown clearance under roof | **+0.0079** | measured, not asserted |
| h/L at 1.40 / 4.50 | **0.3111** | identical to the reference's measured 0.3111 (§2.2) |

**Roof 1.40 is derived twice and agrees both ways.** From the reference: h/L 0.3111 × 4.50 m =
1.400 m. From the cabin: the crown is 1.342 m above the road, so the underside must clear 1.342 —
1.35 does, by 7.9 mm. The old 0.77 failed by 0.57 m and could not be reached in any pose short of
a 65° recline.

Two things this fixes that were blamed on other causes all night:
* §2.3's override of the reference ratio was justified by *"a seated crown needs 1.07 m"* — that
  1.07 came from the same bad 0.27 hip. With the real crown the reference ratio is correct, so the
  override is withdrawn.
* The car read as "a slab / boxy toy" because a 0.77 roof on a 4.55 m body (h/L 0.169) leaves no
  cabin: `car_roof` degenerated to a 0.03 m lid. A 1.40 roof gives a beltline-to-roof glass band of
  ~0.48 m, which is what the reference shows.

**Cost, stated:** R2's roof becomes 1.40, C1's seated hip becomes 0.507 (the rig's own, not a
choice), and `studio`/`edit.tsx` cabin placement follows. R6 is now reachable.

### 4.2 The body — traced, not guessed

```
                     ref px   →  m (× 4.50/434)   [choice] tuned
  length (bumper→tail)   434       4.45          4.50
  width (reference)      ~182      1.87          1.90
  wheelbase              170       1.76          — (3/4 view, unusable)
  wheelbase                                  2.60
  roof height            135       1.40          1.40   (§4.1, revised 02:00)
  wing tip               165       1.71          0.99
  ground clearance        12       0.124         0.13
  front overhang         ~55       0.57          0.95   (needs an engine room)
  rear overhang          ~60       0.62          0.95
```

Front is −z (headlights at z −2.15, tail lights at +2.20 — the current file's own evidence).
**Parts, one per material group, flat silhouettes pinned to the reference and lofted:**

1. **car_body** — a side silhouette (sill 0.13 → belt 0.71 at x = ±0.95; bonnet wedge from 0.70 at
   the screen base to 0.50 at the nose; deck from 0.71 behind the B-pillar down to 0.55 at the
   tail; nose and tail taper 0.10 in plan) extruded to 1.90 and given a shoulder crease at belt
   height. Two **arch cuts** (Ø 0.64, front at z −1.30, rear at z +1.30) through the sill, so
   each wheel stands **in** a hole and half the wheel shows below the belt — the single largest
   change to the rear view.
2. **car_glass** — one dark shell (a belt-to-roof band from the windscreen foot to the C-pillar),
   *not* four panes: windscreen raked ~33° from vertical, side glass a trapezoid under the
   belt-to-roof line, backlight following the deck taper, thick **body-colour B-pillar**
   standing proud by 0.02. Interior surfaces get a dark `cabin` material (2.55 → 0.06 linear,
   §4.3) so the glass has something dark behind it.
3. **car_trim** — bumper slabs at nose and tail (protruding 0.06, flat lip), thin grille slot,
   sill strip, door seam (a 0.02 recess line from belt to sill, 0.95 m long, at the leading edge
   of the B-pillar), door handle (a 0.12 × 0.02 × 0.03 bar at belt − 0.06), pop-up light lids.
4. **car_lights** — pop-up headlight wedges (closed, flush), amber markers in the lower fascia,
   rear lamp clusters as **two blocks with a reflector band** (not two red rectangles on a flat
   tail), number-plate recess.
5. **car_wing** — a 1.55 × 0.30 × 0.03 slab at 0.99 on two 0.02 × 0.24 uprights at the deck edge.
6. **car_tyres / car_hubs** — r 0.32 (unchanged — the suspension and ground contact are already
   correct), **12-sided** (from 10), recessed into the new arches; 5-spoke hubs from 8-sided discs
   plus two thin spoke bars per wheel.

Sanity for the silhouette: from the rear the widest thing is the **rear arches**, the wing above
and behind, and the tyres hanging in their cuts; from the side the sill line sits 0.20 m above the
road and the beltline runs 0.71 nearly level with a single crease; from the front the bonnet
falls 0.20 m over 1.15 m to the nose. That reads as a wedge, not a box.

**Budget:** 2 028 tris today; estimated **+2 500** → **≈ 4 500** at 540 px, against a whole street
of 563 meshes. **[choice]** ceiling 5 000, consistent with `G-CAST`'s character ceiling.

### 4.3 Surface — the film's, not the photo's

Matte, no specular, light baked — the same rules as `kit/textures.py`'s header ("light is painted,
not lit"):

- **paint**: near-white warm neutral, originals ≈ 217–235 / 255 (=0.8 linear) at noon, and the
  overcast ambient runs 100 % at the top surface — values land **0.75–0.82 linear before grade**
  (`grade.py` at 5 % soft light moves them ≤ 3/255). **Paint albedo ≈ 0.84,1 tinted through
  `car_paint`** (which is #4C667C, a blue-grey — a *tint* multiplies, so any blue in the map drags
  the car back to grey; **the map becomes neutral white with flat panel shading + dirt** and the
  grey moves to the **set cars only**). This is what gets R10.
- **glass**: linear **0.05–0.09** (near-black), `alpha 1` for the outside surfaces. Four options
  were priced: tint the pane (our method, and the reason the car is pearl-blue), swap to a dark
  lit material, or make one dark **opaque** glass shell. Chosen: **opaque dark glass shell with
  the inner faces as `cabin` (0.06)**; it cannot show the street through the cabin, so the second
  body (§2.5) and any poke-out stay margin-only, not show-stopping.
- **sills**: dirt along the rocker (the grey-blue car reads 0.147/0.258/0.407 today: that *is*
  sky reflection of a white car under a blue sky; the new value is measured after the first full
  build and the dirt is what carries "used" without gloss).
- **no PBR metal, no reflectance > 0, roughness 1, no clearcoat** — era rule, I3/G-PURE.

### 4.4 The poses (the actual head-fix)

- **`Seat` clip** in `kit/cast_export.py` (the live exporter; `scratch/cast_export_local.py` is a
  copy — confirm which one `build.sh` uses before editing, it calls `scratch/cast_export_local.py`
  at line 37): hips lowered **0.27** (hip offset, not a scale), thighs +78° forward, shins −72°
  (knees bent under the dash), torso 4° back, **head −9° back** (chin over the chest: the
  "relaxed behind the wheel" posture of a 2004 cutscene), hands at 10 and 2.
- **Hands are overridden:** `scratch/cast_export_local.py:175-178` sets every arm bone to (0,0,±3)
  *after* the clip — so the Drive clip's arm keys are dead and no pose has ever had hands on a wheel.
  The override **stays** (it is what keeps the low-poly arms from swinging like blades); the
  `Seat` clip's arm intent goes in *before* it, and the silhouette question is then: the
  reference shows *no arms at all* (dark glass). Do not chase arms.
- **`driver` has the v1 head, and that is correct.** The live `scratch/cast_export_local.py` builds
  every actor with no `v2=` argument (line 298: `driver`, height 1.76), so only carl — which the
  *other* exporter (`kit/cast_export.py:279`) builds with `v2=C.V2_CARL` — carries the +704-tri v2
  head. `evidence/cast-atlas.txt` agrees (carl 3300 in this build's log). **The head fix belongs in
  the shared seated pose, not in the driver's head.** Do not "upgrade" the driver's head in this
  pass: it changes the film's cast for reasons unrelated to the roof, and breaks I5.
- **`blocking.py`**: clamp `k` to 1.0, flip the seated offsets to **world** space (they are
  currently a world-space `+0.34` applied to a yawed car — `_87` §2.6), driver at the **RHD**
  seat, walker (carl) path ends at the **east** flank (§4.2, door there), `man_visible` false from
  the frame `k` reaches 1, `driver[f]` true from the same frame — no overlap, no pop.
- **`edit.tsx`** `Driver()` reads its seat offset from `blocking.json` (one source), and the
  car is placed at the body's **new origin rule: origin = centre of the wheel contact
  rectangle**, so `z = 0` still means "wheels on the road" and `CAR_H` becomes 0.99 (wing) for
  the gate boxes.

---

## 5. Work order

Serial, one file at a time; each step ends with its instrument shown red or green, and the step
before it is not begun until that instrument is written.

1. **I4 first.** Make two `build.sh` runs byte-identical (or record why not). Until it is, every
   "unchanged" claim below is unverifiable. — `build.sh` owner (other session): coordinate.
2. **Instruments.** `kit/coupe_landmarks.py` (R1), `kit/car_audit.py` (R3/R4: open edges, parts not
   touching), `kit/_coupe.py` (R5/R6/R7/R8/R9/R10 on the decoded master). Show each **red on the
   18:27 master** and on `car.glb`. No source change until that table is in `evidence/`.
3. **`car.forma`** — rebuild to §4.2, in this order: body silhouette + arch cuts → glass shell +
   cabin → trim (bumpers, seams, handles, grille, sills) → lights → wing → wheels 12-sided.
   `forma eval --strict` must pass after every part.
4. **`kit/textures.py`** — `car_paint` neutral white with panel shading and sill dirt (the grey
   moves to a new `car_paint_dark` for the two set cars). `kit/uvbake.py` unchanged.
5. **`kit/street.py`** — `parked_car()` builds the same part (I8); re-run → `set.forma`,
   `scene.json`, `lint.txt`.
6. **`kit/cast_export.py` / `scratch/cast_export_local.py`** — `Seat` clip; measure the hip and
   the crown before touching the car's seat height (the 0.005 m margin in §4.1 must be measured,
   not assumed).
7. **`kit/blocking.py`** — clamp, RHD, east-side path, visibility flags.
8. **`edit.tsx`** — seat offset from blocking, car origin rule, `CAR_H`, driver material/placement.
9. **Full build**, then all instruments on the delivered master.

---

## 6. Verification

| | what | pass |
|---|---|---|
| **V1** | `forma eval --strict`, `inspect --json`, `lint --json` on the new car | exit 0; 0 errors; extents R2 ±0.02 |
| **V2** | `kit/car_audit.py` | R3, R4 |
| **V3** | `kit/_coupe.py` on the delivered master | R6, R7, R9, R10 |
| **V4** | `kit/gate.py` | **15/15**, and `fmt` still 900/30/silent |
| **V5** | three `glance` reads at 1:1 (shot 1, 2, 3) + the R1 overlay | recorded verbatim; R5 answered by the reader, not by me |
| **V6** | two builds, 10 frames + master sha256 | I4 |
| **V7** | before/after contact sheet, same frames, same crop | in `evidence/` |

Every V number is written into `evidence/` as a file; the report quotes the file, not memory.

---

## 7. Known tensions and decisions I cannot make for you

### 7.1 The build is not reproducible today

An independent session ran `build.sh` twice from the same source at 16:51. Both runs report
**gate 15/15**, and **all 900 engine frames differ** (`diff engA engB` = 1428 lines; the same for the
graded frames). Some of that is the concurrent `media/car.glb` rewrite at 17:09, but not all of it:
the first three frames differ while every input should be frozen. **I4 is currently a claim, not a
fact**, and this pass will produce no trustworthy "only the car changed" evidence until it is fixed.

### 7.1b Ownership — stated as a rule, not a hope

> **You own `car.forma` and `build.sh` exclusively.**

No other session edits either file while this pass runs. That is what makes I4 (step 1) and I8
achievable at all: the build chain cannot change under a reproduction test, and the car cannot
change under the instruments. `PLAN-shot4-dashcam.md` and every other live session take the car
**read-only** until this plan's §6 V1–V7 are on disk. Conflicts go to the owner, not into a merge.

### 7.2 Two sessions, one `car.forma`

`PLAN-shot4-dashcam.md` (shot 4, two men, bonnet camera, 34 s runtime) and this plan both rewrite
the car. They cannot be built in the same window. Recommend: **this plan lands first**, shot 4
re-measures its §2.4/§2.5 against the new file.

### 7.3 `PLAN-shot4-dashcam.md` §2.4 says "there is no cabin volume to sit in"

That was true of the frame-cabin. The coupé gives it a real volume: **1.22 m** of glass
(1.35 underside of roof − 0.13 floor) against a crown at 1.342, i.e. 7.9 mm under the roof.
For the bonnet camera that is very tight headroom — read as a **problem for shot 4's framing**
at 18–20 mm, not for this plan.

### 7.4 "Silhouette only" vs the bonnet camera

Recorded here because it will collide at shot 4: the reference's silhouettes are **dark glass**,
the street's own key backlights them. At 234 px of head that is a feature; at the 2 m bonnet
distance the same choice makes two nearly-black heads. Decided in `_87`; not re-litigated here.

### 7.5 The reference cannot be traced exactly

§2.3: at h/L 0.311 the car cannot seat two men. The plan builds **the reference's shape at a
height two men need**, and says so, rather than shipping a correct-looking car with a head through
the roof (today's fault) or a lying "traced" claim.

---

## 8. Out of scope

- Shot 4 itself, its runtime change (900 → 1020 frames), and talking/mouth animation — `_87`.
- The v2 head geometry (I5) and every other actor.
- The street beyond the parked set cars' silhouette.
- Sound.
- Gloss, clearcoat, PBR metal (era rule).
- Arms and hands in silhouette (the reference shows none).

---

## 9. Stop criteria

Stop and report, do not improvise, if any of:

1. I4 is not fixed and no "only the car changed" proof can be given.
2. R6 cannot reach 0 changed pixels in the roof window with the crown clearance from §4.1 — the
   roof height then has to go back to the owner, not be quietly raised.
3. A `forma eval --strict` part cannot be closed without a mesh that fails R3.
4. The car exceeds 5 000 tris (§4.1 budget) or the build exceeds 15 min (I7).
5. A gate in I2 goes red for a reason unrelated to the car.

---

## 10. Recorded (so the omissions read as decisions)

- **Height 0.77, not the reference's 1.40** — §4.1; the reason is measured and the alternative is
  anatomically wrong.
- **Both arithmetic errors in the interview are struck:** the 0.57 m seat-width figure (should be
  0.45 m shoulder, 0.94 m for two) and the inverted "pan lower = crown fits" (false: pan 0.24 is
  the floor of what fits). The plan uses the corrected numbers, and the corrections are visible.
- **The reference's gloss is rejected** and the reason is a film rule; the opposite was offered and
  refused ("our films surface is fine").
- **The reference's two silhouettes are kept** — that is what closed Q3/Q4.
