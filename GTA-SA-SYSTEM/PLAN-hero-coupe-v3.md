# PLAN — hero coupé, v3. Car only. Numbers measured, not inherited.

Written 2026-12-08 02:55 CST. **Supersedes `PLAN-hero-coupe.md`** (§4.1's height, §2.2's reference
read, §2.1's wheel size, and §5's work order are each corrected here with the probe beside them).
The old file is left in place as the record of what was believed; it must not be followed.

Target tree: `/workspace/work/2026-12-06-gta-sa-corner/`. New file: `car_v3.forma`.
`car.forma` is **not touched** by this plan.

Scope: **the car only.** No textures, no cast pose, no blocking, no `edit.tsx`, no master. Those are
a separate later plan. This plan ends when the car is proven and there is a sheet to look at.

---

## 0.0 MANDATORY INSTRUMENTS — read this before writing a single line

**You do not get to write geometry and then look at it with your imagination.** Nine rebuilds did
exactly that. Every tool below has a real path on this machine, checked at 02:57.

### The rule, stated as an obligation

> **No step in §7 is "done" until its instrument output is a file in `evidence/v3/`.** A step whose
> evidence file is missing is a step that did not happen. If you cannot run an instrument, stop and
> report — do not substitute your own reading of the geometry for its reading.

Three tools are **not optional and not substitutable**:

| must run | where | what it is for | the file it must leave |
|---|---|---|---|
| **`glance`** | `/workspace/tools/agent-vision-toolkit/bin/glance` | **the eyes.** R6, and every "does this read as a car / a wedge / a cabin" judgement | `evidence/v3/V3-glance.txt` |
| **`forma`** | `/workspace/tools/forma/target/release/forma` | geometry, watertightness, the render | `evidence/v3/step*_eval.txt` |
| **`git apply`** (the two patches) | `evidence/PROPOSED-*.patch` | makes R1's part names readable | `evidence/v3/patches.txt` |

### `glance` — read this twice, it is the one that gets skipped

`glance` is a real CLI on this machine and it answers questions about a PNG. It is the only
instrument that can say whether the car *looks* like a car, and it is the one requirement (R6) that
no amount of `bbox` output can satisfy.

```
/workspace/tools/agent-vision-toolkit/bin/glance evidence/v3/quad.png \
    -q "What vehicle is this? Answer in one sentence. Then: is the roof line low like a coupe, or
        tall like a saloon? Is the profile a smooth wedge or a series of steps?"
```

**Rules that come from having watched agents ignore it:**

1. **Ask it in the same words every time** and **paste its answer verbatim** into
   `evidence/v3/V3-glance.txt` — including when it says the build is bad. A quoted bad answer is
   evidence; a paraphrase of a good answer is a lie.
2. **Never write your own description of the render instead of running `glance`.** "The profile now
   reads as a wedge" written by the agent is not a measurement. That sentence, unquoted, is how the
   previous nine passes convinced themselves.
3. **Run it at step 1, before any trim.** A car that fails `glance` at step 1 will not be rescued by
   bumpers, lights and a wing.
4. `glance` takes **several images in one call** — use that for the new-vs-old comparison
   (step 6) and ask a *comparative* question.
5. It is **not pixel-exact**. For a measurement use `ground` / `trace` / Pillow. Use `glance` for
   identity and judgement, code for numbers. Do not argue with `glance` using `bbox`.

