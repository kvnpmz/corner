# MEASUREMENT — the gates, and the four measures that were wrong

This file exists because the expensive part of building this style was not drawing it. It was
building instruments that are honest. Four shipped measures scored the *authentic reference* as a
failure. Each was quietly gating the film against the wrong property, and each one hid a real
fault behind a fake one.

Read this before trusting any number from `scripts/gates.py`.

---

## 1. The gates

| gate | criterion | threshold | reference measures |
|---|---|---|---|
| G-FMT | 720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, no audio | exact | |
| G-FLAT | fraction of 8x8 greyscale blocks, std < 1, at 960 wide | ≤ 0.68 | **0.037-0.657** (median 0.343) |
| G-SAT | mean HSV saturation | ≥ 0.30 | 0.17-0.59 |
| G-PAL | ΔE per named region vs the reference | ≤ 12 | by construction |
| G-SKY | largest adjacent step across 5 slices of the top 40 %, sky pixels only | ≤ 12/255 | 0.4-10.2 |
| G-FRAME | subject 22-45 % where a subject is present; skyline 42-62 % where visible | both | subject 0.0-0.30; skyline 0.505-0.609 |
| G-CAST | 1000-5000 tris, head 1/7, feet at 0 | inspect | ours 2286, 1/6.87, 0.0000 |
| G-REPRO | one command rebuilds, pixel diff | ≤ 0.1 % over 8/255 | |

Frames are normalised to **960 px wide** before measuring. Without that, every high-frequency
comparison is a comparison of resolutions.

### The shipped film's numbers (measured on `out/master.mp4`, all six gates passing)

Recorded here because a threshold table with no achieved value tells you nothing about the
margin you are designing against.

| gate | result | threshold | margin |
|---|---|---|---|
| G-FMT | 720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, 0 audio | exact | — |
| G-FLAT | 0.261-0.458 (median 0.438) | ≤ 0.68 | 0.22 |
| G-SAT | 0.372-0.439 | ≥ 0.30 | 0.07 |
| G-PAL | worst **10.2** (asphalt); sky_top 4.3-5.0, foliage 1.1-3.4 | ≤ 12 | 1.8 |
| G-SKY | 2.2-2.4 (five slices: e.g. 156.4→158.9→161.1→162.8→162.8) | ≤ 12/255 | 9.6 |
| G-FRAME | subject 0.234-0.376 where present; skyline 0.434-0.441 where visible | both | 0.01 on skyline |

Two things to read off that table. **G-FLAT at 0.261-0.458 sits inside the reference's own
0.037-0.657**, which is the point of the gate — it is a comparison to authentic frames, not a
push to the maximum. And **the skyline is the tight one**: 0.434 against a 0.42 floor. That is
not luck, it is the 2.2° upward camera tilt described in `STYLE_CARD.md`; on a 9:16 frame with a
24 mm lens the vertical field is 53°, so a level camera puts the skyline at 0.40 and fails.

### Retired gates, with reasons

- `LIGHT-1` luminance percentiles 25/85/155 — arithmetically impossible in 9:16 with a 44 % sky,
  and the reference itself spans p50 21-157.
- `hf` (mean absolute first difference) — overlaps between the reference and the film, so it
  cannot separate them. Recorded, never gated.
- 11 fixed palette tones — the reference has no canonical eleven.

---

## 2. The four measures that had to be rewritten

Each is a case of the same mistake: **a measure that does not reproduce the reference cannot gate
a film.** The fix is always to run the reference through the measure first.

### `sky_steps` — it was measuring the set, not the sky

**Shipped:** mean luminance of five slices of the top 40 %, **every pixel**.
**Result:** frame 07 (alley) scored **48.7** and frame 12 (dawn) **23.0**. Both are authentic
San Andreas. Their slices contain a lit wall and a roofline, and the measure called that a band.

**Rewritten:** the same five slices, but **sky-mask pixels only**, and only the contiguous run of
sky-bearing slices is compared (a slice with no sky says nothing).
**After:** reference 0.4-10.2. Frame 07 goes 48.7 → **1.5**.

