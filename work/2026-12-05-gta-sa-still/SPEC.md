# SPEC-gta-sa-still — one frame, GTA San Andreas street, code-built

**Status:** ready to execute. **Owner:** whoever runs it. **Created:** 2026-12-05.
**Deliverable:** one PNG. Not a film, not a clip, not a turntable.

Every MUST below has an ID, a measurable check and a named evidence file. A clause with no
evidence file did not pass. If a clause cannot be met, say so in the final report — do not
quietly reinterpret it.

---

## 1. Purpose / non-goals

Produce a single still frame that reads, at 100% zoom, as a 2004-era PlayStation 2 open-world
game: a low-poly male character seen from behind at street level in a sun-bleached town, with
the game's HUD burned in.

**Non-goals:** no animation, no second camera angle, no audio, no story, no text caption other
than the HUD, no photoreal skin, no modern engine look (no SSR, no PBR metal, no bloom haze, no
depth of field), no imitation of any specific character or logo, no assets ripped from a retail
game. Style, not IP.

## 2. Frozen inputs

| Item | Value |
|---|---|
| forma | 0.4.5, `/workspace/tools/forma/target/release/forma` |
| raea | 0.1.14, `/workspace/tools/raea-dist/raea/bin/raea` |
| Style evidence | `/workspace/subtitles/ps2-era-blender/all-transcripts.txt`, `/workspace/subtitles/blender-for-gta-modding/all-transcripts.txt`, `/workspace/subtitles/MODELING-PROCEDURE.md`, `/workspace/work/2026-12-05-ps2-style/style-v2.md` |
| Working dir | `/workspace/work/2026-12-05-gta-sa-still/` |
| Allowed downloads | none. Everything is code-built (forma primitives, raea meshes) or a font already on the machine. |
| Forbidden | any retail game asset, any downloaded character model, any diffusion model output |

**Division of labour.** forma builds the hard-surface set — road slab, kerbs, buildings, walls,
street furniture, the car body — and exports one `set.glb` (watertight parts, `mat()` colours,
`smooth(angle=…)` only where the surface is round). raea loads it, builds the character itself,
lights it, shades it, draws the HUD and renders the frame. Neither tool paints textures; the
look comes from flat colour, geometry and light.

## 3. Target format

`1600 × 1200`, 4:3, 8-bit RGB PNG, no alpha, one frame. Render the engine frame at
**800 × 600** and 2× lanczos-upscale to 1600 × 1200 — the softness is part of the era read, and
a crisp 1600-wide render is a FAIL on **FMT-1**, not a bonus.

## 4. MUST clauses

- **FMT-1** `final.png` is 1600×1200, 4:3, 8-bit RGB, single frame. Edges show 2× upscale
  softness, not native-resolution crispness and not nearest-neighbour blocks.
  *Check:* `identify`. *Evidence:* `evidence/format.txt`, `crop/edge-200.png`.
- **ERA-1** at 100% the frame reads as a 2004 PS2 open-world game, not as modern low-poly art
  (which is clean, saturated and evenly lit) and not as PS1 (which is dithered and texture-warped).
  The tells: flat-shaded faces with visible facets, painted-looking flat colour, hard sun shadow,
  warm grade, soft output.
  *Check:* blind side-by-side against `work/2026-12-05-ps2-style/frames/ps2_refstyle4-7.43.png`
  at 100%. *Evidence:* `era/compare-100.png`, `ERA.md`.
- **CHAR-1** exactly one male character, full body in frame, feet visible and in contact with
  the ground (clearance 0 ± 1 cm). Proportions: head is 1/7 to 1/6.8 of total height, shoulders
  1.9–2.2 head-widths, hands with a separate thumb, shoes as separate blocks. No mannequin with
  a featureless head: nose, brow, ears and a hair block must be modelled.
  *Check:* 200% crop of head and of feet; `forma inspect --json` bbox. *Evidence:*
  `crop/char-head-200.png`, `crop/char-feet-200.png`, `char/stats.json`.
- **CHAR-2** the character is 1,800–3,200 triangles and carries at least three distinct flat
  materials (skin, shirt, trousers) with no texture maps. This is the era budget, stated in the
  source course: GTA pedestrians sat "around 2,000 or even just 1,000" polygons.
  *Check:* triangle count from the exported GLB; material list. *Evidence:* `char/stats.json`.
- **SET-1** the setting is a street in a low-rise town: asphalt road with a painted centre line,
  raised kerb and sidewalk, at least two buildings with shopfronts, and **≥8 distinct props**
  from this list — palm tree, street lamp, fire hydrant, low wall with railing, power pole with
  wires, parked or passing car, a shop sign, a trash bin, an awning. No glass towers, no modern
  street furniture, no greenery that isn't palm or scrub.
  *Check:* still at 100% + prop inventory. *Evidence:* `SET.md`, `stills/set-100.png`.
- **CAR-1** at least one vehicle visible, box-modelled in the era's language (a rectangular
  cabin, flat panels, no curvature), 600–1,400 triangles, 3–6 flat materials, wheels as
  low-sided cylinders of 8–12 segments.
  *Check:* 200% crop + tri count. *Evidence:* `crop/car-200.png`, `car/stats.json`.
- **CAM-1** over-the-shoulder third person: camera 2.6–3.2 m behind and 1.6–1.9 m above the
  character's feet, pitched 8–12° down, FOV 65–75°. Character occupies 30–45% of frame height and
  sits in the lower-left third; the road recedes to a vanishing point right of centre; the
  horizon line is at 52–58% frame height. No Dutch angle, no telephoto compression, no
  wide-angle barrel.
  *Check:* measured head/feet pixel rows, horizon row, and the projected character bbox.
  *Evidence:* `CAM.md`, `crop/cam-measure.png`.