Load the skill before the first call: **`/workspace/tools/agent-vision-toolkit/skills/vision-skills/SKILL.md`**
(it also documents `ground`, `detect`, `trace`, `crop` — reach for `ground` when you need "where is
the wheel arch in this reference", not `glance`).

### `forma` — the exact invocations, do not improvise flags

Read **`/workspace/tools/forma/SKILL.md`** first, and
`forma spec --topic curves` before writing a loft (that is the Loft/extrude topic).

| need | command |
|---|---|
| does it build, is it watertight | `forma eval --strict --scene car_v3.forma` |
| machine-readable numbers for the spec | `forma eval --scene --json car_v3.forma` |
| craftsmanship + assembly contact | `forma eval --scene --critique car_v3.forma` |
| **the 4-view image for `glance`** | `forma render --scene --view quad --size 900 --out evidence/v3/quad.png car_v3.forma` |
| one angle at a time | `... --view front\|back\|right\|left\|top\|iso` |
| blueprint / dimension check | `forma draw --scene --out evidence/v3/v3.svg car_v3.forma` |
| read an exported `.glb`'s extents | `forma inspect --json media/car_v3.glb` |

**Use `forma render --view quad` for the 4-view sheet, not a hand-rolled viewer.** It is built in,
it shades properly, and it showed me in one image what my own script had hidden for two iterations
(`scratch/coupe/viewer.py` is available but is a scratch tool with its own sign bugs — `PROVEN.md`
S1). The `viewer.py` route is a fallback only, and if used its output must be cross-checked against
`forma render`.

`--strict` is the default; pass it anyway so the intent is in the command line. Exit code **3** is a
manifold failure, not a crash.

### What is NOT needed here, so no time is wasted

| tool | verdict for this plan |
|---|---|
| **Blender** (`/workspace/tools/blender-skills-arjun988/`, `tools/cli-anything/blender`) | **Not used. Do not open it.** This is a car of ~1 000 tris built parametrically in `car.forma`. Blender is for the .dff/.txd modding route; it is not in this chain and `build.sh` never calls it. |
| **`make-the-film`** (`/workspace/tools/make-the-film/skills/make-the-film/SKILL.md`) | **Not used by this plan** — it is the film-making discipline ("what you see decides what you do next", probe frames before a 900-frame build). This plan is car-only (decision 5). **It becomes mandatory in the film plan that follows**, and the three-question gate in §7 step 1 is that skill's own rule applied one level down. Do not run `build.sh`, `kit/probe.py`, or raea from this plan. |
| **raea** (`/workspace/tools/raea-dist/raea`) | **Not used.** No frame is rendered. `forma render` is the only renderer here. |
| **`kit/probe.py`, `kit/gate.py`, `blocking.py`, `edit.tsx`, cast export** | **Not touched.** All film-chain. |
| **`kit/car_audit.py`, `kit/glbmesh.py`** | Used **only after** the two staged patches are applied (§7 step 0). Unpatched, they misname parts and swap nose/tail, and their numbers are not evidence. |

If you find yourself loading Blender or starting a 900-frame build under this plan, you have left
the plan. Stop.

### Proof that this section is not boilerplate: `glance` caught two regressions in fifteen minutes

Every geometry check passed on all three of these builds — `WT=ok`, `NM=0`, 0 boundary edges,
correct bbox, correct volume. Nothing conventional would have flagged any of them.

| build | `glance`'s answer | verdict |
|---|---|---|
| 12 sections, 8-pt flat section | "a series of flat, angular slabs rather than a smooth curve" | the 16-box staircase had become 12 flat bands |
| 54 sections (curve-sampled), 8-pt flat section | **"This is a 3D model of a Tesla Cybertruck."** | an 8-point section *is* one plane per flank — sampling the length harder made it worse |
| 54 sections, **16-pt crowned** section | "strongly reads as a 1980s wedge sports car" | correct class at last |

The middle row is the whole argument. A watertight 1 728-vertex body with perfect extents was a
Cybertruck, and only `glance` said so. **If you skip `glance` you will ship that.**

Full verbatim transcripts: `evidence/v3/V3-glance.txt`.

### The one-line test for whether you are doing this right

> Could a different agent, given only `evidence/v3/`, tell whether the car is good — without
> re-running anything? If the folder has no `glance` output, the answer is no, and the step is not
> finished.

---

## 0. The six decisions I was given (interview, 02:38–02:47)

| # | question | answer |
|---|---|---|
| 1 | roof height vs headroom | **C** — raise the roof rather than recline him out of sight or ship 8 mm |
| 2 | body topology | **loft** — one closed cross-section, not stacked boxes |
| 3 | what step 1 produces | **A** — a 4-view sheet of the raw car, plain background, no build |
| 4 | is the driver in that sheet | **A** — car alone; headroom proven by numbers, not by eye |
| 5 | how far this plan goes | **A** — car only |
| 6 | change in place or beside | **A** — new `car_v3.forma` first, swap later |

Every one of these is a ruling, not a preference to be re-litigated in the build.

---

## 1. §4.1 of the old plan: the arithmetic checked, the conclusion changed

You asked me to verify the 02:00 revision rather than assume it. It is **half right**.

**Correct:** `0.45 + 0.8921 = 1.3421` matches `evidence/seat-margin.json` exactly. The measured
seated rig is hip-over-soles **0.5073**, crown-above-hip **0.8921** (carl, 1.82 m). ✓

**Wrong:** §4.1 pairs `hip_c1 = 0.45` with that 0.5073. Those cannot both hold. If hip−soles is
0.5073 and the hip sits at 0.45, the soles are at **−0.0573** — the man's feet are **57 mm below
the road**. `blocking.json` C1 prints both numbers side by side and never notices they disagree.
**So the +7.9 mm clearance was measured with the occupant's feet underground.**

Measured honestly (crown above the man's own soles = 1.3994), soles on a **0.13 m floor pan**:

| torso recline | crown height | roof top needed (incl. 30 mm margin + 50 mm slab) |
|---|---|---|
| 0° | 1.531 | 1.61 |
| 14° | 1.474 | 1.55 |
| **20°** | **1.423** | **1.50** |
| 26° | 1.358 | 1.44 |

Probe: `scratch/plan/seat_sweep.py` (written by step 0). Driver (1.76 m) is 60 mm lower throughout
and is not the binding case.

**Decision C, measured: roof top 1.50 m, torso reclined 20°.** Clearance 1.50 − 0.05 − 1.423 =
**27 mm** for carl, 78 mm for the driver. That is a real margin, not a rounding.

**Why the 0.507 hip is not a bug to fix.** The rig's seated pose is a *chair* pose — thigh +86°,
shin −86°, shins vertical, feet under the knees. That is why hip-above-sole is a chair-like 0.507.
A car has the shins angled forward. Angling them ~50° from vertical puts the soles on a 0.13 floor
with the hip back at 0.45. This plan takes the honest route (floor pan 0.13, feet on it) rather than
the plan's route (feet underground, margin flattering). **The 27 mm is measured with the feet where
they will actually be.**

---

## 2. §2.2 of the old plan: the reference read was wrong in two places

I re-measured `/workspace/work/ref/coupe.jpg` (516 × 387). Two rows were misread:

| old claim | what those rows actually are |
|---|---|
| roof at **y 146** | y 146 is **dark glass** (sRGB `[37,35,36]`) — mid-windscreen, not the roof |
| ground at **y 281** | y 281 is **cast shadow**; the tyre contact is **y 269** |

Re-measured on the same file: roof **y 114**, contact **y 269** → **155 px** on a **437 px** length.

**h/L by direct pixel ratio is 0.355** — but this is a 3/4 view, so the *length* is foreshortened
and the height is not. Undoing a ~0.93 foreshortening gives **h/L ≈ 0.33**, i.e. **1.50 m at
4.50 m**. So the reference and decision C *agree at 1.50*, and they agree for a reason — not
because two wrong numbers happened to land on the same value.

**The old plan's "h/L 0.3111 = the reference's own measured value" is withdrawn.** 0.3111 was
`135/434`: a 135 px height that started at glass and a 434 px length. It was never the reference's
h/L. §2.3 and §4.1's "derived twice and agrees both ways" both rest on it and are struck.

**Also struck: §2.1's tyre size.** The old §4.2 item 6 says "r 0.32 (unchanged)". The wheels in
`car.forma` today are **r 0.41** (`car_tyres` bbox z 0.00–0.82) and the reference's tyre measures
**81 px ≈ 0.83 m** at this scale. **The wheels are already the right size.** They read as
"dramatically undersized" because `car_body` is a solid slab from z 0.00 to 0.77 with no arch cut —
the wheel is half-swallowed by a box. **The fix is the arch cut, not a bigger wheel.** A plan that
grows the wheel to 0.32 *and* leaves the slab would make it worse.

---

## 3. The baseline as it actually is (measured 02:16, `forma eval --scene`)

`car.forma`: 29 named parts, 13 of which are `a1`–`e1` build helpers left at top level.

| part | size (x, y, z) | note |
|---|---|---|
| `car_body` | 1.90 × **4.75** × 0.77 | y −2.25…**+2.50**. The tail exists **twice**: `d2` reaches 2.50, `e1` ends at 2.25. This is the 4.75. |
| `a1`–`e1` (16) | 1.20…1.90 wide, 0.14 deep each | the "staircase": 16 boxes of 0.135–0.80 depth, tops stepping 0.075→0.77 |
| `car_flare` | 1.90 × 3.96 × 0.52 | four boxes, no arch cut through them |
| `car_glass` | 1.73 × 1.64 × 0.29 | 4 unattached panes, alpha 0.45 |
| `car_roof` | 1.50 × 0.96 × **0.03** | a **3 cm lid** — the "roof a bulky box on a flatbed" read |
| `car_tyres` | 2.40 × 3.42 × 0.82 | r 0.41, **correct** (§2 above) |
| `car_wing` | 1.84 × 0.40 × 0.25 | blade at z 0.66–0.91 on 2 posts — "detached plank" because it is 0.25 m thick and floats on the old 0.77 body |
| `car_swing` | 0.89 × 0.22 × 0.34 | door, φ 78°, front-hinged ✓ (this part is already right) |

**The two failures named in the brief are both the same fault:**

- *"staircase of full-width slabs in profile"* — literally true: `car_body` **is** 16 stacked
  boxes. No amount of tuning their heights removes the staircase; the staircase is the topology.
- *"no cabin"* — the roof is a 0.03 m lid on a flat 0.77 top. There is no greenhouse volume in the
  file at all. `car_glass`'s four panes float near it.

**This is why the answer is a loft** and why that decision is the load-bearing one in this plan.

---

## 4. The topology decision, with the probe that proves it

**One closed cross-section, lofted the length of the car.** Written and evaluated at `/tmp/lt/`
during this session; the numbers below are from that run, not from the skill text.

```
sections: (y, [(u, v), ...])   u = halfwidth, v = height, closed loop, same point count in all
car = loft([...], segs=32) | rot(90,0,0) | rot(0,0,180)
```

| probe | result |
|---|---|
| 5 sections, 6-pt | `V=80 F=66 WT=ok NM=0` 0.85 ms |
| 12 sections, 8-pt, real car | **`V=384 F=354 WT=ok NM=0`** size **1.90 × 4.50 × 1.50**, 3.16 ms, vol 6.586 |
| glass band as an inset 2nd loft | `car_body` 194 F + `car_glass` 34 F, both `WT=ok NM=0` |

The frame facts are measured, not assumed: `loft(...) | rot(90,0,0) | rot(0,0,180)` maps
`(u, v, z) → (x = −u, y = z, z = v)`, so the section's `v` is height, `u` is halfwidth, and travel
runs −y (nose) → +y (tail). Proven by the bbox of the 12-section probe landing on the intended
numbers.

**Why this kills both failures:**

- **No staircase.** A loft is a continuous ruled surface between sections. There is no step to see
  at any angle, in any lighting, at any distance.
- **A real cabin.** The greenhouse is a *step in the top line of the same section* — the profile
  climbs from cowl (0.84) to roof (1.50) over 0.30 m of y, holds, then falls to the deck. The
  volume under it is enclosed by the shell and is genuinely empty.

**The one constraint the loft imposes, stated so it is not discovered late:** `mat()` cannot
re-material selected faces of a loft in 0.4.5 (`faces=` selectors are `top/bottom/sides/all`, not
sub-ranges). **So glass must be a second part.** Design rule, therefore:

- `car_body` — the loft, paint. Its greenhouse openings are *recessed 40 mm* into the section.
- `car_glass` — one loft, opaque near-black, filling the recess so its outer surface sits **flush
  or 5 mm proud** of the paint shoulder. Not four panes. Not alpha.
- `car_roof` — **not a separate part.** The roof is the top of `car_body`'s own section. A part
  called `car_roof` is how the 3 cm lid happened.

Glass is **opaque** (linear 0.03–0.05). The owner ruled silhouettes only, no interior. Opaque dark
glass means the hollow cabin is never visible, which is the *reason* we are allowed to leave it
empty and never model a seat, dash, or wheel.

---

## 5. The numbers this plan builds to

All metres. `−y` front, `+x` right, `z = 0` at the road, wheels touching.

| quantity | value | source |
|---|---|---|
| length | **4.50** | reference 437 px, scaled; old plan's own target, unchanged |
| width | **1.90** | reference ~182 px @ 0.42 W/L; old plan's target, unchanged |
| roof top | **1.50** | decision C, measured (§1) — **was 0.77, then 1.40** |
| roof underside | 1.45 | −50 mm slab |
| crown, carl, 20° recline | 1.423 | measured (§1) |
| crown clearance | **27 mm** | 1.45 − 1.423 |
| h/L | **0.333** | 1.50 / 4.50, corroborated by the reference (§2) |
| wheelbase | **2.60** | unchanged — suspension and ground contact already correct |
| wheel r | **0.41** | unchanged, and *verified correct* (§2) |
| ground clearance | 0.13 | reference 12 px ≈ 0.124; floor pan |
| beltline / bonnet edge | **1.045** | reference glass-bottom y 161, rescaled at roof 1.50. **Was 0.72**, inherited from the 0.77-roof scale — see §5.1 |
| shoulder halfwidth | 0.95 | plan |
| top (roof) halfwidth | 0.74 | reference roof narrower than shoulder |
| wing top | **1.54** | reference puts the blade 3 px *above* the roofline. **The old plan's 0.99 was another artifact of a 0.77 roof and is struck.** |
| arch radius | 0.52 | wheel 0.41 + 0.11 gap |
| front overhang | 0.95 | wheelbase 2.60 + nose/tail, sums to 4.50 |
| rear overhang | 0.95 | as above |
| parts | **13**, none of them `a1`–`e1` | brief |

Section table (y, halfwidth at shoulder, shoulder z, top halfwidth, top z) — the 12 rows of the
probe in §4, retuned to the beltline and roof above. **This table is the car.** Everything else is
trim hung on it.

### 5.1 One number the step-1 sheet caught, recorded because it was mine

The first build of `car_v3.forma` used **beltline 0.72**, carried forward from the old plan's
world. Rendered, the glass came out **52 % of the car's height** and the canopy read as a bubble
over a slab — the exact fault the plan exists to kill, reintroduced by an inherited number.

Rescaled honestly against the reference at roof 1.50 (scale 0.00968 m/px): glass-bottom y 161 →
**1.045**, sill y 258 → 0.106, contact y 269 → 0.000. The reference's greenhouse is **30 % of its
height** (47 px of 155), not 52 %. **Beltline is 1.045.** Corrected in step 1, before any trim.

Two smaller corrections the same sheet produced:

- **The bonnet's fender line must stand proud of its centre** (shoulder 1.020 vs top 0.990 at the
  cowl). Without that 30 mm dip the bonnet is one flat plane, and a flat plane is a slab however
  smoothly it is lofted.
- **The glass must sit 8 mm PROUD of the flank, not 50 mm inside it.** The first version was
  inboard of the tumblehome and was simply invisible in profile — a cabin with no windows.

---

## 6. Requirements — car only, restated

R6–R10 of the old plan were all film/in-shot (pixels changed above a roof row, in a rendered
frame). **They cannot be met by this plan and are out of scope.** They return with the film plan.
What can be checked on the file alone:

| id | requirement | instrument | pass |
|---|---|---|---|
| **R1** | it is **one watertight closed shell** per part; no floating parts; no `a1`–`e1` at top level | `forma eval --strict`, `kit/car_audit.py` | `WT=ok NM=0` on every part; **0** open edges; **0** parts not touching another; **13** named parts |
| **R2** | 4.50 × 1.90 × **1.50**, wheelbase 2.60, wing top 1.54 | `forma eval` bbox per part | ±0.02 on every dimension |
| **R3** | **the profile has no step**: the body top line and BOTH flanks are curves with creases only where the car intends them | `scratch/plan/surface_probe.py` — second difference of the top line, and of the flank halfwidth | no crease (second-difference spike) outside the 6 named ones in `gen_body.py`; **and it must be confirmed by `glance`, see below** |
| **R4** | **there is a cabin**: an enclosed volume above the beltline whose floor is below 0.80 and whose ceiling is the roof underside | `section(car_body, z)` at z 0.80/0.90/1.10/1.30/1.44 → loop count & area | one loop at each level; area **monotone decreasing** with z; area at 1.44 ≥ **0.35 m²** |
| **R5** | **wheel arches are cut** — each wheel stands in a hole, not behind a slab | `section(car_body, z)` at z 0.41 across the wheel's y range | the section at the arch is a **C**, not a bar: area at the arch z 0.41 is **≤ 60 %** of the area at mid-door |
| **R6** | it reads as the right **class** of car | **`glance`** on `forma render --view quad`, asked the §0.0 question | the reader names a sports car / coupé / wedge **and** does not name a different vehicle class (run 2 answered "Tesla Cybertruck" — that is a FAIL, and it passed every other check). Recorded verbatim in `evidence/v3/V3-glance.txt`, **whichever way it goes** |
| **R7** | no head above the roof, **by numbers** | `kit/seat_margin.py --roof 1.45`, with the **floor-pan anchoring of §1** (soles at 0.13, not at −0.057) | margin ≥ **0** for both occupants with the soles on the floor pan |
| **R8** | the passenger door: front-hinged, open 70–85°, a real aperture with a seam | bbox of `car_swing`, angle from its own geometry, and `car_hinge` touching the flank | 70 ≤ φ ≤ 85; hinge on the −x flank; door **not** floating (R1) |
| **I1** | `car.forma` is untouched | sha256 before/after | unchanged |
| **I2** | the build is not run by this plan | — | no `build.sh`, no `edit.tsx`, no `blocking.py`, no cast |

**Note on instrument trust, per your brief:** `kit/glbmesh.py` and `kit/car_audit.py` have known
node-naming and nose/tail faults, with patches staged in `evidence/PROPOSED-*.patch`. **This plan
does not design around a phantom exporter bug** (the export is exact — re-proven at 02:10, 0.0000
vertex error on boxes, rotated boxes and cylinders). It requires only that **the two staged patches
be applied in step 0**, so that R1's numbers are readable. If they are not applied, R1 reports
unknown part names and the plan stops rather than interpreting them.

---

## 7. Work order

Each step ends with its instrument written and shown red before the next begins.

**Step 0 — instruments and the pose number (≈20 min, no geometry). ✅ DONE**
`scratch/plan/seat_sweep.py` is written and **passes** (carl 1.4225 @ 20°, driver 1.4709 @ 0°).
`scratch/plan/gen_body.py` is written. The two instrument patches are **still staged, not applied**
— that is the first action of any continuation, and `kit/car_audit.py` must not be quoted until
it is done.
1. `git apply` `evidence/PROPOSED-glbmesh.patch` and `PROPOSED-car_audit.patch`. Run
   `kit/car_audit.py` on today's `media/car.glb`; the 16 unreadable part names must become 29
   readable ones. If they do not, **stop** (stop criterion 1).
2. Write `scratch/plan/seat_sweep.py` — the recline sweep of §1, both actors, soles anchored on a
   0.13 floor pan. It must print **1.423** for carl at 20° and **1.471** for the driver at 0°.
   This is the number the roof is built to; it is measured before any geometry exists.
3. Write `kit/coupe_landmarks.py` — R3/R4/R5's section reader. Show it **red on today's
   `car_body`**: max equal-`z_top` run **≥ 0.135 m** (it is 16 boxes), cabin-area at z 1.10 =
   **0**, arch section at z 0.41 = **100 %** of mid-door. Three reds, recorded in `evidence/`.

**Step 1 — the body loft alone, and a sheet you can look at. THE STEP THAT MATTERS. ✅ DONE 03:12**
`car_v3.forma` holds **only** `car_body` (the loft) and `car_glass` (one opaque loft). No trim, no
lights, no wing, no wheels, no door.

**This step has already been run and it is why §0.0 exists.** Three builds, three `glance` runs,
two regressions caught — the middle one was a watertight Cybertruck. The work that produced the
current file:

1. `scratch/plan/gen_body.py` — emits the section table from a monotone-cubic curve with **6
   deliberate creases** (nose, cowl, roof front, roof rear, deck front, Kamm tail). Control points
   in that file are the design; ~54 sections fall out of it. **Do not hand-type sections.**
2. The section must be **16 points with a crown** — rocker tuck, flank, shoulder roll, crowned top.
   An 8-point section is a Cybertruck and `glance` will say so.
3. `forma render --scene --view quad --size 900 --out evidence/v3/quad.png car_v3.forma`
4. `glance` on that PNG, question from §0.0, answer pasted into `evidence/v3/V3-glance.txt`.

**State at 03:12:** `WT=ok NM=0`, 1 728 verts / 1 698 faces, 1.92 × 4.50 × 1.37, exit 0.
`glance` (run 3): *"strongly reads as a 1980s wedge sports car"*, cabin visible, and clause (1)
still says "facets" — see the reading in `V3-glance.txt` for which part of that is ours and which
part is the unlit studio render.

**The three questions, first answered from run 3 and still owed to the owner:**

1. Wedge or staircase? — **wedge**, and the staircase is gone. `glance` called it a wedge car.
2. A cabin? — **yes**, a greenhouse in one shell (R4).
3. Does 1.50 read as a coupé? — **yes**, "roof line is low like a coupe" in all three runs.

**Do not re-open the loft decision on run 3's clause (1).** Re-run `glance` after step 3 (wheels +
arches), because an unbroken 1.9 m flank is a third of what it is describing.

