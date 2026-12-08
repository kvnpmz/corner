# SPEC & PLAN — environment

Status: **specification, not code.** No source was changed this session. This file is the only
write. The **specification (§3–§4) is the source of truth**; §5 (implementation mapping) and §6
(verification) are derived from it. If implementation and spec disagree, the spec is amended first
and the amendment recorded here — code is never the silent authority.

Target tree: `/workspace/work/2026-12-06-gta-sa-corner/`.
Frozen baseline: the 07:03 master, `out/master.mp4`, 900 frames / 30.000 s, silent, all six gates
green (`evidence/measure.txt`, 07:03). `evidence/measure.json` is stale (17:06) and is not a
baseline.

---

## 1. Context (why this spec exists)

The street is legible but thin, and the cause is geometric: the set has no junction.
`kit/street.py:197` lays shopfronts continuously from y −52 to 180 on both sides, and
`kit/street.py:208` then paints two 9 m asphalt strips across the road at y 99.2 and −33.0 with no
gap in the facade line — the "cross streets" run under the buildings. Nothing stands between the
near kerb and the vanishing point, so the eye travels from a shopfront across empty pavement and
off the end of the street into pale haze.

This spec therefore describes **a street that reads as a corner block with depth**, not a list of
edits. How that is achieved is an implementation decision (§5 gives the chosen route).

## 2. Faults this spec is answering (evidence)

| id | fault | evidence |
|---|---|---|
| F1 | no corner; cross streets are paint under the facades | `street.py:197` continuous facade loop; `street.py:208-214` asphalt at y 99.2, pavements at x ±21.5 behind the ±8.55 facade |
| F2 | the far end dissolves instead of terminating | far terraces 3.6→2.4 m (`street.py:221-228`) in pale stucco against a pale horizon; horizon 0.434–0.441 with no silhouette (`measure.txt`) |
| F3 | nothing between kerb and horizon | inventory: 5 lamps, 3 hydrants, 4 bins, 3 meters, 2 tyre stacks, 1 ramp, 9 poles, 7 palms (`street.py:238-306`); no parked car, no second figure, no recessed storefront, no roof clutter |
| F4 | visible facades are single planes | `facade()` = one 5 m box + 3 cm proud window card + 6–7 cm proud signband (`street.py:91-140`); shot-1 left wall is one surface over ~⅓ of frame |
| F5 | foreground is bare | shot 3 ≈45 % asphalt with no kerb detail, marking or parked car |
| F6 | blocking assumes a straight street | `src/scene.ts` man at x −7.25, y −78.0; car stops in the roadway, departs straight down-street in `edit.tsx` |

Baseline numbers (07:03 master): flat 0.261–0.458 · sat 0.398–0.416 · sky steps 2.2–2.4 ·
subject 0.234–0.376 where present (4 of 6 frames) · horizon 0.434–0.441 where visible · palette
worst ΔE 10.2 · sky share ≈38 % / ≈7 % / ≈38 %.

---

## 3. Requirements (observable, numbered, testable)

Each requirement states a property of **the delivered film**, not of the source. "Wide" = shots 1
and 3; "medium" = shot 2. `frames` = the master's sampled frames 0/180/360/539/719/899.

### R1 — The street has a junction
From both wides, a side street meets the main street within the visible street. The facade run is
interrupted by **≥ 8 m** at the junction, and **no facade geometry crosses it**.
*Acceptance:* `scene/scene.json` contains a gap ≥ 8 m in `placed` blocks of kind `block` at the
junction y, and no block bbox overlaps the junction strip; frame 0 and frame 719 show an opening
in the facade line on both sides.

### R2 — The near corner is chamfered, not a right angle
The near corner building presents a shopfront face cut at **50–70°** to both street faces, carrying
at least a door and a window, reachable from the corner pavement. No unbroken 90° vertical corner
edge is visible from either wide; the medium shows the door on the chamfer at an angle.
*Acceptance:* geometry in `scene.json` shows a chamfer face whose normal is within 10° of the
corner bisector and whose width is 1.8–3.2 m; frames 0 and 360 show the door on that face; the
90° edge appears in no delivered frame.

### R3 — The far end terminates on a mass, not on haze
From both wides, the last visible built mass at the end of the street is **distinguishable from the
sky immediately above it by ≥ 12/255**, and at least one vertical silhouette (building edge, pole
or palm) stands at or beyond the horizon.
*Acceptance:* far-mass contrast measured on frames 0 and 719 (far-building mask vs the sky directly
above it) ≥ 12/255; horizon stays 0.42–0.62 where visible.

