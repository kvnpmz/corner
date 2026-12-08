# PLAN — coupé swap: put `car_v3.forma` in the film

**Spec, then code.** Status: **approved (owner interview 2026-12-08 08:23–08:48).** Owner's
words for what this is: *"I want the car in the video, the master.mp4, final.mp4 whatever, to be the
Lamborghini coupé, not the sedan pickup thing that I'm seeing in the video right now."*

`done` is therefore **frames decoded from the delivered `out/master.mp4`**, not a GLB in `media/`.

**Target tree:** `/workspace/work/2026-12-06-gta-sa-corner/` (live). Master today: 900 frames,
30.000 s, 720×1280, 30 fps, sha of the old car `media/car.glb` = `df72315d…`.
> *Superseded 2026-12-08 11:22, owner amendment (PLAN-fix-shots step 4): the film is now
> **800 frames / 26.667 s** (supers: 330 + 170 + 300). The walk drops from a 12.42 m overshoot to
> a single 2.75 m leg from the wall to the kerb-side door (2.02 s), so shot 2 is 170 frames and
> the film is 12.3 s shorter. R8 is amended below; every other row is unchanged.*
> *Superseded 2026-12-08 09:30, owner amendment: the film is now **1170 frames / 39.000 s**
> (supers: 330 + 540 + 300). The 900-frame line above is kept as the record of the state this
> plan started from; it is no longer the target. Everything below has been amended to 1170.*

**Boundaries that bind every step**
- **`car.forma` is out of bounds.** sha `3321aadf3f76622f3b09e1cc27209235667d07e57e680faedfc5da34240d72e4`
  must be identical at the first and last step. It stays on disk as the fallback and is never opened.
- **`build.sh` is edited on exactly one functional line** (step 4, the car export) plus the two
  stale comment lines that assert the old roof. Owner decision D-Q6(a).
- **No polish.** Rough is the next plan's problem.

---

## §0 MANDATORY INSTRUMENTS

Named, verified on disk 2026-12-08 08:50. Every step ends in a number or an image one of these
prints. A step whose instrument output is missing is not done.

| instrument | exact path | what it is the ONLY instrument for | evidence file it writes |
|---|---|---|---|
| **forma-check** | `/workspace/tools/forma-check/forma_check.py` | whether an edit to a `.forma` actually changed the geometry, and whether the part is healthy (watertight, shells, contacts, floating parts, dims). The gate that catches a silent no-op. | `evidence/coupe-swap/fc-*.json` + `fc-*.txt` |
| **forma-check docs** | `/workspace/tools/forma-check/SKILL.md`, `…/README.md` | the CLI contract and the exit codes below. Read before the first call. | — |
| **forma** | `/workspace/tools/forma/target/release/forma` | evaluating `Forma-Pipe` to `.glb` / `.png` / `.svg`; `forma eval --strict`. *verified: `forma 0.4.5`* | `out/forma-car.txt` (already wired in `build.sh`) |
| **forma skill** | `/workspace/tools/forma/SKILL.md` | the language (`loft`, `rot`, `mat`, `cut`, `--scene`) | — |
| **glance** | `/workspace/tools/agent-vision-toolkit/bin/glance` | the only instrument that answers *"is this the right car on screen"*. Numbers cannot say the coupé reads as a coupé. | `evidence/coupe-swap/glance.txt` |
| **vision-skills** | `/workspace/tools/agent-vision-toolkit/skills/vision-skills/SKILL.md` | how to call `glance` (`--region`, two images in one call, copy out of tmp first) | — |
| **raea** | `/workspace/tools/raea-dist/raea/bin/raea` | rendering the film. Nothing else renders. | `out/raea-render.txt` |
| **make-the-film** | `/workspace/.agents/skills/make-the-film` | the working method: proof your biggest doubt (§2), keep a workprint, look → name → change, deliver what you saw | — |
| **gta-sa-film** | `/workspace/.agents/skills/gta-sa-film` | the era's look constants, so the swap is judged against the film's own grade | — |
| **blender-modeler** | `/workspace/tools/blender-modeler/SKILL.md` | **the METHOD** — spec → blockout → measured-check → multi-view-critique; edit the script, never regenerate it | — |
| **project gates** | `kit/gate.py`, `kit/anim_gate.py`, `kit/_coupe.py`, `kit/uvbake.py` | film-level acceptance (15/15), animation acceptance (12/12), C2 in-shot roofline, UV/normal bake | `evidence/gate.txt`, `evidence/anim-gate.txt`, `evidence/coupe-swap/coupe-*.txt` |
| **ffprobe / ffmpeg** | PATH (`ffmpeg 6.1.6`) | frame count, duration, and decoding frames out of the delivered master for the eye check | `evidence/coupe-swap/format.txt` |