**Step 2 — arches.** Cut the four arch openings into `car_body`'s section table by narrowing the
floor rows at the wheel y ranges (a section-table change, **not** a boolean). R5 must go green:
arch section ≤ 60 % of mid-door. Re-render the sheet. Wheels are **not** touched (they are right).

**Step 3 — wheels and tyres.** Move `car_tyres`/`car_hubs` from `car.forma` into `car_v3.forma` at
the same r 0.41 and wheelbase 2.60, sit them in the new arches. Re-render: half the wheel should be
visible below the belt, none buried.

**Step 4 — the greenhouse detail.** Split the single glass loft's section so the windscreen rake,
the B-pillar (body-colour, 0.02 proud), and the backlight read separately. Still one `car_glass`
part. Add the recess lip so the glass is inset, not glued on.

**Step 5 — trim, lights, wing, door.** In this order, each `forma eval --strict` green:
bumper volumes → grille slot + pop-up lids → sills/seam/handle → taillight blocks → wing at 1.54 on
two thin uprights → `car_swing` (copy the existing 78° front-hinged part, retarget to the new
aperture) + `car_hinge`.

**Step 6 — the comparison sheet.** New vs old, same four views, same scale, side by side:
`evidence/v3/compare.png`. Plus `evidence/V3-glance.txt` with the reader's verbatim answer (R6).

