# STYLE CARD — GTA San Andreas PS2-style film

**This is a vocabulary measured from authentic frames, not a shot list.** Nothing here describes
a story, a route, a beat or a camera move. If you find yourself copying a shot out of a previous
film, you are not using this card.

Every number below came from twelve authentic San Andreas cutscene frames by running this skill's
own `scripts/`. They are the numbers the gates use.

---

## 1. Fixed — the style

### Format

720x1280, 30 fps, 900 frames, **30.000 s**, h264 / yuv420p / faststart, **no audio stream**.
Silent, no HUD, no captions, no lettering of any kind (G-PURE). Render 540x960, Lanczos to 720 —
the upscale *is* the era read.

### Surfaces — painted, with the light baked in

| property | value |
|---|---|
| map size | 128-256 px (a card may be 512x256) |
| generator | seeded numpy/PIL, deterministic |
| periodicity | exact by construction; `wrap_error()` on every tile |
| declared size | `metres` per tile, e.g. 2.4 m stucco, 3.0 m asphalt, 1.2 m brick |
| finish | 5-bit ordered (Bayer) dither |
| binding | `base_color_texture` + `uv_transform` in raea; forma cannot carry an image |

Bare colour is a failure: an untextured render measures `flat` 0.79-0.90 against authentic
0.037-0.657. **Target ≤ 0.68, and the reference median is 0.343.**

### Palette — measured regions

| region | reference | note |
|---|---|---|
| sky, top of frame | `#4FAAF6` | strong blue; must measure ΔE ≤ 12 |
| sky at the horizon | `#8DA0AD` … `#979FA2` | cool pale grey-blue, *not* warm |
| sky luminance | ~153, flat top→horizon | 152.8→154.0 on frame 03; 154.1→154.2 on 05 |
| asphalt, daylight | `#46423C` | warm neutral, R-B positive, one of the *lighter* surfaces |
| asphalt, shade | (33, 27, 24) | |
| stucco, lit | `#DFC29B`-ish | the hue shifts in shadow, value alone never carries it |
| foliage | `#4E6A33` lit frond; `#344730` canopy median | desaturated olive, never yellow, never saturated green |
| skin | `#9C6642` mid, 6 flat planes | no gradient, no specular |
| denim | `#3F5675` | |
| saturation, mean | 0.30-0.59 (reference), **gate ≥ 0.30** | ours was 0.29-0.36 before the surfaces were painted |

The golden hour is **one warm grade** (`#FFB877`, soft light, 12 %). It is never in the lights.

### Sky

A gradient, **never bands.** Strong blue overhead, desaturating toward the horizon, luminance
near-constant. Largest adjacent step across five slices of the top 40 %, sky pixels only:
**≤ 12/255**; the reference measures 0.4-10.2 and ours 2.3-2.5.

Delivered as one image on a **camera-facing card sized from the frustum**, so an image row is a
frame row and the horizon lands on the composition's horizon row.

### Foliage

Alpha-cut cards, `alpha_mode={{ Mask: 0.5 }}`, double-sided, **excluded from the shadow maps**
(`receiveShadow={false}`). Fronds are dense overlapping leaflets with serrated tips — a mass, not
a wire, and not extruded boxes. Palms stand at or beyond the horizon and read as skyline.

**Painted, not lit:** put `flat` on the foliage `<Model>`. Dynamically lit, the same frond
measured luminance 70 on the sunlit shot and 16 on the shade-side departure — a 4.4× swing across
one film — because a double-sided card's normals face every direction. The reference's canopy sits
within a few points of one value across all twelve frames, so 2004 foliage was painted.

Do **not** reach for `unlit` on the card's material: inside a `<Model>` it silently drops the
`material` override and the card draws as a solid white sheet. Do not use black-base-plus-emissive
either; a Model's override does not carry map bindings, so it clips to white. `flat` on the model
is the only path that keeps both the override and the alpha cutout. See
`references/MEASUREMENT.md` §3.

### Light

One directional key + one weak ambient. No bounce, no AO, no rim, no specular on skin.
Hard shadows. Key `#FFF0DC` @ 7300 lux, ambient `#9C9890` @ 520, elevation ~32°.
No bloom, DOF, grain, motion blur, chromatic aberration; vignette ≤ 4 %.

### Set