### R4 — The street is layered in depth
Both wides carry at least **three depth bands** — near (<10 m), mid (10–30 m), far (>30 m) — each
containing at least one vertical object (facade return, pole, palm, car, furniture), and the shot-1
band holds **≥ 15 distinct props** (the aesthetic spec's number).
*Acceptance:* a depth tally from `scene.json` + camera frusta, and ≥ 15 distinct prop kinds in the
shot-1 band; verified on frames 0 and 719.

### R5 — Composition: set vs sky
Sky share is **45–50 %** in both wides; horizon is **42–62 %** wherever visible; the medium's
subject is **35–50 %** of frame height (the horizon may be occluded); camera drift ≤ 2 px.
*Acceptance:* per-shot sky share and horizon from the frame vector; `G-FRAME` true; measured drift
≤ 2 px.

### R6 — Visible facades have relief
Over the visible ~40 m, no eye-height facade plane is unbroken for more than **1.2 m**, every
shopfront has a recess of **≥ 0.10 m**, and awnings are carried on brackets rather than floating.
*Acceptance:* geometry check in `scene.json` (recess depth, pilaster spacing); shot-1 `flat` no
worse than the baseline's worst shot (0.458), with a target **−0.02** on shot 1; lint z-fight = 0.

### R7 — Vehicles are parked, and the hero car is at the corner
The hero car stops **parked at the kerb, 4–8 m from the chamfer**, wheels within 0.30 m of the
kerb, none in the travel lane. **≥ 2** additional parked cars exist in the visible street.
*Acceptance:* `scene.json` positions; no vehicle bbox intersects the road centre band; frames 0/719
show the parked hero car; `G-PAL` worst ΔE ≤ baseline 10.2.

### R8 — The foreground is occupied and legal
In both wides, the bottom third of frame contains **≥ 3 distinct set elements** besides road
surface, and **no object stands in the traffic lane**. Everything stands on pavement and the lint
reports 0 floating parts.
*Acceptance:* frame inspection (bottom third), prop x-positions relative to the kerb in
`scene.json`, `scene/lint.txt` floating = 0.

### R9 — Foliage is skyline, at more than one depth
Palms exist at **≥ 3 depth bands**, none inside the top 40 % of frame, none in front of a camera.
*Acceptance:* frame-vector `sky_steps` ≤ 12/255 and unchanged sky slices; palm positions vs camera
frusta in `scene.json`; foliage ΔE ≤ 12.

### R10 — The story geometry is on the corner
The man stands on the corner pavement **within 3 m** of the chamfer door, and the car enters,
parks, and departs **round the chamfer** inside shot 3's existing 270 frames. Beat timing
(0–330 / 330–630 / 630–900) is unchanged.
*Acceptance:* `src/scene.ts` coordinates vs the chamfer geometry; frames 400 (man at the door) and
719/800 (car rounding the corner) inspected; shot boundaries unchanged at 330 and 630.

---

## 4. Invariants — must hold before and after, not negotiable

| id | invariant | check |
|---|---|---|
| I1 | 720×1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, no audio | `G-FMT` |
| I2 | G-FLAT ≤ 0.68 · G-SAT ≥ 0.30 · G-SKY ≤ 12/255 · G-PAL ≤ 12 | `scripts/gates.py` |
| I3 | no new materials or texture maps; the 15 set materials and existing cards only | `tex/manifest.json` unchanged; `SET_MATERIALS` unchanged in kind |
| I4 | cast untouched (`kit/cast.py`, `media/cast/*`, tris 2286, head 1/6.87, feet 0.0000) | `G-CAST`, `evidence/cast.txt` |
| I5 | owned files untouched: `src/textures.tsx`, `kit/composition.py`, `kit/measure.py`, `kit/cast.py`; no writes to `out/`, `media/`, `tex/`, `scene/` by the plan author | file mtimes / `git status` |
| I6 | 18–22k box triangles (from 10,152); lint 0 floating, 0 z-fight; build under 15 min | `scene/lint.txt`, build log |
| I7 | no Rockstar asset, name, logo or copied layout; no readable lettering on screen | `G-PURE` |

**Out of scope by specification:** cast performance, time of day, weather, interiors, grade,
encode, sky image, shot count, story beats, the street beyond the visible 40 m, and any new
location. These are *not* open to implementation judgement; a proposal against them is a spec
change, which is a separate decision.

---

## 5. Implementation mapping (derived, not the authority)

Seven work items, ranked by the requirement they buy. This is the chosen route, not the
specification; an implementer may substitute a route that satisfies the same requirement, and must
record the substitution here.

| # | work item | files | serves |
|---|---|---|---|
| C1 | cut a ~9 m junction in the facade run at the corner; extend kerb round the radius; corner pavement wedge; stop line and crosswalk | `kit/street.py` | R1 |
| C2 | chamfered ~60° corner shopfront: cut face 1.8–3.2 m with window, door, signband, plinth, parapet that turns the corner | `kit/street.py` | R2, R10 |
| C3 | far side of the junction: low corner block 3.4–4.2 m set back 3–4 m, short side-street run, lower terrace behind — **with a darker far surface so R3's contrast is met** | `kit/street.py` | R3, R4 |
| C4 | re-stage the three cameras on the corner; car pulls out and rounds the chamfer; sky share 45–50 % by tilt and low far corner | `src/scene.ts`, `edit.tsx` | R5, R10 |
| C5 | facade depth on the visible 40 m: 0.30–0.35 m shop-window recess, 0.12 m door recess, pilasters, bracketed awnings, stepped parapet, roof clutter below the roofline | `kit/street.py` | R6 |
| C6 | hero car parked at the kerb 4–8 m from the chamfer; 1–2 parked set cars built from boxes with existing maps (`car_paint` is already declared) | `kit/street.py`, `edit.tsx` | R7 |
| C7 | kerb and foreground dressing (bollards, railing, crates, meter bank, drain grates, painted kerb line, no lettering) and foliage at 3 depths | `kit/street.py` | R8, R9, R4 |

**Ownership gate for implementation:** `kit/street.py` must be free of other sessions before it is
edited; `src/textures.tsx`, `kit/composition.py`, `kit/measure.py` and `kit/cast.py` are not
editable at all. If any work item needs a new surface map, the item is blocked, not the invariant
relaxed.

---

## 6. Verification protocol (spec → evidence)

1. **Probe before build.** Each requirement is checked on the three representative frames at 540×960
   through the real chain; no full build to answer a look question.
2. **One requirement at a time.** A work item is *kept* only when its requirement's acceptance
   passes **and** every invariant still holds. A change that improves R3 while breaking I2 is
   reverted; a change that improves nothing is reverted.
3. **Traceability.** Every kept item records: requirement id, before/after value of the acceptance
   measure, and the file diff that produced it. A requirement with no evidence is not met.
4. **Master check.** `python3 scripts/gates.py out/master.mp4` prints `"pass": true` on all six
   gates; `scene/lint.txt` reports 0 floating / 0 z-fight; box tris 18–22k.
5. **Hand-check.** R1, R2, R4, R8, R10 are partly geometric/judgement measurements; they are
   verified on named frames, not asserted.

| req | instrument | before → pass condition |
|---|---|---|
| R1 | `scene.json` gap + frames 0/719 | 0 m gap → ≥ 8 m, no facade crossing |
| R2 | `scene.json` chamfer face + frames 0/360 | 0 chamfers → 1 face at 50–70°, door visible |
| R3 | far-mass contrast on frames 0/719 | near-zero → ≥ 12/255 |
| R4 | depth tally + prop count | 1 band / sparse → 3 bands, ≥ 15 props in shot-1 band |
| R5 | sky share, horizon, subject, drift | ~38/7/38 % → 45–50 % wides; horizon 0.42–0.62; subject 35–50 % medium |
| R6 | shot-1 `flat`, geometry recess check | 0.458 worst → ≤ 0.458; shot 1 −0.02; recesses ≥ 0.10 m |
| R7 | `scene.json` vehicles + `G-PAL` | 1 moving car → 1 parked hero + ≥ 2 parked; ΔE ≤ 10.2 |
| R8 | frame bottom third + lint | bare road → ≥ 3 elements; floating = 0 |
| R9 | `sky_steps`, palm positions | ≤ 12/255; palms in ≥ 3 bands, none top 40 % |
| R10 | `scene.ts` coords + frames 400/719 | man ≥ 3 m from door → ≤ 3 m; car rounds chamfer; cuts at 330/630 |

---

## 7. The one thing most likely to make this spec fail

**R3 does not become true just because C1–C3 are built.** Fault F2 is a *value* problem before it
is a geometry problem: pale stucco in front of a pale grey-blue horizon has near-zero contrast,
which is why the street greys out today — and why no gate flags it (`horizon` measures where sky
ends, not whether anything there is legible). A perfect junction and a far corner block painted in
`stucco_lit`/`stucco_warm` and lit by the same key at the same distance will dissolve exactly like
the current terraces. The session then returns all six gates green, a busier frame, and no answer
to F2 — and the next session responds by adding more props.

R3's 12/255 is the guard. Measure it on frames 0 and 719 **before** building C5–C7; if it fails,
the fix is a darker far surface plus a foliage silhouette (C7), not more geometry. This is the one
requirement whose evidence must exist before the rest of the plan is considered meaningful.