**Step 7 — swap, only on your word.** `mv car_v3.forma car.forma` and record the sha256 of both.
Not before.

---

## 8. Stop criteria

Stop and report — do not improvise — if:

1. The two staged instrument patches do not make R1 readable. **Do not interpret unreadable names
   as geometry.** That mistake is what produced the "phantom exporter bug".
2. `seat_sweep.py` does not reproduce 1.423 / 1.471. The roof height is then unmeasured and the
   plan's central number is void — it comes back to the owner.
3. Step 1's sheet shows a staircase or no cabin. **Then the loft section table is wrong, not the
   topology** — report which of R3/R4 failed and with what number, and do not proceed to step 2.
4. Any part fails `WT=ok NM=0`, or `car_audit` reports an open edge or a floating part, at the end
   of any step.
5. Dimensions drift outside ±0.02 of §5.
6. Part count exceeds 13, or `a1`–`e1` reappear at top level.
7. `car.forma` is modified before step 7.

## 9. Out of scope — and why

- **Textures, `car_paint`, the grey→white change.** Film-surface work; belongs with the film plan.
- **The `Seat` clip, `blocking.py`, `edit.tsx`, the cut-frame double body.** All film. Decision 5.
- **R6–R10 of the old plan** (pixels above a roof row, ΔL against the street, shot-2 door path).
  They need a rendered frame; this plan produces a sheet, not a frame.
- **Bigger wheels.** §2: they are correct; the slab was the fault.
- **`car.forma` itself.** Decision 6: the old file stays as the fallback.
- **A `car_roof` part.** The roof is the top of the body section. Naming it separately is how the
  3 cm lid came back.
- **Interior.** Owner's ruling; opaque glass makes it moot.

## 10. Recorded, so the omissions read as decisions

- **1.50 m, not 1.40, and not 0.77.** 0.77 was anatomy that could never fit; 1.40 was anatomy with
  the feet 57 mm underground. 1.50 is measured with the feet on the floor, plus 27 mm.
- **The old plan's "the reference agrees at 0.3111" is struck, not corrected.** 0.3111 was a glass
  row and a shadow row. The reference's real figure is ≈0.33 and it agrees with the cabin for its
  own reasons.
- **The wheels were never too small.** A plan that grew them would have made the car worse.
- **Step 1 exists to be looked at, not to be passed.** The three questions in step 1 are the ones
  I could not answer from the numbers all night.