### `blender-modeler` — what it is, and is not

It is **the method**, and we adopt it: *plan → build → measure → look → name the fault → fix →
re-measure*, with **"the numbers beat your eyes"** and **"edit the script; never regenerate it"**.
Its measurement half is now `forma-check` (the README states it is a port of
`blender-modeler/scripts/check_geometry.py` to Forma, without Blender).

It is **NOT a Blender dependency**. `which blender` → no such binary on this machine; `build.sh`
never calls it; `forma_check.py` is pure Python 3 + numpy. Borrow the discipline, not the tool.
**Do not install Blender. Do not call `bmod.py`.**

### `forma-check` exit codes (from its SKILL.md — do not re-derive)

| code | meaning |
|---|---|
| 0 | clean: no error-severity findings, no failed expected-change gate |
| 1 | tool / IO error |
| 2 | usage error |
| 3 | geometry findings present (error severity) |
| 4 | **expected change not detected** (silent no-op) — takes precedence over 3 |

**Trap, verified today:** `--json` is a *boolean switch* that prints the report; `--out FILE`
writes it. `forma_check.py m.forma --json /tmp/x.json` fails with `unrecognized arguments`.
Correct: `forma_check.py m.forma --out /tmp/x.json` (add `--json` only to also print it).

### EXCLUDED, and why

| excluded | why |
|---|---|
| **Blender / `bmod.py` / `modelkit.py` / `check_geometry.py`** | no `blender` binary on this machine; `build.sh` never calls it. The method is adopted; the tool is not available. |
| **`car.forma` (any edit)** | owner + `PLAN-character-animation.md §4`: the car session owns it. sha must not move. |
| **carving the roof out of `car_body`** | the body is one 22 656-vertex closed loft; a boolean cut risks the one thing that must not break. See §2 step 1 for what is done instead, and why it is honest. |
| **door animation** | the film is pull-up → stop → drive off; there is no door beat and `anim_gate.py` has no C4/C5 check. Owner: *"if the door is tricky don't both."* |
| **new textures for bumper / grille / sill** | owner D-Q5: map the 15 material names onto the two existing car textures. No new art. |
| **interior, seat, dash, wheel** | owner ruled silhouettes only; shot 4 stays blocked. Next plan. |
| **`PLAN-hero-coupe.md` / `-v3.md` R1–R10 re-run** | this is a swap, not a car build. Those plans are stopped on their own criteria and are not reopened. |
| **re-timing / blocking / cast changes** | not this plan. |

---

## §1 Requirements

Every row has a number, today's value, a target, and the instrument that decides it.