This is the change that matters most for this style: the gate names "the sky is a gradient", so
the measure has to look at the sky.

### `subj_h` — it could not find the subject

**Shipped:** the darkest 8 % of the frame, bbox height over frame height.
**Result:** 0.72 for a frame where it had selected a palm trunk; 0.09 for a frame whose man is
31 % of frame height by construction; 0.0 for the reference's four-man shot.

Two attempts were made and both were guesses:

- *deviation from the row's background* — returns 0.0 on frame 03, because four overlapping
  figures fill the lower half and there is no background left to deviate from.
- *largest figure-shaped component* — works on a plain backplate, picks window mullions on a
  shopfront.

**Final:** measure it from what the film actually declares. The cast is built by `kit/cast.py`
from a known atlas, so the subject is found as **denim-like pixels** — blue at or above red,
luminance 55-152, saturation 0.04-0.32, not green-dominant — and the bbox of the largest
figure-shaped component is the measurement.

Calibration note: the declared trouser albedo is `#38495E`, but the **rendered** denim measures
(92, 99, 104) — 36/255 brighter through a 7300 lux key and the 12 % grade, and no longer
blue-dominant. A match against the declared hex misses the subject entirely. The mask is a colour
*class* calibrated on the render, and this is recorded so a future session can re-check it.

Limit, stated rather than hidden: this works because the film's cast has a declared palette. It
is not a generic person detector and is not presented as one.

### `horizon` — it was reading a widescreen rule in a vertical frame

**Shipped:** the lowest row where more than half of the **full frame width** is sky.
**Why that was written:** on the reference's 2.49:1 frames the buildings sit in the outer thirds
and it returns **0.505-0.588** on all three street shots.
**In 9:16:** the horizontal field is a third as wide, so the street fills the frame edge to edge
and the full-width share never reaches 0.5 below the roofline. The *same composition* measured
0.10-0.37. **The number moved because the aspect ratio moved.**

A second form — the end of each column's first run of sky from the top — is right on the
reference but wrong on our frames, where a power line crosses the sky 5 % down and truncates the
run: it reported 0.34 for a frame whose skyline is plainly at 0.55.

**Final:** the **lowest** sky row in each central column. A wire or a frond is a *gap* inside the
sky, not its end, and the sky ends where the buildings start. Columns under **30 %** sky are
inside a wall and do not vote; "not visible" (under 25 % of central columns voting) is 1.0, which
is what an interior is.
**After:** reference 0.526-0.609. Ours 0.342-0.447.

**One more correction, later, and it is the same mistake as the others.** The column bar started
at 40 % and that was a number I had guessed while a rendering bug happened to be in the frames.
With the bug fixed, a legitimate street shot voted only **23.6 %** of its columns and the gate
reported "not visible" (1.000) for a frame plainly full of sky — a gate hiding the thing it
measures. Against the reference corpus the bar is not sensitive (the three street frames read
0.446-0.622 at either 30 % or 40 %), so 30 % is the honest setting: it is the lowest bar at which
the reference's own numbers are reproduced, and it does not drop real sky columns.
**Rule, learned twice now:** when a threshold has an unexplained round number in it, find the
measurement that justifies it or remove it. A guessed threshold does not fail loudly — it returns
a plausible number for the wrong frame.

### `palette` — fixed boxes that sampled the wrong surface

**Shipped:** mean colour of fixed rectangles — asphalt at y 0.80-0.95, foliage at y 0.10-0.40.
**Result:** on a shot whose bottom is *pavement*, the "asphalt" box returned `#ECD9BB` — ΔE 60.8.
On a shot with no palm, the "foliage" box returned `#63B2F0` — the **sky** — ΔE 73.3.

**Final:** find the surface, do not assume a box contains it.

| region | mask |
|---|---|
| asphalt | luminance 35-128, saturation < 0.14, not blue-dominant |
| foliage | green beats red **and** blue by 6, luminance 40-190 |
| sky | blue-dominant, bright |
| stucco | red beats green by 12, green beats blue by 8, bright |

