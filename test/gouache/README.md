# test/gouache — “Hearthlight”

Independent visual-style experiment for the **fragtoons / proudly.jobless** target look
(run before Part 13 production; kept entirely separate from the other submissions and
from production work).

**Deliverable:** `Hearthlight.mp4` — 5.5 s, 720×1280 (9:16), 30 fps, H.264 + AAC
(original synthesized soundtrack), 1.9 MB.
Frame sheet: `study/final_sheet.jpg` · reference/ours comparison: `study/compare_refs_ours.jpg`

---

## 1. What I investigated

I re-studied the four reference clips frame-by-frame (dense frames and zoomed crops in
`study/crops/`, e.g. `frag1_wood_wall.png`, `frag1_fire_kettle.png`, `pj2_boy_sweater_hands.png`)
and went back through the earlier experiments (`test/gpt_amberlift`, `test/copperline`,
`test/afterrain`, `test/amber_atelier`, `test/claude_artdirection`, `test/opus55_style`).

### What the references are actually doing

* **fragtoons (night cabin):** almost all tonality comes from *painted-in* light — a hot
  saturated orange stove/lamp wash on rough wood walls, deep plum-brown shadows, and a
  slate-blue snowy pine window cutting cold contrast into the warm room. Surfaces carry
  chunky, directional, hand-painted marks with pigment mottle; almost no specular highlights;
  matte, soft edges; simplified chunky low-poly-ish forms; dense, lived-in dressing.
* **proudly.jobless (daylight cartoon):** flat, mostly overcast light. Muted grey/beige tones
  with deliberate colour accents (blue shirt/tie, red stripe, tan suit). Every material —
  sweater, suit, skin, concrete — has a blotchy, brushed pigment texture with irregular band
  edges, while form shading is reduced to a few flat shadow shapes. Hands/faces are simplified
  blocks with drawn line accents. Overall finish is soft, slightly upscaled/compressed.

### Why the previous experiments still read CG

`gpt_amberlift` (Cedar Pass) was already technically strong (3D staging, contact AO, custom
paint/geo buffers), and `copperline` (Vespro) improved the head/hair, yet both still read as
computer graphics. Looking at them next to the refs, the residual gap is **not** renderer
features or geometric complexity — the refs use very simple meshes. The gap is that the refs
look like **2D illustrations that happen to live in a 3D world**, whereas the earlier outputs
look like **3D renders with stylised shading**:

1. **Light is painted into the surface, not computed per pixel.** Refs bake warm/cool light,
   form shading and coloured shadows straight into diffuse maps (and effectively vertex
   paint). Earlier outputs had smooth continuous per-pixel Lambertian gradients plus
   specular/rim terms.
2. **Visible, heterogeneous mark-making.** Broad brush dabs, dry-brush grain and blotchy
   pigment belong to each material in the refs. Earlier outputs had clean materials, or
   uniform isotropic procedural noise that reads as a shader, not paint.
3. **Designed palettes with temperature contrast.** Saturated warm interior + cool blue
   window and plum shadows (fragtoons), or muted base + a few crisp accents (proudly.jobless).
   Earlier outputs were broadly amber-washed or pastel without strong warm/cool design.
4. **Chunky simplification + authored density.** Big simple shapes, mitten-ish hands, chunky
   hair, simplified faces; lots of hand-placed, readable props and texture variety.
5. **Soft, “published” finish.** Slightly soft/antialiased edges with selective dark contour
   accents, gentle glow/bloom, and a soft upscaled/compressed video finish — not clean
   crisp AA or high-frequency grain.
6. **Motion sells the 3D.** Individual frames look illustrated; a slow camera push-in
   (parallax) plus a small character beat (head turn, expression, steam, snow) is what makes
   the flat-looking frames read as a real 3D space.

**Hypothesis tested here:** bake the light and form shading into authored painted maps +
vertex colours, generate *all* artwork procedurally with a brush-dab toolkit, keep shader
lighting almost nil, add a 2D contact-AO/drawn-contour pass and a soft upscaled film finish,
and let a real 3D camera move + performance supply the dimensionality.

---

## 2. What the experiment is

One 5.5 s shot, *Hearthlight*: a snowbound cottage kitchen at night. Bram (bearded, cream
chunky-knit sweater with teal yoke/collar and rust stripe, teal shawl collar) sits at a
wooden table with a stoneware mug of tea. Behind him: a snowy night window with pines,
moon and falling snow (right); shelf of crocks and a copper pan, hanging garlic and chili
string (left); an oil lamp, bread on a plate, oranges in a bowl, a jam jar, folk runner and
curtains on the table and wall.

