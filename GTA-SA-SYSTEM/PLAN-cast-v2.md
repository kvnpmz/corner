# SPEC & PLAN — cast v2: the main character

Status: **specification, not code.** Written from an interview, 2026-12-07 12:27 CST.
No source changed. The film tree was read only.

- **§3 (requirements) is the source of truth.** §5 (work order) and §6 (verification) are
  derived from it. If implementation and spec disagree, the spec is amended first and the
  amendment recorded here — code is never the silent authority.
- Read §3 and §4 and you can stop. §0–§2 say why, §7 says what is out of scope.

Target tree: `/workspace/work/2026-12-06-gta-sa-corner/` — **read-only for this pass.** Copy
`kit/cast.py` and `kit/cast_export.py` to a scratch tree, iterate there, land one reviewed diff.

---

## 0. What the user asked for, in their words

| the user said | what it means for the work |
|---|---|
| "the face is the weakest part" | the face is the primary target, the body secondary |
| "the body is perhaps not quite the correct proportions" | proportions, not detail |
| "we should focus on the main character" | **carl only**; the other four actors are out of scope |
| "shape yes too" | free to change the mesh, not just the paint |
| "it can do it [move the camera closer]" | shot framing may change |
| "the style I'm looking for is the style of the main character" | `ps2_refstyle5`'s cast is the target |
| **"doesn't look like a 2004 game character, looks like a person"** | **the failure is realism, not ugliness** |
| **"too generic, it should look like faces from the ps2_refstyle videos"** | **needs a designed, authored face — not a default one** |
| "if it even looks like one of the faces from the beach still, that would also pass" | the floor is low: readability, not beauty |
| "we don't have to chase the San Andreas face" | frame 09 is retired as a target |

The one sentence that governs everything: **our face reads as a plausible modern person; the
target reads as a deliberately authored 2004 game character.** The gap is *design*, not
realism and not detail.

---

## 1. Target: two tiers, both from `ps2_refstyle`

**Ideal — `ps2_refstyle5`** (`/workspace/ref/ps2_refstyle5.mp4`, 960x720, 30 fps, 71.0 s; the
diner sequence). Three characters, all on-style, which is why this is the better target than
`ps2_refstyle4` (whose side characters differ from its hero). Frames pulled at 4/5/14/18/30/40/
42/54 s into `work/2026-12-07-cast-v2-audit/r5/`.

**Floor — `ps2_refstyle2`, the night-beach-dancing shot** (7.108–8.488 s;
`work/2026-12-05-ps2-style/frames/ps2_refstyle2-7.11.png`). The user's ruling: **if our face
reads about as well as these, the pass has passed.** These people are ~120 px tall in a
512-wide frame with dark features on lit skin — plain, readable, convincing. Reaching this is
enough; matching `ps2_refstyle5` is the stretch.

**Explicitly not targets:** Grand Theft Auto: San Andreas frame 09 (`refs/ref/frames/09-…`),
and `ps2_refstyle4`'s side characters.

---

## 2. Baseline measured (what the pass is judged against)

All timestamps are the session's own (started 09:23 CST). Instruments: `work/2026-12-07-cast-v2-audit/`.

### 2.1 The cast source is stable

`kit/cast.py` md5 `73cda7d209d0717108de50f5c8d44785`, mtime 07:42:33 — **unchanged at 12:27**,
so every mesh number below is current.

### 2.2 The master rebuilt under the session