| id | requirement | instrument | today (measured) | pass condition |
|---|---|---|---|---|
| **R1** | there is a named `car_roof` part with the roof's measured numbers | `forma eval --strict --scene` + `glbmesh.part_triangles(car.glb,"car_roof")` | **absent** — the roof is the top of `car_body` (z max **1.485019**); `_coupe.py:179` raises `RoofMissing` | part exists; glTF-Y top **1.4840 ±0.002**, underside **1.4335 ±0.002** (the body's own 1.485/1.435 less the 1 mm axis-v sink), length **0.600 ±0.005**, width **1.375 ±0.005**, `WT=ok NM=0` |
| **R2** | `media/car.glb` is the coupé, reproducibly, with a backup | `sha256sum`; `build.sh` step 4 | old car, sha `df72315d…`, 26 parts | `media/car.glb` sha **≠** `df72315d…`; `media/car_old.glb` = `df72315d…`; `build.sh:42` names `car_v3.forma`; `car.forma` sha still `3321aadf…` |
| **R3** | C2 level 1 passes against the real roofline | `kit/anim_gate.py` → `c2_roof` | PASS **only by waiver**: `level1_world_pass=false`, `blocked_on_car=true`, roof 0.720 | `roof_under_now ≥ 1.35`, `blocked_on_car=false`, `level1_world_pass=true`; crown 1.34201 vs roof 1.4335 → clear **+91.5 mm** |
| **R4** | `car_v3.forma` still exits 0 on the geometry gate after the roof edit (step 1) | `forma_check.py car_v3.forma` | **exit 0**, 0 errors / 5 warnings / 18 info, `[3.00345, 4.65, 1.54]`, vol 9.10361, 13 parts (`fc-before.json`, step 0) | exit 0; 14 parts; **0 errors**; overall bbox and volume unchanged to `1e-4` **through step 1 only** — a `car_roof` inside the body may not move either. Step 2 closes the door and *must* shrink bbox x to **2.43** (`car_swing` −1.788 → −0.92); that is `EXPECTED_CHANGE_DETECTED`, not a regression. Do not pin the warning/info counts: they move with the tool revision (11/23 → 5/18 as the false-contact and fabricated-health defects were fixed), not with your geometry. |
| **R5** | the animation gate still passes on the new car | `kit/anim_gate.py` | **12/12 PASS** (verified 08:47) | **12/12 PASS**, with C2 no longer waived (`blocked_on_car=false`) |
| **R6** | it looks like the coupé, in the film, at film size | `glance` on frames decoded from `out/master.mp4` | not measured on the coupé | reader names a **coupé / wedge sports car** and **not** a pickup / sedan / flatbed, in **2 of 2** calls; recorded verbatim whichever way it goes |
| **R7** | the film still passes all 15 film gates | `kit/gate.py out/master.mp4 --json` | **15/15** | **15/15**, thresholds untouched |
| **R8** | the delivered master is the coupé's, complete | `ffprobe` + `kit/gate.py` | 900 frames / 30.000 s / 720×1280 *(superseded 09:30; then 1170 / 39.000 s)* | **800 frames, 26.667 s, 720×1280, 30 fps, silent h264**, decodes clean (owner amendment 2026-12-08 11:22, PLAN-fix-shots step 4) |
| **R9** | every coupé material name is bound (no white / untextured part) | GLB material list vs `edit.tsx` binding table | old six bound by hand at `edit.tsx:98–107` | all **15** names in the GLB's `materials[]` appear in the binding table |

**Amendments made visible, per the house rule:**
- `PLAN-hero-coupe-v3.md §1 R1` says "*13* named parts" and §4.3 says "*`car_roof` — not a
  separate part*". This plan **adds a 14th part** and therefore amends that R1 to **14**. The
  owner ordered the part (08:35). §4.3's warning — that a `car_roof` box is how the 3 cm lid
  happened — is why §2 step 1 does **not** author a box: it authors the body's own crown, sunk
  1 mm, so nothing about the silhouette moves.
- `PLAN-character-animation.md` C2 target was written against a withdrawn 1.40/1.35 roof. This
  plan does not move it: measured roof underside **1.435** already clears that target.
- **R4 amendment (2026-12-08 09:29).** R4 was written against an older `forma_check` revision and
  against a bbox that step 2 changes by design. Corrected here:
  - the baseline is **0 errors / 5 warnings / 18 info**, not 11 warnings / 23 info. Those older
    counts came from the defective contact and mesh-health layers; they were never a property of
    this geometry. Warning/info counts are explicitly **not** a pass condition.
  - the *measured* bbox at step 0 is `[3.00345, 4.65, 1.54]`; a *passing* post-edit bbox is
    `[2.43, 4.65, 1.54]` once step 2 closes the door (`fc-door.json`). Requiring bbox to stay
    unchanged through step 2 contradicted step 2 and could never pass. R4 now scopes the
    unchanged-bbox condition to **step 1**.
  - volume is the stable invariant across all three runs: **9.10361** at step 0, **9.12925** after
    the roof and door edits. The +0.0256 is the `car_roof` part; it is not a defect.

---

## §2 Work order

Shape: the `blender-modeler` loop, measured by `forma-check`.
**plan → build → measure → look → name the fault → fix → re-measure.**
Every edit to a `.forma` carries `--baseline` + `--expect-change`, so a silent no-op is exit 4 and
stops the chain.

Working dir for every command: `cd /workspace/work/2026-12-06-gta-sa-corner`.
Evidence dir: `mkdir -p evidence/coupe-swap`.

### Step 0 — freeze the ground (numbers only, no edits)

1. `cp out/master.mp4 out/master.prev.mp4` — **before anything**. There must always be a master on
   disk that passes 15/15.
2. `cp media/car.glb media/car_old.glb` and record `sha256sum media/car.glb media/car_old.glb
   car.forma car_v3.forma | tee evidence/coupe-swap/sha-before.txt`. Expected: `car.glb` and
   `car_old.glb` both `df72315d…`; `car.forma` `3321aadf…`; `car_v3.forma` `1a39afb8…`.
