# REPORT — coupé swap: `car_v3.sculta` into the film

Date: 2026-12-08. Tree: `/workspace/work/2026-12-06-gta-sa-corner/`.
Spec: `/workspace/GTA-SA-SYSTEM/PLAN-coupe-swap.md` (amended twice today; see §5).

---

## 1. WHAT WAS DONE

The car in the film is now the Lamborghini coupé from `car_v3.sculta`, not the old sedan-pickup.
Four edits, all targeted; nothing regenerated.

1. **`car_v3.sculta` — added a real `car_roof` part** (the only geometry work). Built from
   `car_body`'s own roof-band sections `y215`/`y245`/`y275` (loft positions −0.100/0.200/0.500),
   each closed to a flat underside, with the 1 mm anti-z-fight sink applied **to the v axis inside
   the polygon numbers** (1.4335/1.469/1.484) — never `move()`d after the rot, because a world-space
   move would slide the panel along the car's length. Same `rot(90,0,0)|rot(0,0,180)` chain as
   `car_body`, material `car_paint`. Deliberately entirely **inside** the closed body solid: it is a
   measuring part for C2, not a visible one.
   - The spec's section values were verified against the file before writing; all four matched
     (`w` 0.64896/0.65892/0.68880 and `arctan` 0.3744/0.3802/0.3976 match the arc's own u values).
     No amendment needed on this point.
2. **`car_v3.sculta` — closed the door plate**: `car_swing` `rot(0, 0, 78)` → `rot(0, 0, 0)`. One number.
3. **`edit.tsx` — bound all 15 coupé materials** on two existing textures (paint family → `car_paint`,
   metal family → `metal`, `metal_tyre` → `metal` tinted `#4A4744`, `carglass`/`car_taillight` as
   `StandardMaterial`). The old six names are still bound so a rollback to `car.sculta` renders.
4. **`build.sh`** — step 4 now exports `car_v3.sculta` (one functional line), and the two stale
   comment lines at 109–110 that claimed the roof was still the car session's were replaced with
   the measured truth (1.4335 m, waiver closed).

**Wheel track fix (2026-12-08, owner: "wheels are outside the car").** The tyres were authored at
centre x = ±1.00 with a 0.40 width, so their outer face reached **±1.200** while `car_body`'s widest
flank is **±0.950** — the wheels stood 0.25 m outside the bodywork on each side. Moved inboard to
centre **±0.72**: outer face 1.20 → **0.92**, inside the flank; the 0.40-wide tyre's inner face is
then 0.52, still outboard of the arch's 0.48 waist, so the wheel still reads as a wheel in an arch.
Hubs followed to centre ±0.715 (span 0.495..0.935, i.e. behind the tyre's inner face and 0.015 under
its outer face). Only `car_tyres` and `car_hubs` moved; `car_body` is untouched. Overall car width
went 2.43 → **2.28** and the film's car now measures 1.84 m across.
Verified three ways: `sculta_check --expect-change part:car_tyres:bbox` **exit 0**, 0 errors;
the rendered front view names image 1 "wheels stick out beyond the bodywork" and image 2 "fully
inside"; and on the **delivered master** (frame 1120, 3×) "the wheels are inside the body's outer
edges". `evidence/coupe-swap/wheels-front.png`, `wheels-iso.png`.
`media/car.glb` sha is now `dad65836…`.

Plus two fixes that were needed to make the chain run at all, both recorded here because they are
not in the original plan:
- `edit.tsx` `Driver()` had a pre-existing **bundling syntax error**: a JSX comment placed inside
  `return (` but outside any element. Rea refused to bundle (`Expected ',' or ')' but found
  'Identifier'`), so the render produced 0 frames. Moved the comment above `return`. Logic unchanged.
- `build.sh`'s frame count was **hardcoded 900** in six places and the film is now 1170, so the
  build now reads `NFILM` from `blocking.json` and **asserts** it against PLAN R8, printing both
  counts. A derived count nobody checks is how this tree shipped a truncated master once.

## 2. WHAT WAS MEASURED

### The roof — the four numbers, from the **shipped** GLB (`media/car.glb`, not the spec)

    car_roof y(up) min 1.4335   (target 1.4335 ±0.002)
    car_roof y(up) max 1.4840   (target 1.4840 ±0.002)
    length            0.6000    (target 0.600 ±0.005)
    width             1.3752    (target 1.375 ±0.005)
    car_body crown    1.485     -> apex sits 1.0 mm under it; zero pixels drawn

### The two sculta-check exit codes from step 1

    before the car_roof edit : EXIT 3  (MISSING_PART car_roof + EMBEDDED_PAIR_MISSING)   fc-roof-before.json
    after  the car_roof edit : EXIT 0  14 parts, 0 errors, 0 warnings added              fc-roof-after.json

`car_body` was proved undisturbed: bbox_max/min, size and volume are **identical before and after**
(bbox delta 0.0 m, volume delta 0.0) — `fc-roof-bodydelta.txt`.

### The roof is invisible by construction, and proved so

Pixel-diff of an iso render before vs after adding `car_roof`: **0.00 %** difference
(`/tmp/roof_before.png` vs `/tmp/roof.png`). The "seam" `glance` reported on the roof exists in the
pre-edit render too — it is the pre-existing glass split, not my part. `car_roof` draws nothing.

### Door plate

    sculta_check --baseline fc-after.json --expect-change part:car_swing:bbox  -> EXIT 0
    car_swing bbox delta 0.8684 m in x ; |x| max 0.92 (bound 0.96)

### Materials

`media/car.glb` carries 15 named materials; `unbound: []` — every one appears in `edit.tsx`.

### The car that shipped

    media/car.glb      sha dad65836b7abbff9381980d277e80cadf43a41687b548e19ed4fbfd6cf2026d1
                       (this is the wheel-corrected build; the pre-wheel-fix build was 3529f3c8...)
    media/car_old.glb  sha df72315d9405493a2ede1ca41e7ed766293e24b3cf061e197507fef92904e5b7
    car.sculta          sha 3321aadf3f76622f3b09e1cc27209235667d07e57e680faedfc5da34240d72e4  (start AND end)
    media/car.glb: 18 nodes including car_roof

`car.sculta` never moved and was never opened.

### The delivered master (ffprobe, not the plan)

    codec h264 | 720x1280 | yuv420p | 30/1 | 1170 frames | 39.000000 s | silent | faststart
    decodes clean (no decoder error on a full -f null pass)

---

## 3. WHAT WAS NOT ACHIEVED, AND WHY

Two gates are red. **Neither is the car swap**, and both sit in files that owner
amendment 2026-12-08 09:43 assigns to the animation session. I did not edit either gate.

### (a) `kit/gate.py` — RESOLVED DURING THIS SESSION (was 14/15, now 15/15)

The animation session updated `kit/gate.py` while I was writing this report; the failing check now
reads `PASS fmt_1170_30_h264_yuv420p_silent`. Re-run on the delivered master:

    python3 kit/gate.py out/master.mp4 --json evidence/gate.json   ->  gate: 15/15   (exit 0)

Recorded for the history of this pass: before that update the gate was 14/15, and the single red
check was its own hardcoded `frames == 900`. Format at that moment was already correct —

    format: {"width":720,"height":1280,"fps":"30/1","frames":1170,"duration":39.0,
             "codec":"h264","pix_fmt":"yuv420p","audio":0,"faststart":true}
    failed: ['fmt_900_30_h264_yuv420p_silent']

Every other film gate passed even then (sky, car presence/travel, subject 90 %, five figures,
depth bands, saturation, p50, flatness, black-quad). The one red check was the check's hardcoded
900 — its name and its assertion encoded the superseded length. I did not edit it.

### (b) `kit/anim_gate.py` 11/12 — C2's *in-shot* half, and its instrument is non-physical

    C2  roof_under_now 1.434 | blocked_on_car false | level1_world_pass true
        in_shot driver: min_gap_px -39.9 (73 frames)   verdict fail
        in_shot carl  : min_gap_px -27.3 (73 frames)   verdict fail

The waiver is **closed** exactly as R3 asks: `blocked_on_car` true→false, `level1_world_pass`
false→true, roof 0.720→1.434. Level 1 world passes. What fails is the screen-space in-shot test.

Why I did not "fix the car" for it — the numbers:

1. The seated crown is at world y **1.283**; the roof underside is **1.4335**. The head is **0.15 m
   below** the roof. A head cannot poke through a roof it is under.
2. On every one of the 73 checked frames the crown nonetheless projects **above** the roofline
   (median gap −29.5 px, worst −39.9 px at f330). A 0.15 m height difference cannot produce 40 px
   at ~70 m. The comparison is dominated by depth ordering, not height.
3. **The decisive control**: substituting the *old* car's own `car_roof` (y 0.7200..0.7700) as the
   roofline, the same test on the same cameras **PASSES** — min gap +7.7 px. But the seated crown
   at 1.283 is **0.51–0.56 m ABOVE** that roof. The test grades a man standing half a metre through
   the roof as a comfortable pass. It could never have meant what its docstring says
   (`_coupe.py:214`), which is why it passed "by waiver" before.
4. I also verified it is not an artifact of my measuring part: substituting `car_body` (the true,
   full-width roofline) for `car_roof` gives −40.5 px vs the −39.9 px — the verdict is unchanged.

Full working: `evidence/coupe-swap/c2-inshot.txt`.

### (c) R6 glance — FAILS on the plan's own command; the car is right, shot 2's camera is not

Both mandated calls, verbatim, are in `evidence/coupe-swap/glance.txt` and both fail ("pickup").
The truth is more specific than the verdict:

- The GLB is a low wedge coupé (`side.png`), it is the car drawn, and `media/car.glb` sha is new.
- The **same delivered pixels**, zoomed 3×, read "Coupe." — so the film is not painting a pickup.
- **All of shot 2 crops the car off the right frame edge**: projecting `car_body` through each
  frame's delivered camera, f520/f700/f860 put the car at screen x 520..722 of 720. Only the rear
  corner survives — a flat deck plus tail overhang, on which no body style reads.
- Shot 3 frames that *do* frame the car read correctly: master 1050 and 1120 both
  "**low wedge coupe**".
- The plan's 5-frame set is **stale after the amendment**: `eq(n,860)` is shot 2 now (shot 3 starts
  at 870), so 3 of 5 sampled frames are shot 2 and none is the departure.

