---
name: gta-sa-film
description: Make a short silent vertical film that reads as a 2004 GTA San Andreas PS2 cutscene — painted procedural surfaces with baked light, a flat-luminance gradient sky, alpha-cut foliage cards, a low-rise street, and a code-built rigged cast. Use when the user asks for a GTA / San Andreas / PS2-era open-world look, a machinima in that style, or another film with painted low-poly surfaces and a gradient sky.
license: Proprietary. This repository's own work; no Rockstar assets are shipped or copied.
metadata:
  author: workspace
  version: "1.0"
  engine: raea
  geometry: forma
---

# GTA San Andreas PS2-style film

One silent vertical film that reads as a Los Santos street shot on a PlayStation 2: painted
walls, a big flat blue sky, palms as cut cards, and people built from a few hundred triangles.
Everything is generated from code — no scanned textures, no downloaded models, no reference
frames shipped.

The look is judged against **measurements of authentic San Andreas cutscene frames**, not against
taste and not against any earlier render of ours. That is the discipline this skill exists to
enforce: every claim below is a number that came out of `scripts/` on real frames.

## Read first, in this order

1. `STYLE_CARD.md` — the fixed look, the measured numbers, and the explicit "vary freely" list.
2. `references/PIPELINE.md` — the six stages and the division of labour between forma and raea.
3. `references/MEASUREMENT.md` — the gates, and **the four measures that were wrong** before they
   were calibrated against the reference. Read this before trusting any number.
4. `kit/README.md` — the reusable generators.

Then start a film. Do not read other films' source.

## The one rule that decides whether it works

**Every surface is painted and every metric is calibrated against the reference before it gates
anything.**

An untextured render measures `flat` 0.79-0.90; authentic San Andreas measures 0.037-0.657. That
single number separates the two populations with no overlap, and it is why the first fix is
always textures.

The corollary is harder and cost this project several hours: **a gate that fails its own
reference is measuring the wrong thing.** Four shipped measures did exactly that — they scored
the twelve authentic frames as failures. Each was rewritten to reproduce the reference before it
was allowed to judge the film. See `references/MEASUREMENT.md`.

## Format

720x1280, 30 fps, 900 frames, 30.000 s, silent, no HUD, no captions.
h264 / yuv420p / faststart / no audio stream.

Render at 540x960 and Lanczos to 720x1280. **The softness is the era read** — a native 720 render
looks modern no matter how the surfaces are painted.

## Build a film

```bash
python3 scripts/new_film.py /workspace/films/NNN-slug     # scaffold from this skill's kit
cd /workspace/films/NNN-slug

python3 kit/textures.py          # painted surfaces -> tex/*.png + tex/manifest.json
python3 kit/street.py            # the set -> set.forma, cards.forma, scene/lint.txt
python3 kit/cast_export.py       # the cast -> media/cast/*.glb
bash build.sh                    # geometry -> uvbake -> raea -> upscale -> grade -> encode
python3 ../.agents/skills/gta-sa-film/scripts/gates.py out/master.mp4
```

`build.sh` in the scaffold is the whole chain and is the thing to keep working. It fails loudly:
a bad texture seam, a floating prop, a wrong frame count or an incomplete encode stops the build
rather than shipping.

Iterate on frames, not on renders:

```bash
python3 kit/probe.py 60 400 700        # three frames through the real chain, measured
```

That is 45 s for one frame. A 900-frame build is ~7 min. Look at frames, name one fault, fix it,
probe again — do not run the full build to find out whether a wall is the right colour.

## The six fixes, in the order they matter

### 1. Paint the surfaces, and bind them in raea

`forma` builds geometry only — its `mat()` carries a colour and nothing else. So the binding
happens in `raea`:

```tsx
<StandardMaterial
  material={material}                                  // matches the glTF material name
  base_color_texture={staticFile("tex/stucco_lit.png")}
  uv_transform={Affine2.fromScale([1 / metres, 1 / metres])}
  perceptual_roughness={1} metallic={0} reflectance={0}
/>
```

- One 128-256 px map per surface, painted in numpy/PIL, **with the light baked in**.
- Textures are periodic **by construction** — FFT noise for the stochastic fields, patterns
  snapped to the tile grid, and a `wrap_error()` on every result. A tile that would show a seam
  fails its own test instead of failing on screen.
- Each map declares the real-world size of one tile in metres. `kit/uvbake.py` bakes
  world-scale UVs in metres by dominant-axis projection, so a 2.4 m stucco tile is 2.4 m on any
  face, and `uv_transform` is the only place tiling is decided.
- 5-bit ordered (Bayer) dither as the era finish, on every map. It is what makes an 8x8 block
  have a non-zero standard deviation, which is precisely what `flat` measures.

### 2. The sky is a gradient — and its *luminance* is flat

This is the correction that matters most and the one nobody guesses.

Authentic San Andreas holds its sky at **one value** from the top of frame to the horizon and
carries the gradient in **saturation**:

| frame | top of frame | at 30 % | luminance |
|---|---|---|---|
| 03 street, day | `#53ABF4` | `#4FADFB` | 152.8 → 154.0 |
| 05 street, dusk | `#4EAEFD` | `#4DAEFE` | 154.1 → 154.2 |