- **LIGHT-1** one hard directional sun, elevation 25–40°, azimuth 30–50° to the character's
  left-rear so shadows fall across the road toward the camera's right. Shadow edges are hard
  (≤3 px penumbra at 1600 wide). Ambient is a flat sky fill at 25–35% of key: no bounced light
  from the ground, no area lights, no softboxes.
  *Check:* shadow-edge crop; luminance histogram p5 20–45, p50 85–115, p95 200–240.
  *Evidence:* `LIGHT.md`, `light/histogram.txt`, `crop/shadow-200.png`.
- **PAL-1** these ten tones are present within ΔE ≤ 25 of their hex, and no colour outside the
  list covers more than 8% of the frame: asphalt `#55524B`, pavement `#9C9384`, dry dirt
  `#B99A63`, foliage `#4E6A33`, stucco `#D8C7A6`, sky upper `#5C8FC4`, sky horizon `#C6D3D6`,
  skin `#8A5A3B`, shirt `#E4DFD2`, denim `#3F5675`. The whole frame sits under a warm grade
  peaking at `#FFD2A0` at 8–14% strength — the era's orange cast, not a modern teal-orange split.
  *Check:* 10-colour quantisation + region samples. *Evidence:* `pal/palette.png`,
  `pal/regions.txt`.
- **HUD-1** the game's HUD is present and measurable: a circular radar disc in the bottom-left
  with a black ring, inner map and a player arrow — outer diameter 12–14% of frame width, its
  centre 5–7% in from the left edge and 6–8% up from the bottom; a horizontal health bar directly
  above it, 60–70% of the radar's diameter wide, red fill on a dark track; armour bar above that,
  empty; and a money counter in the top-right, `$` followed by 4–6 digits, white with a 2–3 px
  dark outline at 1600 wide. Font: a plain bold sans already on the machine, letter-spaced,
  never anti-aliased smooth — the HUD is era UI, hard-edged.
  *Check:* measured disc bbox, bar lengths, text bbox and stroke width. *Evidence:*
  `hud/measure.txt`, `crop/hud-200.png`.
- **POST-1** no depth of field, no bloom or haze beyond a 6–10 px soft halo at the sun's position,
  no grain, no chromatic aberration, no motion blur, no vignette beyond 4%. The frame is clean and
  flat: the era had none of it.
  *Check:* source scan for DOF/Bloom/MotionBlur/Vignette components; corner vs centre luminance.
  *Evidence:* `POST.md`, `crop/corner-200.png`.
- **QUAL-1** no floating geometry, no z-fighting (no two coplanar faces), no prop intersecting
  the character or the car, no gaps where the road meets the kerb. Every part sits on something.
  *Check:* `forma lint --json` contact graph, plus 100% stills at the road/kerb junction and at
  each prop's base. *Evidence:* `lint.json`, `crop/contact-200.png`.
- **REPRO-1** one documented command chain rebuilds `final.png` from source with ≤1% of pixels
  differing by more than 8/255.
  *Check:* re-run into `repro/`, compare. *Evidence:* `repro/DIFF.txt`, `repro/build.sh`.

## 5. Acceptance

All MUSTs pass. Rubric, 0–10 each, total ≥ 80%: era read, character read, set density, framing,
light, palette, HUD, purity of the output.

## 6. Gates and stop conditions

- **G0** this spec exists and is not edited after the first render. If a clause is wrong, record
  it in the final report; do not rewrite the target to match the output.
- **G1** one build of `set.glb`, one raea composition, one rendered frame, evidence files,
  contact sheet.
- **G2** at most **two** fix passes. Stop the moment every MUST passes, or when the second pass
  is spent. No variant exploration, no "what if the camera were here" — one frame, judged.
- **G3** final report: clause-by-clause table (pass/fail + evidence path), rubric scores, and the
  three largest mismatches against the reference frame, honestly ranked.

## 7. Deliverables

```
work/2026-12-05-gta-sa-still/
  SPEC.md            this file
  prompt.md          the brief handed to the model
  build.sh           the whole chain, runnable from clean
  set.forma          forma source
  set.glb            exported set
  edit.tsx           raea composition (character, lights, grade, HUD)
  src/               scene, palette, hud modules
  final.png          1600x1200 master
  stills/            set-100, char-100, car-100
  crop/              200% crops named in the clauses
  pal/  light/  hud/  era/  repro/   evidence
  REPORT.md
```

## 8. Why these numbers

They are not invented for this spec; they come from the source material, which is the point of
using it:

- **1,000–2,000 triangles per pedestrian, 10,000 ceilings** — stated in the PS2-era course
  (`L5K6BovdOsc`): GTA's pedestrians were "around 2,000 or even just 1,000", most PS2 characters
  "under 5,000".
- **No texture maps on the character** — the same material's rule that textures hold "90% of the
  detail" applies to *painted* textures at 64–512 px. A single still has no room to fake that
  with maps, so the detail must come from geometry and light instead. That is a deliberate
  trade, and the reason **CHAR-1** demands a modelled nose, brow and ears.
- **Specular 0, hard sun, no bloom** — the course's export rules for the game look
  (`ucAQFSKHs38`: specular 0; Ambient Shading 1).
- **4:3, soft output** — PS2 output era; the same upscale-softness convention already used in
  `work/2026-12-05-ps2-style/style-v2.md` §7.
- **HUD presence** — a still with a radar disc and a health bar is unmistakable at thumbnail
  size; this is the cheapest way to make the era read without imitating a logo.