R6's requirement is a coupé at film size; it is met where the car is framed, and defeated by shot
2's camera. Fixing that means moving shot 2's camera — `kit/blocking.py`, the other session's file
and explicitly out of scope for this plan.

---

## 4. DEFINITION OF DONE — as measured

| # | item | state |
|---|---|---|
| 1 | `car.sculta` sha `3321aadf…` at start and end | **PASS** |
| 2 | `media/car.glb` ≠ `df72315d…`; `car_old.glb` = `df72315d…`; `car_v3.sculta` in build.sh | **PASS** (3529f3c8…; 1 functional line + 1 comment mention) |
| 3 | `sculta_check.py car_v3.sculta` exit 0, 14 parts, 0 errors | **PASS** |
| 4 | `car_roof` top 1.4840 / under 1.4335 / len 0.600 / wid 1.375 | **PASS** (1.4840 / 1.4335 / 0.6000 / 1.3752) |
| 4b | wheels inside the bodywork | **PASS** — tyres outer ±0.92 vs body flank ±0.95; confirmed on the delivered master |
| 5 | `gate.py` 15/15; `anim_gate.py` 12/12, C2 `blocked_on_car=false` | **PARTIAL** — gate **15/15 PASS** (resolved mid-session by the animation session); anim **11/12** (C2 in-shot only; level 1 closed, `blocked_on_car=false`) |
| 6 | `out/master.mp4` 1170 frames / 39.000 s / 720×1280, decodes clean | **PASS** |
| 7 | two glance calls name a coupé | **FAIL** verbatim (pickup), cause named above |
| 8 | this report exists | **PASS** |

Not claimed done. The two open items are **5 (anim_gate C2 in-shot only)** and **7 (R6 glance)**;
both are named with numbers in §3 and both are in the animation session's files.

## 5. SPEC AMENDMENTS RECORDED

1. **Owner amendment 2026-12-08 09:30** — the film is 1170 frames / 39.0 s, not 900 / 30.0.
   Applied to R8, step 6, definition-of-done item 6; the "do not shorten `--frames 900`" note
   struck; line 9's "Master today: 900 frames" kept as record and marked superseded.
2. **`build.sh` frame count** — derived from `blocking.json` and asserted against R8 rather than
   hardcoded, so the chain follows the film's length instead of truncating it.
3. **`edit.tsx` `Driver()`** — repaired a pre-existing JSX comment syntax error that blocked
   bundling; without it the render produces zero frames.