**Performance (165 frames @ 30 fps):** slow camera push-in; Bram lifts his gaze from the
mug, turns his head toward the snowy window, raises his brows, smiles, nods, blinks twice;
mug and kettle steam drifts; snow falls in the window; fire/lamp flicker.
**Sound:** original numpy-synthesized bed (fingerpicked D-major arpeggio, soft pad, muffled
winter wind, hearth crackle, small-room tail via `src/audio.py`).

### Pipeline (headless OpenGL 3.3 via moderngl/EGL → numpy/OpenCV finish)

* `src/paintlib.py` — procedural gouache toolkit: soft capsule brush dabs with optional
  bristle streaks, stroke scatter, periodic fbm, ramps, grain/tooth, blur, swirl.
* `src/art_world.py` — all painted surface maps generated at small sizes with `paintlib`
  (512/256/128 px): plaster wall (trowel dabs, cracks, exposed stone, painted stove glow,
  soot, cool window spill, beam/vignette), wood table & dark wood, cream knit with wobbly
  teal/rust yoke (512²), teal knit, folk runner, embroidered curtains, night sky with
  moon/clouds/snowy pines/snowy ground/cabin/falling flakes, iron, copper, striped stoneware,
  mug, bread crust, orange, chestnut hair, mottled skin, fire, steam ribbon, iris, leaf, jam,
  lamp glass, flame, chili od.
* `src/art_actor.py` — painted **head map**: the CC0 MakeHuman head mesh's rest-space
  positions (mm) are rasterised into the UV layout at 512², so broad warm/cool skin fields,
  forehead light, shadowed temples, ruddy cheeks/nose, eye sockets/bags, nasolabial lines,
  smiling mouth + lips, moustache, full beard + sideburns + 1300 hair strokes, eyebrows,
  hairline shadow, ears, brush dabs and freckles are painted directly into the map.
* `src/model.py` — small numpy mesh builder (batches by texture; attributes are
  position, normal, uv, vertex colour, tag).
* `src/actor.py` — Bram: reshaped MakeHuman head + painted head map; chunky low-poly hair
  cap with jittered locks; superellipse knit torso with UVs to the knit map, baked vertex
  lighting (lamp side warm, table shadow) and soft fold modulation; rolled teal collar path;
  sleeves with rolled cuffs; sculpted fingers wrapping the mug / resting hand; lathe mug with
  painted slip/pattern map; eyeballs with iris/pupil/highlight; expression + head-turn
  performance.
* `src/set.py` — static set built from painted-map geometry: wall built around the real
  window hole, timber beams, frame/mullions/sill/jug/plant, pleated curtains + rod, stove
  (iron, fire door, kettle, copper pot, pipe), shelf and crockery, hanging garlic/chili,
  tabletop, runner, plates, bread, fruit bowl, jam jar, spoon, lamp, chair; steam billboards;
  camera push-in; performance timeline.
* `src/light.glsl` — the entire surface shader. For almost everything:
  `map(uv) × vertex colour` with a negligible directional term and a tiny warm lamp pool;
  tagged branches for additive steam, emissive lamp/fire flicker, the snowy sky with two
  layers of animated snow (hash cells in uv space), eyes, and the face (map + a whisper of
  cool/warm side light). No specular, no environment, no PBR.
* `src/finish.glsl` — full-screen MRT pass: 32-tap spiral **contact AO** tinted plum
  (red falls fastest, blue survives → coloured shadow), depth-jump **silhouette contour**
  and normal-crease soft dark lines (`color * 0.34 + 0.01` instead of pure black).
* `src/stage.py` — context/texture/VAO/framebuffer setup, draw (opaque + additive steam),
  readout, `finish_frame`: bloom/halation from bright painted sources, hue-preserving
  highlight roll-off, saturation + split tone, warm matte floor, vignette, 1080→720
  downsample, **soft 540→720 ease-up** (upscaled look), gentle sharpen, small grain.
* `src/render.py` — preview stills CLI or full 165-frame render piped to ffmpeg.
* `src/audio.py` — original soundtrack synth → `study/audio.wav`.
* `study/` — analysis crops, texture contact sheet (`texsheet.jpg`), close-ups, timeline and
  final comparison sheets, render log.

**Not used:** any image-generation model, downloaded textures, or Blender. `data/` holds
CC0 MakeHuman head mesh + skin (`renzo.npz`, `skin.png` from earlier CC0 asset pack; see
`data/` provenance below), plus unused `base.png` and DejaVu fonts copied from `afterrain`.

---

## 3. Reproduce

```bash
cd test/gouache

# preview stills (regenerates/saves painted maps to .cache/art.npz on first run)
REPAINT=1 /workspace/venv/bin/python -B src/render.py 540 0 82 164
CLOSE=1   /workspace/venv/bin/python -B src/render.py 720 0        # face close-up camera

# full shot (165 frames, 1080x1920 internal -> graded 720x1280, ~80 s)
/workspace/venv/bin/python -B src/render.py

# soundtrack + mux
/workspace/venv/bin/python -B src/audio.py
ffmpeg -y -i Hearthlight.mp4 -i study/audio.wav -map 0:v -map 1:a \
       -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Hearthlight_sound.mp4
```