A modern sky does the opposite — deep blue zenith, bright horizon — and that is what the first
pass painted: luminance 112 → 159 down the top 40 %. The gate flagged it as "bands" and was
right, because the whole gradient had been spent on value.

So: strong blue at the top, **desaturating** to a cool pale grey-blue at the horizon, value
near-constant, and no warm band (a warm horizon belongs to sunset shots, not this daylight one).
Put the image on a **camera-facing card sized from the frame's own frustum**, not a sphere — on a
card an image row *is* a frame row, so the horizon lands on the composition's horizon row; on a
sphere the same decision is a rotation, and a rotation drags the pole and the seam into frame.

### 3. Foliage is alpha-cut cards, and cards must not cast shadows

```tsx
<StandardMaterial alpha_mode={{ Mask: 0.5 }} cull_mode="None" double_sided />
```

Two separate lessons, both learned the hard way:

- **Draw the frond as a mass, not a wire.** 74 leaflets 2-4 px wide is 1-2 cm on a 2.6 m card,
  which at 20 m through a 24 mm lens is *sub-pixel*: the alpha mask samples it as a dotted grid.
  The palm read as a whisker and as a moiré screen. The reference's palm is a dense soft mass
  whose edge is serrated, so draw wide (10-20 px) overlapping leaflets and let only the tips
  separate.
- **Exclude foliage from the shadow maps.** A masked card in a shadow map is sampled per texel,
  so a 1-2 cm leaflet becomes a regular dotted lattice projected across every wall behind it.
  This was the loudest remaining artefact. Emit foliage as its **own GLB** and draw it with
  `receiveShadow={false} shadow={false}`; the solid trunks keep their shadows.

### 4. Build the street low-rise and wide

The reference's Los Santos is **one-storey commercial with a parapet**, and the roofline sits
*below* the horizon so the sky runs down the street unbroken. A 5.2-6.4 m two-storey street in
9:16 becomes a canyon: the near roofline reaches 10 % of frame and the skyline measures 0.37
where the reference's three street frames measure 0.505-0.588.

- Facade heights 3.5-4.9 m. Far terraces 3.6 m falling to 2.4 m — they must **not** close the
  vanishing point.
- Road half-width 5.2 m, kerb 0.75, walk 2.6, facade at ±8.55.
- Generate the street from a component library with a **lint pass** (floating parts, same-material
  overlaps, prop count). A loop lands 900 solids on a grid correctly; a person typing 900 lines
  does not.
- **When the road widens, the props and the cast must move with the kerb.** Keeping a lamp at the
  old x put five lamps, three hydrants and four bins standing in the traffic lane, and left the
  man in the road rather than on the pavement.

### 5. The cast is parametric, with a painted atlas

`kit/cast.py`: a 27-row ring-loft **head and neck in one shell**, lofted torso/hips/arms/legs/feet,
a hair shell that follows the skull, **one 20-bone skeleton shared by every actor**, two-bone
weights from distance to bone segments, and one 256 px atlas with a dedicated face region.

- 1000-5000 tris; head 1/7 of height. Ours: 3300 tris, 1/7.00, feet at y = 0.0000.
- Face: modelled nose, brow, ears, jaw; painted eyes with a catchlight; six flat skin values, no
  gradient, no specular.
- `python3 kit/cast_export.py` now measures G-CAST itself and writes `evidence/cast-gcast.txt`:
  tris, head ratio, foot contact, nose projection, ear projection, arm hang, hair facing, and the
  open-edge count of the head shell. A fail exits non-zero, so `build.sh` stops.

**The head and the neck are one loft.** A head ball plus a neck cylinder seams under the jaw, and
the chin overhangs the neck exactly where a 200 % crop looks. One loft from crown to collar
(yf 0 -> 1.19, chin at 1.00) has no join: the jaw is a change of ring shape (zf drops 0.31 -> 0.20
between yf 0.88 and 0.975), and the shirt collar hides the bottom. The head shell is measured:
`head_open` must be 0.

**Pack the columns toward the front, and close the ring at the BACK.** Uniform-in-angle columns
spend most of their vertices on the skull and leave the nose 1.5 vertices wide, which is a crease
down a plank. 34 columns at 0/5/10/15/21 deg ... 180 give the nose three. And the ring's closing
edge carries a UV discontinuity: put it at the back where the hair covers it, or the strip
stretches across the face region and paints a bright stripe down the middle of the face.

**Orient every shell by construction, and measure it.** The hair was wound the wrong way, so every
normal pointed into the skull, it shaded with ambient only, and it rendered as a flat dark cap.
Winding depends on the ring's direction (front->back or back->front) and on the order of the
section list, so `orient_outward()` tests signed area against each part's centroid and flips it;
`gcast()` then reports `hair-facing`, the mean dot of hair normals with the outward direction
(+0.94 now, -0.94 when it was broken). Never ship a `skins`-shaded cap you have not measured.