A region with no such surface returns `None` and is **skipped**, not scored against a colour it
is not: a frame with no palm has no foliage to be wrong about.

Calibration note: this mask measures the reference's own foliage at **`#344730`** (median over 9
frames), not the hand-sampled lit-frond `#4E6A33`. Gating against the lit-frond value fails the
reference on its own frames at ΔE 26-36. Foliage is therefore compared against the *measured
canopy median* and the lit-frond sample is kept as the design target, with the difference stated.

---

## 3. Geometry traps that are not metric errors

Found by measuring, and mostly invisible in a contact sheet.

### Widening the road strands everything that stood at the old kerb

Road half-width 3.9 → 5.2 moved the kerb 1.3 m out from under five lamps, three hydrants, four
bins, two meters, the tyre stack and the shunt box. They stood in the traffic lane. The man, at
his old `x = -4.38`, stood in the road too.

**Rule:** props and cast are positioned *relative to the kerb*, and when the kerb moves they move
with it. A prop the width of a lamp post does not look wrong on its own — it looks wrong next to
the kerb line.

### A two-storey street in 9:16 is a canyon

Facades at 5.2-6.4 m put the near roofline at 10 % of frame and the skyline measured 0.37 where
the reference is 0.505-0.588, because the frame was wall from the top down. Nothing in a single
frame says "too tall"; the sky share does.

### A camera `unlit` inside a `<Model>` draws the model's own white material

The worst bug of the build, because it is silent and it looks like a colour mistake.

`StandardMaterial`'s unlit branch compiles to a `MeshBasicMaterial` and **drops the `material`
prop on the way**. Inside a `<Model>` that prop is the only thing saying *which* glTF material
to re-cover, so an unlit override lands nowhere: the mesh keeps the glTF's own material — white,
alpha `Opaque` — and draws as a **solid white sheet**. Two builds shipped that as "the palms are
white". It also poisoned the palette gate rather than failing it: `sky_mask` accepts any pixel
with blue ≥ red and grey > 0.35, so the white sheet counted as *sky* and dragged the measured
skyline from 0.40 down to a passing 0.446.

The second obvious route fails too. Black base + the map again as `emissive` does not work
either: a Model's material override carries `base_color`, `emissive`, `roughness` and `metallic`
but **not the map bindings**, so the emissive factor stays plain white and the cards clip to 255.

**What works:** keep an ordinary lit material and put **`flat` on the `<Model>`** — "its surfaces
without light: shape and colour alone". Measured, a frond comes out at exactly its painted value
(mean 47,71,50 against the `#2D4430` target, 0 % white pixels) and the alpha cutout still cuts.

**Rule:** after any change to a material path, render one card against a known background and
*count its pixels*. A white sheet is obvious at 4× zoom and invisible at thumbnail size, and a
wrong-looking colour is much likelier to be a material that never bound than a hex that needs
tuning.

### A build that skips work ships a stale master, and every gate then measures the old film

`grade_dir.py` skipped frames that already existed so an interrupted run could resume. Combined
with an upscale step that *did* rewrite its folder, the grade step found 900 files in
`out/graded`, graded none of them, and the encode shipped a grade from an earlier build.

It presented as **"the look fix did not work"**: the probe (which writes its own stills) measured
the new grade at foliage ΔE **3.4** while the master's own frames measured **20.2** — the same
material, two different numbers, because one path had re-graded and the other had not. Two builds
were spent re-tuning a texture that was already correct.

**Fix:** re-grade everything every build, `rm -rf out/graded` first, and raise if the output
count disagrees with the input count. **Rule:** any "skip if output exists" shortcut in a build
chain is a correctness bug, not an optimisation, unless the staleness is checked. When two parts
of a project disagree about the same material, suspect the pipeline before the material.

---

## 4. How to check a measure

```bash
python3 scripts/calibrate.py            # runs every measure over the reference corpus
```

It prints the reference's distribution for each gate. If the reference does not sit where the
skill says it does, the measure drifted and the gate is meaningless until it is fixed.

This is cheap and it is the first thing to run in a session. It cost hours, twice, not to.