A wide **low-rise** street: road half-width 5.2 m, kerb 0.75, walk 2.6, facades ±8.55.
Facade heights **3.5-4.9 m** — one storey with a parapet, roofline *below* the horizon. Far
terraces 3.6 m falling to 2.4 m and never closing the vanishing point. Every prop textured; no
bare cuboid above 0.5 m on screen. Busy with small objects — a sparse street reads as modern.
Signs are blank bands: no readable words.

Every prop stands on a **pavement**. When the road widens, the props and the cast move with the
kerb.

### Cast

| property | value |
|---|---|
| budget | 1000-5000 tris per character; ours 3300 |
| head | 1/6.8 to 1/7 of height; ours 1/7.00 |
| feet | y = 0.0000, separate blocks |
| face | modelled nose, brow, ears, jaw; painted eyes with catchlight; lips as a shallow recess |
| hair | 2-4 flat tonal masses, no strands, no cards |
| hands | present, 8-sided, thumb distinct |
| texture | one 256x256 atlas, 6 flat skin values plus flat feature colours, nearest filtering |
| pose | arms at sides or in gesture; **never a T-pose** |
| skeleton | one 20-bone rig shared by every actor |
| gutter checks | nose >= 1.5 cm proud, ears >= 0.5 cm proud, hair normals outward, head shell closed |

The arms hang from the deltoid, outside the chest loft. The hips loft must be wider than both
thighs together, or the legs read as split.

### Camera

Camera height 1.45-1.70 m. Static, or drift ≤ 2 px. Hard cuts only, on a gesture or a beat —
never a dissolve. Re-derived for 9:16, and stated as a known deviation from the era's anamorphic.

| shot class | subject height | skyline |
|---|---|---|
| wide / establish | 22-30 % | 45-58 % |
| medium | 35-50 % | occluded or 42-55 % |

`horizonRow` 0.455 on every shot. **Tilt UP ~2° on a wide 9:16 shot** — this is the one place
"level" is wrong. Level was the first answer and it measured a skyline of 0.401 against a 0.42
floor: a 24 mm lens on 9:16 has a **53° vertical** field (the reference's 2.49:1 frames have far
less street in them), so a dead-level camera spends 40 % of the frame on road. 2.2° up puts the
skyline at 0.44 and drops the sky image's own baked horizon onto the world skyline instead of 5 %
off it. Level remains right for mediums.

### Post and delivery

540x960 → Lanczos 720x1280 → one warm soft-light grade at 12 % → one h264 crf 16 encode.
The chain is lossless end to end: never derive the master from a lossy intermediate.

---

## 2. Free — decide per film, and decide differently from the last one

These are **not** the style. Every one must be authored for this film:

- **Time of day** — dawn, day, dusk, night. Only the *daylight* sky is above; a sunset has a
  warm horizon and the sky rules change with it.
- **Weather and heat** — haze, dust, still air.
- **Interior vs exterior.** Interiors are genuinely dark (reference p50 21-100), not lifted.
- **The street's identity** — which blocks, what heights, where the cross streets land, how many
  props and of what kind.
- **Cast age, build and dress** — `kit/cast.py` takes height, build and five colours; every actor
  shares the skeleton.
- **Shot count, order and duration** — 3 is not a rule. Neither is 30 s per shot.
- **Camera height within the band, and which shot class carries the story.**
- **The story.** What the man does, and what the car does.

### The test

For anything you are about to copy from an earlier film, look at that film's frames and ask:

> Is this the style, or was it a choice of that one film?

Style: painted surfaces, flat-luminance gradient sky, card foliage, low-rise wide street, the
one-sun light, the palette, the soft output, the cast proportions.
Choice: the street, the time of day, the shots, the blocking, the story.

When in doubt it is a choice — put it on this list and author it.

---

## 3. What would break it

Any of these is a failure, not a style decision:

- a flat untextured slab over 15 % of frame
- a banded sky, or a sky whose luminance ramps across the top 40 %
- extruded-box foliage, or a palm that reads as a whisker
- foliage casting a stippled shadow lattice onto a wall
- specular on skin, or a PBR metal reflection
- bloom, AO crease, rim light, DOF, grain, 1 px edges
- a T-pose, a visible neck seam, feet off the ground
- readable brand text, a Rockstar name or logo, a modern HUD
- props standing in the road; a lamp or a bin at the old kerb
- a two-storey canyon in 9:16
- a master derived from a lossy intermediate