| master | md5 | mtime | `gates.py` |
|---|---|---|---|
| A — every §2 number below comes from this one | `acecaa252d19ca352cbde8d1f9532b76` | 07:54:38 | 6/6 at **09:33**; palette worst ΔE 11.9; subject 0.225/0.225/0.396/0.400 |
| B — now on disk (the other session's rebuild) | `3822bd662901abcc21b2e2880ad40529` | 11:01:53 | 6/6 at **11:38**; palette worst ΔE 10.9; subject 0.287/0.410/0.413 |

Both pass. **The fresh session re-runs `gates.py` on whatever master exists at its start** and
treats that as the film baseline. The **cast** baseline (§2.4–2.6) is what this spec acts on and
it did not move.

### 2.3 The head's pixel budget — the constraint everything else answers to

Measured from decoded master frames (crown-and-vest landmarks, two independent methods):

| shot | figure height | head height | an iris (12 mm) | a 1.5 mm edge |
|---|---|---|---|---|
| 0 (wide) | 283 px = 22.1 % of frame | **~40 px** | ~1.9 px | 0.23 px |
| 360 (medium) | 485–503 px | **~61–72 px** | ~2.8–3.3 px | 0.35–0.41 px |
| 539 (medium) | 500–511 px | **~57–73 px** | ~2.6–3.4 px | 0.33–0.42 px |

Head height carries ±10 % uncertainty between the two landmark methods; treat "40 px in the
wide, ~65 in the medium" as the fact.

Comparison: `ps2_refstyle5`'s characters get **~330 px**; the beach floor gets **~120 px**.

**Consequence, and it is the reason the camera is in scope (§3 R6):** at 40–65 px the face is
2–9 px of detail. Our head is **3–8× smaller than the beach floor** and **5× smaller than the
ideal**. Face work cannot be seen until the head is bigger on screen. This is not an
inconvenience — it is the binding constraint of the whole pass.

### 2.4 Body: girth is right, depth is wrong

Convex-hull girth, circle-corrected, against the mean adult male (1.82 m, average build):

| landmark | ours | reference | verdict |
|---|---|---|---|
| chest | 98.3 cm | 100 | −2 % ok |
| waist | 80.4 cm | 86 | −6 % slightly light |
| hips | 95.4 cm | 98 | −3 % ok |
| deltoid | 38.8 cm | 32 | **+21 % too big** |
| biceps | 33.0 | 32 | ok |
| forearm | 28.6 | 28 | ok |
| thigh (mid) | 61.3 | 55 | **+11 % too fat** |
| above knee | 55.9 | 45 | **+24 % too fat** |
| calf | 44.5 | 37 | **+20 % too fat** |
| bideltoid | 48.3 | 48 | ok |
| head width | 16.9 cm | 15.5 | +9 % wide |

**Torso depth ÷ width: 0.58–0.64. The mean adult male is ~0.69.** Chest, waist and hips are
right in *girth* but the cross-section is a **slab**. That is what "the body proportions are
not quite correct" measures as: he reads thin in three-quarter and from the side, which is how
the film frames him most of the time. **Do not widen him — deepen him.**

Two construction defects, separate from proportions:

- **Palm inside the thigh: 25.0 mm; palm inside the hips: 12.1 mm.** Visible in the delivered
  frame as a hard black notch under the hand.
- Arm sits 75 mm inside the torso silhouette at the armpit — deliberate (the arm loft is built
  to merge with the chest), but it is why the arms read as planks.

### 2.5 Face: what it actually measures

**A correction that must not be lost.** The white egg eyes with catchlights in
`stills/q_face.png` are an artifact of `kit/preview.py` (flat-shaded, ambient 0.86). **In decoded
master frames the drawn eye measures 1.08–1.54× the surrounding cheek against the target's
1.23×.** There is no brightness defect in the film. **Never judge colour or brightness on a
preview.**

What the painted atlas contains (independent of light), face region 164x164 px at **1.0 px per
mm** of head width:

- 11 distinct values at ≥1 % (`55,58,63,66,71,74,79,82,89,93,98`)
- painted sclera 2.31× mid-skin; painted iris **16.6 mm** (human 11–12 mm); mouth 42.6 mm
- the paint's own edges are **soft** — edge p95 **8.2/255** on the atlas face region, and
  blurring only lowers it. **The paint is not where the hard banding comes from.**

What the *delivered* face measures, inside a skin mask:

| source | L range (p95−p05) | lit/shadow split |
|---|---|---|
| `ps2_refstyle5` girl | 117–130 | ±5, soft |
| `ps2_refstyle5` blonde | 77–85 | +37 vertical |
| ours, frame 360 | **49** | up to −79, hard |

**Our face spans half the target's value range, in fewer, harder steps.** That is the measurable
form of "reads like a flat modern person instead of an authored character".

Structural faults, all confirmed on the mesh and visible at 3×:

- **Skull is boxy:** half-width at 20 % of head height is **0.98** of max (the reference's is
  0.70). The temple does not narrow.
- **Front is a wall:** the nose projects 33–35 mm on a 260 mm head, but the cheek plane beside
  it barely steps back, so the profile is flat from brow to chin.
- **Ears are discs** — an 8-gon rim with no helix form.
- **Eyes are painted onto a surface** — no socket, no lid geometry. The existing analysis of
  the reference (`work/2026-12-05-ps2-style/style.md`) records that **the reference's eyes ARE
  modelled, not flat inserts** — this is a named deficiency of the reference style we are not
  currently meeting.
- **Hair is a thin patterned cap:** it follows the skull at 8–24 mm standoff and carries the
  5-bit Bayer dither as a visible checkerboard.

### 2.6 Headroom

3300 tris, head part 1792 (54.3 %), frontal band 891 (27.0 %). G-CAST ceiling is 5000, so
**1700 tris are unspent.** Atlas is 256 px, one image, shared by all five actors.

---

## 3. Requirements

Each is a property of **the delivered film** or of the exported mesh, and each is checkable
without an opinion. R1–R5 are the character; R6 is the framing that makes the character visible.

### The face

**R1 — The head is a form, not a wedge.**
The head's frontal surface must carry real depth: cheek plane, brow shelf and jaw must step back
from the nose progressively, so that a 3/4 view shows a cheekbone and a jaw corner. Measured:
the head's midline-to-cheek depth at the nose rows, and the cheek plane's step-back at the eye
rows, must both be **> 8 mm** (the nose already projects 33–35 mm; the *cheek* currently does not
step). Acceptance is a 3/4 render at 300 px in which the cheek and jaw are separately readable.

**R2 — The eyes are modelled, not painted onto a surface.**
Each eye gets a socket that is visibly recessed — a lid plane above and a lower lid shelf below —
so the eye reads as a cavity holding a dark eye, as in the reference. **Painted eye only; no
separate eyeball shells** (they cost silhouette and are the classic way to regress at this size).
Acceptance: at 300 px in 3/4, an eye is darker at its centre than at its lid, with a visible lid
edge; and the socket's recess exceeds 3 mm on the mesh.

**R3 — The skull narrows at the temple and the crown is round.**
Half-width at 20 % of head height falls to **≤ 0.80** of max (from 0.98), with the jaw rings
(yf 0.84–0.92) keeping their width so the head still has a jaw. Acceptance: the measured profile.

**R4 — The face is a designed face with character, not a default one.**
Specifically, it must carry **at least three deliberate, asymmetric or distinctive design
choices** visible at 300 px — e.g. a brow shape that is not a bar, a nose with a defined bridge
and wings, a mouth with a distinct upper-lip form, a jaw or chin with a specific shape, cheek
planes that read. These are listed as an inventory in the evidence file.
Acceptance: the inventory exists, and the three closest `ps2_refstyle5` crops are placed beside
the render at matched head height and the render is **not obviously the plainer of the two**.

**R5 — The face spans the target's value range.**
Luminance p95−p05 across the skin mask of a decoded frame: **≥ 75** (from 49; target 77–130).

**R6 — The hair is a designed mass.**
Hair stands further off the skull (**≥ 20 mm** at the temple, measure and record), has a rounded
crown rather than a cap, and carries **no visible dither checkerboard** at 1:1. Hairline stays
~0.205 of head height (target 0.22 — already right).

### The body

**R7 — The torso is deepened, not widened.**
Chest depth÷width **≥ 0.66** and waist **≥ 0.66** (from 0.60/0.64), while chest girth stays
96–102 cm and waist 84–90 cm.

**R8 — Leg girth comes down to human.**
Thigh mid 56–59 cm (from 61.3), above-knee 45–48 (from 55.9), calf 37–40 (from 44.5); deltoid
girth ≤ 35 cm (from 38.8). Bidirectional band; do not overshoot into thin.

**R9 — The hand clears the thigh.**
Palm→thigh and palm→hips penetration **0.0 mm** (from 25.0 and 12.1), and no black notch under
the hand in the delivered frame.

### The framing

**R10 — The head is big enough on screen for R1–R6 to be visible.**
In at least one shot the head is **≥ 80 px** tall in the delivered master (from ~65), achieved by
moving the camera and/or lens.

> **The 80 px number is not a preference — it is the ceiling the gate table imposes.** G-FRAME
> caps the subject at 0.45 of frame height and the head is 1/7 of the figure, so on a 1280-tall
> frame the largest permissible head is 0.45 x 1280 / 7 = **82.3 px**. A 110 px head needs a
> subject of **0.602**, which is outside the 0.22–0.45 band. Arithmetic in
> `feasibility.py`; verified 12:28 CST. So R10 as first drafted was unreachable, and the
> conflict is recorded rather than papered over.
>
> **Consequence to state plainly:** 80 px of head is 3.3 px of iris. The beach floor's people are
> ~120 px of *figure* (a ~17 px head) and they read fine — so readability at this size is about
> **value and silhouette**, not feature detail. R1–R6 must therefore be judgeable at 300 px
> (the design check) while remaining *legible* at 80 px (the film check). Both are required; a
> change that only works at 300 px is not finished.
>
> Acceptance: head ≥ 80 px measured on the decoded master by the crown-and-vest method, **and**
> the R4 design check passed at 300 px.

### Invariants

**R11 — Nothing that passes now may regress.** `gates.py` stays **6/6**; `cast_export.py` stays
**5/5**; carl's tris ≤ 5000; `head_open` = 0; hair-facing ≥ 0.5; feet at 0.0000; head 1/7.00 ± 0.15.

**R12 — No other actor's rendered output changes.** lenny, rosa and wes are byte-identical or
not rebuilt at all; the driver unchanged.

---

## 4. Design direction (how to satisfy R4 without guessing)

The target's faces are **plain but specific**. What makes them read as authored rather than
default, read off `ps2_refstyle5` and the beach frame:

- **One dominant feature, slightly exaggerated.** A strong brow, a heavy jaw, a big nose — one
  thing is 15–20 % off the human mean. Pick one and commit.
- **Hard graphic values, few of them.** 4–6 values, each covering a large area. Our 11 values at
  ≥1 % is too many for the era and reads as mush; but see R5: fewer values over a *wider range*,
  which is the opposite of our current few-values-narrow-range.
- **A dark band somewhere.** Hair, beard, brow, or shadowed eye socket — the reference faces all
  have one region much darker than the rest, and it is the thing that reads at small size.
- **Slightly non-symmetric.** Eyes not perfectly level, a nose that is not dead centre, one brow
  higher. Symmetry reads as machine-made; the reference is not symmetric.
- **A visible neck and a collar that sit wrong.** The beach floor's people read because the head
  sits on a neck into a shirt, not on a plinth.

Anti-direction — what makes it read "modern": an even, symmetrical, smoothly-shaded face with
mid-tone skin, small features on realistic proportions, and no dominant value. **Ours is
currently exactly that.** The fix is design, not more resolution.

---

## 5. Work order

One change → one probe → one measurement. If a step fails its check, revert it and record why;
do not carry a broken step forward.

1. **R10 framing first.** It is the cheapest change and it decides whether every later step can
   be judged at all. Move the medium shot closer and/or lengthen the lens until the head is
   ≥ 80 px. **The headroom is small: the medium currently measures subject 0.396–0.413, and 0.45
   is the ceiling, so there is ~0.04 of subject to spend — about 15 % more subject height, i.e.
   head 73 → 82 px.** Get it by lengthening the lens and pulling the camera in together, so the
   framing tightens rather than the figure growing past the gate. Measure G-FRAME after the
   change, not before.
2. **R9 hand clearance.** Small, zero-risk, visible at 1:1.
3. **R7 + R8 body.** Torso depth and leg girth, both loft-profile edits. Re-run the girth table.
4. **R3 skull profile.** `ROWS` edit; temple ≤ 0.80, jaw held. Cheap, no tris.
5. **R1 + R2 head form and eye sockets.** This is where tris get spent — budget ~600–900 of the
   1700. Build the cheek plane, jaw corner, and a recessed socket with a lid. Painted eye only.
6. **R4 designed face.** Painted-in design choices + the one exaggerated feature. Do this on the
   new form, not on the old one.
7. **R5 + R6 value range and hair.** Widen the ramp; give the hair volume and remove the dither.
8. **Rebuild, then measure everything.** Probe frames 0/360/600 first; full build only when the
   probes read right.

---

## 6. Verification

**V1** `scripts/gates.py out/master.mp4` → 6/6 (R11).
**V2** `kit/cast_export.py` → 5 PASS, carl ≤ 5000 tris (R11).
**V3** A new `kit/cast_v2_measure.py` writing `evidence/cast-v2.txt`, printing PASS/FAIL and
**exiting non-zero on FAIL** so `build.sh` stops, with:

| key | target | from |
|---|---|---|
| `torso_dw` | ≥ 0.66 chest and waist | 0.60 / 0.64 |
| `leg_girth` | thigh 56–59, knee 45–48, calf 37–40 cm | 61.3 / 55.9 / 44.5 |
| `temple` | ≤ 0.80 | 0.98 |
| `cheek_step` | > 8 mm | ~0 |
| `socket_depth` | > 3 mm | 0 |
| `hand_clear` | 0.0 mm | 25.0 / 12.1 |
| `head_px` | ≥ 80 px in one shot | ~65 |
| `face_range` | ≥ 75 | 49 |
| `hair_standoff` | ≥ 20 mm | 8–24 mm |
| `design_inventory` | ≥ 3 named choices | 0 |

**V4** Visual: at 300 px of head, our render beside the three `ps2_refstyle5` crops and the
beach frame at matched head height. The question the fresh session answers from that sheet:
**"is ours obviously the plainer?"** If yes, R4 is not met and step 6 is not finished.

**V5** One 1:1 delivered frame from the close shot, to confirm the improvements survive the real
chain and the 540→720 upscale.

---

## 7. Out of scope

- lenny, rosa, wes, driver (R12).
- Grand Theft Auto: San Andreas frame 09 as a target.
- `ps2_refstyle4` side characters.
- Scene, set, sky, grade, sun, street.
- Any gate other than those named in R11.
- Modelled eyeball shells, teeth, separate lips. Painted eye in a modelled socket only (R2).
- More than ~900 additional tris on the head.

---

## 8. Stop conditions

Stop and report rather than continue if:

- **R10 cannot be met without breaking G-FRAME.** This *was* a conflict in the first draft
  (≥110 px needs subject 0.602) and it is resolved in R10 at 80 px. If even 80 px turns out to be
  unreachable inside 0.22–0.45 on the real cameras, that is a spec conflict again — record it and
  ask, do not silently amend a gate to make the number.
- two consecutive attempts at R1/R2 fail the 300 px check — that means the loft topology fights
  the goal and the approach needs rethinking.
- V4's answer stays "yes, obviously plainer" after step 6. That would mean the ceiling is the
  rig/texture pipeline, not the model, and the next pass belongs elsewhere.

---

## 9. Instruments to reuse

`work/2026-12-07-cast-v2-audit/` (pure numpy/PIL, no deps, read-only):

| file | answers |
|---|---|
| `mass.py` | girth at every landmark vs adult-male anthropometry |
| `depth.py` | cross-section width × depth, depth÷width |
| `interpen.py` | part-vs-part penetration in mm |
| `geom_audit.py` | tris per part, frontal-band tris, feature projection in mm |
| `atlas_audit.py` | face values, sclera ratio, iris mm, shirt aliasing |
| `figure_px.py` | head height in a delivered frame |
| `subj_gate.py` | the film's own G-FRAME measure on a still (imports the tree's code) |
| `softness.py` | edge strength inside a skin mask — found the value-range fault |
| `r5_measure.py` | the `ps2_refstyle5` characters on the same instruments |
| `actor_diff.py` | how different the five actors are (they are identical — see below) |

**Known-bad, do not trust:** `kit/preview.py` for colour or brightness (flat ambient 0.86 — it
manufactured the false "white doll eyes"); `head_px.py` (finds the painted wall on this set).

---

## 10. Recorded, out of scope, so it is not rediscovered later

The five actors are **one head function with three weight sets**: head half-width profile
identical to **0.0000** across all five pairs, and the face atlas **pixel-identical** for
carl↔driver and wes↔rosa. Only carl and the driver are ever placed in the film. If a later spec
wants five distinct faces, it is a per-actor parameter set on the existing builder, not a
re-model.