3. `python3 /workspace/tools/forma-check/forma_check.py car_v3.forma --out evidence/coupe-swap/fc-before.json | tee evidence/coupe-swap/fc-before.txt`
   → **exit 0**, 13 parts. This is the baseline the roof edit is measured against.
4. `python3 kit/anim_gate.py --json evidence/coupe-swap/anim-before.json | tee evidence/coupe-swap/anim-before.txt`
   → **12/12**, with C2's `blocked_on_car=true` copied into the evidence file. It is the "before"
   the swap must improve on, and it proves the gate is real.
5. `python3 -c "import json,struct;raw=open('media/car.glb','rb').read();jl,=struct.unpack('<I',raw[12:16]);js=json.loads(raw[20:20+jl]);print([m['name'] for m in js['materials']]);print([n['name'] for n in js['nodes']])"`
   → the old 6 materials + 26 nodes. Save to `evidence/coupe-swap/glb-before.txt`.

**Ends in:** four numbers (three shas, exit 0, 12/12, 15/15 on the old master) on disk.

### Step 1 — a real `car_roof` part (subagent; the only geometry work in this plan)

**Why a part at all.** Both C2 instruments need a solid named `car_roof`:
`kit/_coupe.py:173-187` raises `RoofMissing`, and `kit/anim_gate.py:260-291` reads
`CP.Car(media/car.glb).roof_under`. Swapping the car in without this turns C2 from "PASS by
waiver" into "cannot measure", which is worse.

**Why not carve the body.** `car_body` is one closed loft (V=22656, F=22562, 236 stations). A
boolean cut across it is the highest-risk edit in the tree and buys nothing on screen. The roof
*is* the body's crown; there is no separate panel to liberate.

**What to build (exact, number-anchored).** In `car_v3.forma`, immediately after the `car_body`
statement, add a `car_roof` part defined from the body's own sections, so it cannot disagree with
the silhouette:

- The roof band is the three loft stations whose sections are named `y215`, `y245`, `y275`
  (loft positions **−0.100**, **0.200**, **0.500**). **Measured on disk 2026-12-08:** each is a
  14-point section, crown v = **1.4860**, and the top arc is 5 points. Verify those three
  names/values by reading the file before writing; if they differ, stop and re-derive —
  **do not invent a polygon.**