(`render.py` emits the silent video; the final `Hearthlight.mp4` is that video re-muxed with
`study/audio.wav` and encoded `-crf 19` to ~2.8 Mbps. `REPAINT=1` rebuilds all procedural
maps (~10 s), otherwise `.cache/art.npz` is reused. Environment: `/workspace/venv` Python
3.14 with numpy, moderngl/glcontext, OpenCV, Pillow; ffmpeg.)

---

## 4. How close it got (objective fingerprint)

`look_stats.py` (same tool as earlier experiments), mean over sampled 720×1280 frames:

| | p1 | p50 | p99 | sat | Lab a | Lab b | grad | hf | flatrun |
|---|---|---|---|---|---|---|---|---|---|
| frag1 (night cabin) | 10.3 | 53.3 | 160.5 | 0.54 | 14.2 | 13.2 | 0.130 | 0.014 | 0.17 |
| frag2 | 20.2 | 79.3 | 177.4 | 0.54 | 14.6 | 16.1 | 0.144 | 0.013 | 0.13 |
| pj1 (day office) | 27.3 | 94.9 | 198.1 | 0.28 | 9.5 | 9.9 | 0.094 | 0.022 | 0.39 |
| pj2 (day classroom) | 28.6 | 89.0 | 198.6 | 0.32 | 5.0 | 8.9 | 0.090 | 0.024 | 0.42 |
| Cedar Pass (earlier) | 18.3 | 59.1 | 195.3 | 0.56 | 16.2 | 15.5 | – | 0.010 | 0.21 |
| Vespro (earlier) | 17.7 | 84.9 | 212.6 | 0.55 | 16.4 | 14.1 | – | 0.032 | – |
| **Hearthlight** | **6.5** | **75.4** | **153.2** | **0.63** | **17.1** | **18.9** | **0.116** | **0.014** | **0.16** |

The soft 540→720 finish step was added specifically after measuring that raw frames had
`hf ≈ 0.07, flat ≈ 0.001` (crisp CG grain) versus refs `hf ≈ 0.013, flat ≈ 0.13–0.17`; the
finish step brings those to `0.014 / 0.16`, i.e. the same upscaled-compressed fingerprint.
Palette is still a little hotter/more saturated than fragtoons (sat 0.63 vs 0.54, a 17 vs 14,
b 19 vs 13–16) and night-scene darker at the bottom (p1 6.5 vs 10–20). Compare against Cedar
Pass/Vespro: median/highlights are less blown out (p99 153 vs 195–213), texture
direction/scale is authored per material rather than uniform, and there are no specular/rim
highlights.

---

## 5. Honest limitations

* The face/head is still simpler than the refs' best characters (it can look a bit mask-like
  in extreme close-up; eyes are small simplified balls; the close-up camera is debug only).
* Hands remain mitten/chunky; the hair is a sculpted cap + locks, not fluid hair.
* Some hero props still read as clean primitives up close (loaf on a plate, lamp, tabletop
  edge); the wall is plaster rather than the reference cabin's rich log wall.
* Set dressing is less dense than the refs; materials still show occasional uniform grain.
  There is no cloth simulation; the performance is small and procedural.
* The finish is a procedural film pipeline, not a hand-painted paint-over.
* Still, this direction (baked painted light/marks + minimal shader lighting + AO/ink pass +
  soft upscaled finish + real 3D parallax/performance) closes noticeably more of the gap
  than adding renderer features did. For Part 13 I'd keep the engine this simple and spend
  effort on authored maps, palette, shape simplification and staging.

---

## 6. Provenance / isolation

* Everything for this experiment lives under `test/gouache/`. No other experiment or Part 13
  files were modified (`test/inkwell` was created concurrently by another agent and is
  untouched).
* `data/renzo.npz` (MakeHuman base head mesh, CC0) and `data/skin.png` (MakeHuman diffuse,
  CC0) were copied from the earlier afterrain asset folder; `data/base.png` and the DejaVu
  fonts are likewise from the earlier asset pack (fonts: Bitstream Vera / DejaVu licence, not
  used in any frame).
* All textures in the final render are generated procedurally by `src/paintlib.py` +
  `src/art_world.py` + `src/art_actor.py`; all audio is synthesized by `src/audio.py`.
  Tools: Python/numpy, moderngl & glcontext (EGL headless OpenGL 3.3), OpenCV, Pillow,
  ffmpeg. Reference frames under `test/claude_artdirection/refs/` were used for study only.