**The deltoid is part of the arm loft, not a ball parked on it.** A sphere at the joint gives a
knob with three seams around it (shirt/knob, knob/arm). One skin loft from a hidden top ring at
0.812 H through the deltoid (r 0.060 at 0.800 H) down to the wrist gives one continuous form; the
vest crosses it and the armhole is the intersection curve. The visible arm then cannot read as a
detached rod, whatever the pose.

**Coincident rings z-fight.** The trouser top was at the shirt hem, and the delivered frame showed
a sawtooth of cream over denim. The trouser ring belongs *inside* the shirt (0.545 vs a 0.535 hem).

**Two more, learned on the kit itself.** `preview.py`'s camera sits at -z while the cast faces +z,
so its yaw must include the 180 deg turn or every "face" preview is a picture of the back of the
head - which is what it was, and it made a UV seam look like a modelling error. And
`composition.LEGS_FRAC` (denim block / figure height) is *declared from the mesh*: 0.473 for this
cast. It was 0.495 for the previous one, and leaving it there under-read the subject by 5 %, which
dropped a 22 % wide shot under G-FRAME.

**The hips loft must be wider than both thighs together**, or the legs read as split.

### 6. One sun, weak fill, warmth applied once in the grade

- Key `#FFF0DC` at 7300 lux, ambient `#9C9890` at 520. Elevation ~32° so a 5 m facade cannot
  throw its shadow across the roadway.
- **Do not put the golden hour in the lights.** With a warm key and a warm fill, a neutral albedo
  came out `#5A3E22` and the road measured (90, 62, 34) against the reference's `#46423C` — an
  orange street, uncorrectable afterwards. Neutral light plus **one** warm grade (soft light,
  12 %, `#FFB877`) can be corrected.
- Matte everywhere: `perceptual_roughness={1}`, `metallic={0}`, no normal maps, no specular.
- Hard shadows, `filter="hardware"`. No bloom, DOF, grain, motion blur or vignette.

## Gates

`scripts/gates.py` measures the delivered master and prints pass/fail per gate.

| gate | criterion | threshold |
|---|---|---|
| G-FMT | 720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, no audio | exact |
| G-FLAT | fraction of 8x8 greyscale blocks with std < 1, at 960 wide | ≤ 0.68 |
| G-SAT | mean HSV saturation | ≥ 0.30 |
| G-PAL | ΔE per named region (sky, asphalt, foliage) vs the reference | ≤ 12 |
| G-SKY | largest adjacent step in mean luminance across five slices of the top 40 %, **sky pixels only** | ≤ 12/255 |
| G-FRAME | subject 22-45 % of frame height where a subject is present; skyline 42-62 % where visible | both |
| G-CAST | 1000-5000 tris, head 1/7, feet at 0 | inspect |
| G-REPRO | one command rebuilds; pixel diff ≤ 0.1 % of pixels over 8/255 | |

**Measure the delivered file, not the source frames.** A gate measured on the source is a claim
about the source.

Achieved on the shipped film: flat 0.261-0.458, sat 0.372-0.439, worst ΔE **10.2**, sky step
2.2-2.4/255, subject 0.234-0.376, skyline 0.434-0.441 — **all six pass**, with the skyline the
tight one against its 0.42 floor (see the 2° tilt in `STYLE_CARD.md`). Full table in
`references/MEASUREMENT.md`.

## What to do when a gate fails

1. Run `scripts/gates.py` and read *which* number failed.
2. Ask whether the measure reproduces the reference. Run `scripts/calibrate.py` — it measures the
   reference corpus with the same code. **If the reference fails, fix the measure first.** This
   is not hypothetical: `sky_steps`, `subj_h` and `horizon` all had to be rewritten for exactly
   this reason.
3. Only then change the film. One change, one probe, one measurement.
4. A repair is kept when a failing gate improved **and no passing gate regressed**.
5. **If a colour is wrong, suspect the material binding before the hex.** Both silent killers in
   this style are material-path bugs, not palette bugs: `unlit` inside a `<Model>` drops the
   `material` override and the mesh draws the glTF's own white sheet (use `flat` on the Model);
   and a build step that skips existing outputs ships a master graded from an earlier run, so the
   probe and the master disagree about the same texture. See `references/MEASUREMENT.md` §3.

## Known non-defects

- `raea render` warns "No audio device found" — the film is silent by design.
- `raea render` exits non-zero in a post-render goal step (`Cannot find package 'react'`). The
  frames are complete; `build.sh` keeps `|| true` and verifies the frame count instead.
- `raea` warns that `Tonemapping::None` makes deband-dithering a no-op. Harmless here: the dither
  is in the texture maps, not the output stage.
- The encoder occasionally drops frames ("partial file"). `build.sh` retries until the file
  decodes clean and holds 900 frames.

## Do not

- Do not ship reference frames, or any Rockstar asset, name, logo or copied location layout.
- Do not read other films' source. Output only.
- Do not run the full build to answer a look question — probe three frames.
- Do not add a second sun, bounce light, AO pass, bloom, DOF, grain or vignette. Each is a
  modern-only tell and each is listed as a failure in `STYLE_CARD.md`.
- Do not raise a facade above 5 m without re-measuring the skyline.