- For each station take the **top arc** (the 5 points at v ≥ 1.426) and close it to a **flat
  underside at v = 1.4335** (the body's own 1.435 minus the 1 mm sink), using the arc's own
  crossing width at that height. **Measured arc and crossing half-widths:**

  | station | arc (u, v) | half-width at v = 1.4335 (the sunk underside) |
  |---|---|---|
  | `y215` | `(0.7176,1.426) (0.3744,1.471) (−0.0084,1.486) (−0.3744,1.471) (−0.7176,1.426)` | **0.6490** |
  | `y245` | `(0.7286,1.426) (0.3802,1.471) (−0.0084,1.486) (−0.3802,1.471) (−0.7286,1.426)` | **0.6589** |
  | `y275` | `(0.7616,1.426) (0.3976,1.471) (−0.0084,1.486) (−0.3976,1.471) (−0.7616,1.426)` | **0.6888** |

  So each station's closed polygon is **5 points**: `(+w, 1.4335)`, `(+arctan, 1.469)`, `(0.0, 1.484)`,
  `(−arctan, 1.469)`, `(−w, 1.4335)`, closing back to `(+w, 1.4335)` — where `w` is that station's
  own crossing half-width (~0.649 / ~0.659 / ~0.689; 0.52 is the body's vertical flank x, **not**
  the roof edge) and `arctan` is the arc's own second point's u (0.3744 / 0.3802 / 0.3976). The two
  v = 1.426 arc points are **dropped** — they sit below the underside and would make the prism
  invalid.

  **These numbers are not guesses; the polygon was evaluated.** Tested 2026-12-08 with `forma
  eval --strict` on a standalone file: `parts=1`, `car_roof WT=ok NM=0 B=0 g=0`, `V=96 F=66
  vol=0.026`, and measured from the GLB **y 1.4335..1.4840, length 0.6000, width 1.3752** — i.e.
  the apex sits **1.065 mm** below the body's own crown (1.485019), which is the anti-z-fight gap.
  A first attempt with 1.4345 / 1.470 / 1.485 measured apex **1.4850** — only 0.019 mm of gap, a
  z-fight waiting to happen. **Use the tested numbers, not the first ones.**

  **Read the sink carefully.** `loft` takes `(u, v, z)`; the 1 mm sink is applied to the **v** axis
  *inside the polygon numbers* (build at 1.4335 / 1.469 / 1.484), because v is the axis that becomes
  world height after `rot(90,0,0)`. Do **not** `move()` the part after the rot — a world-space move
  would shift the panel along the car's length.

  The result is a closed prism: top follows the crown, bottom is a flat plane at 1.4335, and its
  widest section is **1.375 m** across — inside the body's 1.893 m band width, so it cannot poke
  out of the flank.

  **Consequence worth stating: the panel is entirely INSIDE the body solid** (its apex 1.4840 is
  1.06 mm under the body's closed top at 1.485019, and `car_body` is `WT=ok`, i.e. a closed shell).
  So `car_roof` renders **zero pixels** and cannot change the film's look. That is what makes
  step 6's "nothing regressed" claim provable rather than hoped for. It is a *measuring part*, not
  a visible one — and R1 asks only that it exist with the right numbers.

  Because the panel's underside (1.4335) is 1.5 mm below the body's measured roof underside
  (1.435, `evidence/v3/dims.txt`), `CP.Car.roof_under` is **conservative by 1.5 mm** — it will
  never claim more headroom than the car has. Say this in the report.
- `loft([...], segs=32) | rot(90,0,0) | rot(0,0,180) | mat("car_paint", color=a_paint,
  roughness=0.9)` — the identical rot chain `car_body` uses, so the panel lies on the body's crown.
  No `move()` after the rot. The **1 mm sink is already baked into the polygon's v numbers**
  (1.4335 / 1.469 / 1.484) — that is the whole anti-z-fight mechanism, and it also puts the panel
  inside the body. Document the sink and its axis in a comment with the reason.
- Material must be **`car_paint`** — an existing name, so `edit.tsx`'s binding table needs no new
  entry for it.
- Do **not** cut `car_body`. Do **not** name it `car_roof_body` or anything that is a substring of
  another part's name (`glbmesh.part_triangles` matches by substring).

**Measure it, in this order:**
```
cp car_v3.forma /tmp/car_v3_before.forma
python3 /workspace/tools/forma-check/forma_check.py car_v3.forma --spec evidence/coupe-swap/spec-roof.json \
        --out evidence/coupe-swap/fc-roof-before.json        # expect exit 3: MISSING_PART car_roof
# ... edit car_v3.forma ...
python3 /workspace/tools/forma-check/forma_check.py car_v3.forma --spec evidence/coupe-swap/spec-roof.json \
        --out evidence/coupe-swap/fc-roof-after.json          # expect exit 0, 14 parts
python3 /workspace/tools/forma-check/forma_check.py car_v3.forma \
        --baseline evidence/coupe-swap/fc-before.json --expect-change part:car_body:bbox \
        --out evidence/coupe-swap/fc-roof-delta.json          # expect exit 4-or-0: see note
```
**Record the polygon, so the worker cannot drift from it.** Add this block to `evidence/coupe-swap/`
as `roof-polygon.md` (it is the tested file, and it evaluates clean):

```forma
# car_roof - a MEASURING part for C2, not a visible one. The roof IS car_body's crown; both C2
# instruments (kit/_coupe.py:173, kit/anim_gate.py:260) need a part named car_roof or they raise
# RoofMissing / report the check blocked. Built from car_body's own three roof-band sections, so it
# cannot disagree with the silhouette. Sunk 1 mm on v (1.4335/1.469/1.484 vs the body's
# 1.435/1.471/1.486) so it sits INSIDE the closed body: zero pixels, no z-fight.
r215 = [(0.64896,1.4335),(0.3744,1.469),(0.0,1.484),(-0.3744,1.469),(-0.64896,1.4335)]
r245 = [(0.65892,1.4335),(0.3802,1.469),(0.0,1.484),(-0.3802,1.469),(-0.65892,1.4335)]
r275 = [(0.68880,1.4335),(0.3976,1.469),(0.0,1.484),(-0.3976,1.469),(-0.68880,1.4335)]
car_roof = loft([(-0.100,r215),(0.200,r245),(0.500,r275)], segs=32)
  | rot(90,0,0) | rot(0,0,180)
  | mat("car_paint", color=a_paint, roughness=0.9)
```

Tested 2026-12-08: `forma eval --strict` → `parts=1`, `WT=ok NM=0 B=0 g=0`, `V=96 F=66
vol=0.026`, size `[1.38, 0.60, 0.05]`; measured from the GLB **y 1.4335..1.4840**, length
**0.6000**, width **1.3752**.

`spec-roof.json` (Z-up, `forma_check`'s own convention — `car_body` reports `[1.90, 4.50, 1.36]`
as x=width, y=length, z=height):
```json
{"units": "m", "tol": 0.002,
 "parts": {"car_roof": {"dims": [1.375, 0.600, 0.0505], "solids": 1, "attached_to": ["car_body"]}},
 "expect_embedded": [["car_roof", "car_body"]],
 "ground": false}
```
**Note on the delta gate:** `part:car_roof:bbox` cannot be used against `fc-before.json` (the part
did not exist there → `BASELINE_PART_MISSING`). The honest proofs are the pair above: exit **3**
with `MISSING_PART car_roof` before, exit **0** with the part measured after. Record both exit
codes. Additionally run, for `car_body` alone, a before/after `bbox` compare and show **delta 0** —
that is the proof the loft was not disturbed.

**Then *really* measure the roof numbers from the exported GLB** (not from the spec):
```
/workspace/tools/forma/target/release/forma eval --strict --scene --out /tmp/v3_roof.glb car_v3.forma
python3 -c "
import sys; sys.path.insert(0,'kit'); import glbmesh, numpy as np
T=glbmesh.part_triangles('/tmp/v3_roof.glb','car_roof').reshape(-1,3)
print('car_roof y(up) min %.4f max %.4f  z(len) span %.4f  x span %.4f' % (T[:,1].min(),T[:,1].max(),T[:,2].max()-T[:,2].min(),T[:,0].max()-T[:,0].min()))"
```
Pass: **min 1.4335 ±0.002**, **max 1.4840 ±0.002**, z-span **0.600 ±0.005**, x-span **1.375 ±0.005**. (Measured on the tested standalone build: 1.4335 / 1.4840 / 0.6000 / 1.3752.)
(The body's own crown measures **1.4849**, `evidence/v3/dims.txt` records roof_top 1.485 /
roof_underside 1.435; this part is built to those two numbers less the 1 mm sink, it does not
invent new ones.) `CP.Car` will therefore report `roof_under = 1.4335`, which is **≥ 1.35**, so
`anim_gate`'s `blocked_on_car` clears and `level1_world_pass` (crown 1.342) is true with **+91.5 mm**
to spare.
Then re-run `forma_check.py car_v3.forma --out …/fc-after.json` → **exit 0**, 14 parts, overall
size `[3.00345, 4.65, 1.54]` and volume `9.10361` unchanged to `1e-4`.

**Look (mandatory, cheap):** `forma eval --scene --render /tmp/roof.png --view iso car_v3.forma`
and `glance /tmp/roof.png -q "Is there any visible seam, step, or doubled surface on the roof?"`
→ **no**. A doubled surface here means the sink went the wrong way; fix the sign, re-measure.
Save the png to `evidence/coupe-swap/roof-iso.png`.

**Ends in:** two exit codes (3 → 0), four measured numbers (1.4335 / 1.4840 / 0.600 / 1.375), one image,
one glance answer.

### Step 2 — close the door plate (one number)

`car_swing` is authored **open at 78°** (`car_v3.forma:377`, `rot(0,0,78)`), bbox x −1.788…−0.902.
The film has no door beat. Change **`rot(0,0,78)` → `rot(0,0,0)`** and nothing else.

```
python3 /workspace/tools/forma-check/forma_check.py car_v3.forma --baseline evidence/coupe-swap/fc-after.json \
        --expect-change part:car_swing:bbox --out evidence/coupe-swap/fc-door.json
```
Pass: **exit 0** (`EXPECTED_CHANGE_DETECTED`, bbox delta ≈ 0.89 m in x), `car_swing` inside the
flank: |x| max ≤ **0.96**, `WT=ok NM=0`, and no new **error**-severity finding on the whole file.
New `CONTACT_*` info lines are acceptable; a new `FLOATING_PART` or `MISSING_PART` is not.
`car.forma`'s `car_swing` is untouched — only `car_v3.forma` changes.

**Ends in:** one exit code, one bbox delta, one |x| bound.

### Step 3 — bind all 15 material names (`edit.tsx`, one table)

Add the coupé's names to the binding table in `CarBody()` at `edit.tsx:98–107`, owner decision
D-Q5(a) — everything maps onto the two existing car textures:

| GLB material | binding |
|---|---|
| `car_paint`, `car_swing`, `carpillar`, `car_lid`, `car_wing` | `Surface` → `car_paint` |
| `car_bumper`, `car_seam`, `car_grille`, `car_sill`, `car_handle`, `car_hinge`, `metal_hubcap` | `Surface` → `metal` |
| `metal_tyre` | `Surface` → `metal` with `tint="#4A4744"` (as today's `kerb`) |
| `carglass` | `StandardMaterial` `base_color="#657888"`, `alpha_mode {Blend:0.42}` (as today) |
| `car_taillight` | `StandardMaterial` `base_color="#5A1512"` (today's `taillight`, renamed) |

Keep the old names bound too (harmless if absent) so a rollback to `car.forma` still renders.
Verify completeness mechanically — the check is a set comparison, not an eyeball:

```
python3 -c "
import json,struct,re
raw=open('media/car_v3.glb','rb').read();jl,=struct.unpack('<I',raw[12:16]);js=json.loads(raw[20:20+jl])
glb={m['name'] for m in js['materials']}
src=open('edit.tsx').read()
bound={n for n in glb if ('\"%s\"'%n) in src}
print('unbound:', sorted(glb-bound))"
```
Pass: `unbound: []`.

**Ends in:** one empty list.

### Step 4 — swap the source line in `build.sh` (one line)

`build.sh:42` today: `$FORMA eval --scene --out media/car_raw.glb car.forma > out/forma-car.txt`
→ `$FORMA eval --scene --out media/car_raw.glb car_v3.forma > out/forma-car.txt`.

**Second, comment-only fix, same step.** `build.sh` mentions `car.forma` twice (`grep -c 'car.forma'
build.sh` → 2). The second is the header comment at lines 109–110:

> `#     (crown pixel vs the car's own projected roofline); the world-level roof number is reported and`
> `#     is the car session's until car.forma exports the re-specified 1.40 roof.`

That statement becomes false the moment the coupé is in the film (its roof is **1.4335**, and
`blocked_on_car` is now `false`). Replace those two comment lines with the measured truth:

> `#     (crown pixel vs the car's own projected roofline), and the world-level roof number now reads`
> `#     1.4335 m from car_v3.forma's own car_roof part - the waiver is closed (PLAN-coupe-swap R3).`

After the edit `grep -c 'car.forma' build.sh` must be **1** (line 42 now says `car_v3.forma`, so
only a substring inside no line remains — verify the count and say what it is). No functional line
other than 42 changes: step 5 `uvbake` already consumes `media/car_raw.glb` and writes
`media/car.glb`, which is what `edit.tsx` draws. Verify before the long build:

```
bash -n build.sh && grep -n 'car_v3.forma' build.sh
/workspace/tools/forma/target/release/forma eval --scene --out /tmp/car_raw.glb car_v3.forma | head -3
python3 kit/uvbake.py /tmp/car_raw.glb | tail -3
```
**Ends in:** one matching line, a clean `forma eval`, and a clean `uvbake` on the new car.

### Step 5 — the long build (the only proof that counts)

`./build.sh | tee evidence/coupe-swap/build.txt` — one command, whole chain, **1170 frames** (owner amendment 2026-12-08 09:30).

Watch for, in order, and stop on the first red:
1. step 4 `forma` exit 0 → `out/forma-car.txt` says `parts=14`.
2. step 6 render **1170** frames (`ls out/eng/frame-*.png | wc -l`).
3. step 10 `gate.py` **15/15** and `anim_gate.py` **PASS (12/12)** — `build.sh` exits non-zero if
   `anim_gate` is red, so a silent pass is not possible.
4. `ffprobe` → **1170 frames, 39.000 s, 720×1280**.

If the render is too slow to finish in one sitting, that is a fact to report, not a reason to skip
step 5's gates — but do not cut the frame count below what `blocking.json` defines; a partial master
is not the deliverable.

**Ends in:** `evidence/gate.txt` `15/15`, `evidence/anim-gate.txt` `PASS (12/12)`,
`evidence/format.txt`, `out/master.mp4`.

### Step 6 — look at the car that actually shipped

Decode frames **out of the delivered master** (not from `media/`), into
`evidence/coupe-swap/frames/`:
```
ffmpeg -v error -i out/master.mp4 -vf "select='eq(n\,60)+eq(n\,300)+eq(n\,520)+eq(n\,700)+eq(n\,860)'" -vsync 0 evidence/coupe-swap/frames/f%02d.png
```
Then `glance` — two calls, both recorded verbatim in `evidence/coupe-swap/glance.txt`:
```
glance evidence/coupe-swap/frames/f03.png -q "What vehicle is this? One sentence. Then: is it a low wedge coupe, or a pickup / sedan?"
glance evidence/coupe-swap/frames/f03.png evidence/coupe-swap/frames/f05.png -q "Same vehicle in both? Name the body style in one phrase for each."
```
Pass (R6): names a **coupé / wedge sports car** and **not** a pickup / sedan / flatbed, 2 of 2.
If it fails, the fault is named with numbers before anything is changed: a wrong car on screen at
film size is either (i) the wrong GLB in `media/car.glb` (check `sha256sum` against step 5's
output — it must **not** be `df72315d`), or (ii) unbound materials painting it flat white.
Name which, then fix **that** and re-run from step 5.

**Ends in:** five frames from the master, two glance answers.

### Step 7 — close the books

Write `evidence/coupe-swap/REPORT.md` in the shape of the tree's existing reports: what was done,
what was measured, what was **not** achieved and why — in that order. It must contain:
- before/after shas for `media/car.glb`, and proof `car.forma` = `3321aadf…` at the start and end;
- the three roof numbers and the two `forma_check` exit codes from step 1;
- `15/15`, `12/12`, 1170 frames / 39.000 s (owner amendment 2026-12-08 09:30);
- the verbatim glance text, pass or fail;
- **the C2 waiver is closed**: `blocked_on_car` went `true → false`, `level1_world_pass` went
  `false → true`, roof `0.720 → 1.435`.

**Ends in:** a report a stranger can read without re-running anything.

---

## §3 Out of scope — do not do these

- **No polish.** No bevels, no new geometry beyond `car_roof`, no texture work, no re-grading.
- **No interior, no seat, no dash, no wheel, no door.** Shot 4 stays blocked; a permanently shut
  door plate is the whole door story.
- **`car.forma` is never opened for editing.** When done, read its sha and say so.
- **No `PLAN-hero-coupe.md` / `-v3.md` re-run, no R7/R8 car-session items, no `car_audit.py` fixes.**
  Its two known FAILs are stale instrument logic and are reported, not fixed, here.
- **No blocking / timing / cast changes.** `kit/blocking.py`, `kit/cast*.py`, `src/scene.ts` are
  not touched; `car_box` keeps `half_len 2.25, half_w 0.95, height 1.40`.
- **No gate threshold edits.** `kit/gate.py` and `kit/anim_gate.py` thresholds are untouched; if a
  gate goes red, the car is fixed, not the gate.
- **No `master.prev.mp4` deletion.** It is the rollback.
- Rough is the next plan's problem.

---

## §4 Files touched

| file | what |
|---|---|
| `car_v3.forma` | + `car_roof` part (step 1); `car_swing` `rot 78→0` (step 2) |
| `edit.tsx` | `CarBody()` material binding table, 15 names (step 3) |
| `build.sh` | line 42: `car.forma` → `car_v3.forma`; lines 109–110: the stale "car session owns the roof" comment replaced with the measured 1.4335 (step 4) |
| `evidence/coupe-swap/*` (new) | every number and image above |
| `out/master.mp4` | regenerated by `build.sh` |

**Never touched:** `car.forma` (sha `3321aadf…`), `media/car_old.glb` (the fallback), `kit/gate.py`,
`kit/anim_gate.py`, `kit/_coupe.py`, `kit/uvbake.py`, `kit/blocking.py`, `kit/cast*.py`,
`src/scene.ts`, `src/grade.py`, `set.forma`, `cards.forma`, `media/set.glb`, `media/tex/*`.

---

## §5 Definition of done

1. `sha256sum car.forma` = `3321aadf…` (start and end).
2. `media/car.glb` sha ≠ `df72315d…`; `media/car_old.glb` = `df72315d…`; `grep car_v3.forma build.sh` → 1 line.
3. `forma_check.py car_v3.forma` → **exit 0**, 14 parts, 0 errors.
4. `car_roof` in `media/car.glb`: top **1.4840 ±0.002**, underside **1.4335 ±0.002**, length **0.600 ±0.005**, width **1.375 ±0.005**.
5. `kit/gate.py` **15/15**; `kit/anim_gate.py` **12/12**, C2 `blocked_on_car=false`.
6. `out/master.mp4`: **1170 frames, 39.000 s, 720×1280**, decodes clean (owner amendment 2026-12-08 09:30; the ffprobe output, not this line, is the proof).
7. Two `glance` calls on frames decoded from the master name a coupé and not a pickup — verbatim in
   `evidence/coupe-swap/glance.txt`.
8. `evidence/coupe-swap/REPORT.md` exists with all of the above and states what was not achieved.
