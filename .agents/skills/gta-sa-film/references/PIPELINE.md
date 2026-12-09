# PIPELINE — the six stages, and who does what

The division of labour is the single most important structural fact about this skill.

**`forma` builds geometry. `raea` binds images, light and camera, and renders.** `forma`'s
`mat()` carries a colour and nothing else — there is no way to attach a texture to it. So a
textured film is *necessarily* a forma scaffold plus a raea binding layer, and every textured
material is a raea `StandardMaterial` selected by the glTF material name.

```
 1  kit/textures.py    numpy/PIL            -> tex/*.png + tex/manifest.json (+ wrap test)
 2  kit/street.py      component library    -> set.forma, cards.forma, scene/lint.txt
 3  kit/cast_export.py parametric builder    -> media/cast/*.glb (skin, atlas, 5 clips)
 4  forma              --scene               -> media/{set,cards,car}_raw.glb
 5  kit/uvbake.py      world-scale UVs      -> media/*.glb  (metre UVs, faceted normals)
 6  raea render        edit.tsx              -> 540x960 PNG frames
 7  ffmpeg             Lanczos 540 -> 720    -> out/up/
 8  src/grade_dir.py   one warm grade 12 %   -> out/graded/
 9  ffmpeg             h264 crf16 yuv420p    -> out/master.mp4   (+ verify 900 frames)
10  scripts/gates.py   the gates            -> evidence/gates.json
```

---

## 1. Surfaces (`kit/textures.py`)

Every generator is seeded and deterministic, so the same command produces the same PNG.

Two rules the whole file obeys:

1. **Periodic by construction.** Noise is built in the frequency domain (FFT) so it wraps exactly
   at the tile edge; brick courses, boards, ribs and tiles are snapped to the tile grid; anything
   stochastic is passed through `wrap_smooth`. `wrap_error()` measures the seam of every result
   and the manifest records it, so a surface that would show a seam **fails its own test**
   instead of failing on screen.
2. **Light is painted, not lit.** Each map carries its own value ramp, because 2004 baked the sun
   into the texture. The engine's job is then one sun and a weak fill.

The manifest declares `(generator, metres per tile, kind)`. `src/textures.tsx` reads it; `metres`
is what `uv_transform` divides by.

Seam failures seen and fixed:

| surface | ratio | cause | fix |
|---|---|---|---|
| kerb | 51.6 | absolute-y paint term | periodic |
| signband | 47.5 | a shadow with no period | rolled/dithered |
| wallpaper | 28.5 | damp patch keyed to y | cosine stripe |
| brick | 16.7 | course shadow leaning left | side-symmetric |
| asphalt | 16.3 | chip noise not tile-aligned | padded/rolled chips |
| car_paint | 13.5 | shoulder highlight off-tile | periodic arcs |
| stucco | 12.6 | trowel arcs off-period | `sin(2π(...))` |

`wrap_error()` returns **edge/internal ratio**: 1.0 means the seam is no worse than the interior.
The build fails above 1.6.

## 2. The set (`kit/street.py`)

A component library — `facade()`, `add_window()`, `palm()`, and prop loops — that emits **one
forma part per material**, where **the material name is the texture name**. That is the whole
binding contract.

- `box()` applies its rotation **before** the translation. After it, a rotated box swings around
  the world origin: that is how a 0.6 m shrub ended up at x = −142 m.
- `balanced()` builds a pairwise `add()` tree. forma caps expression nesting at 128, and 600
  solids in one left-leaning chain is 600 deep. Chunk to ~40 solids per part.
- **Foliage is emitted to a separate file `cards.forma`** so raea can draw that GLB with
  `receiveShadow={false} shadow={false}`. See SKILL.md §3.
- The lint reports floating parts, same-material overlaps (z-fighting) and prop density. Zero
  floating and zero overlaps is the pass condition.
- Terraces beyond both ends of the street step back and shrink so the **vanishing point stays
  open**. Ending a street on a backdrop is the loudest possible tell.

## 3. The cast (`kit/cast.py`, `kit/cast_export.py`)

- 19-row ring-loft head with brow/socket/nose/lips/chin sculpting; ears as their own part.
- Lofted torso, hips, arms, legs, feet. Hair as crown rows plus a nape skirt.
- **One 20-bone skeleton for every actor**, two-bone linear-blend weights from distance to bone
  segments, head pinned rigid.
- One 256x256 atlas: face / skin / shirt / trousers quadrants, 6 flat skin values plus flat
  feature colours, nearest filtering, face at double texel density.
- Clips as quaternion keys: Idle, Stand, Reach, Drive, Walk.

`cast_export.py` **flattens to one corner per triangle** so per-face normals survive, then writes
`POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0/COLOR_0` with inverse bind matrices and
`scenes[0].nodes = [0]`.

Two bugs worth remembering, both fatal:

- Empty `nodes` list → raea refuses with *"asked for clip Stand, but it has no animated parts"*.
- Normals per vertex while POSITION is per corner → *"Vertex_Normal has a different vertex count"*.
  Emit **one corner per triangle for all attributes**.

## 4-5. Geometry and UVs

```bash
forma eval --scene --out media/set_raw.glb set.forma
forma eval --scene --out media/cards_raw.glb cards.forma
forma eval --scene --out media/car_raw.glb car.forma
python3 kit/uvbake.py media/set_raw.glb media/cards_raw.glb media/car_raw.glb
```

`uvbake.py` does what forma's `unwrap()` will not: **world-scale UVs in metres.** Each triangle is
projected on its dominant axis, so a 2.4 m stucco tile is 2.4 m on any face. Card materials get a
single plane per primitive (from the mean normal and the longest span) so a box does not shear the
picture into triangles.

Two raea requirements this step exists to satisfy:

- The `POSITION` accessor needs `min`/`max` or raea refuses the file: *"attributes POSITION .min:
  Missing data"*.
- Normals must be faceted per corner, not smoothed, to match the era.

## 6. Render (`edit.tsx`, `src/scene.ts`)

- One `Composition`, three `Sequence`s, hard cuts. Composition is 540x960.
- `Camera3d` per shot, `Perspective` fov from the lens: `lensFov(mm) = 2·atan(12/mm)·180/π`.
- One `Sky` card sized from the frame's own frustum; `rowOffset(shot, r, D)` gives the world
  offset of screen row `r` at distance `D`, so image rows are frame rows.
- `Lights`: one `AmbientLight` + one `DirectionalLight` + `Shadows distance={70} filter="hardware"`.
- `ToneMapping mode="none"`.
- `Street` = `Model set.glb` with a `Surface` override per material name, plus
  `Model cards.glb` with `receiveShadow={false} shadow={false}`.

`staticFile()` resolves **beside `edit.tsx`**, so `tex/*.png` must exist under `media/tex/`.
This produces a confusing *"No such file or directory (os error 2)"* at render time otherwise.

## 7-9. Upscale, grade, encode

- 540 → 720 with Lanczos. This step **is** the era read; keep it a real resample.
- One grade: `#FFB877` soft light at 12 %. Soft light leaves black at black and tints the mids,
  which is what the era's orange cast does; a straight blend floods the darks.
- h264 crf 16, yuv420p, `+faststart`, `-an`. Verify `nb_read_frames == 900` and that the file
  decodes clean, and **retry** — this encoder occasionally drops frames.

**Frame numbering.** ffmpeg's image2 muxer numbers its *output* from `f0001` whatever
`-start_number` says, and raea writes `frame-00000.png`. So the whole chain is written in that
numbering: symlink `out/eng/frame-00000.png → out/eng2/f0001.png` … and read `f0001..f0900`
everywhere after. Getting this wrong once cost a build, because the encode opened `f0000`, which
did not exist, and the frame count then failed silently at 899.

**Lossless end to end.** An early master was derived from a lossy h264 intermediate: 6 % of pixels
differed by more than 8/255 against a fresh render. `raea render -o DIR` writes PNGs; use that.

**Re-grade every frame, every build — never "skip if the output exists".** This shipped once. The
grade step skipped existing outputs so an interrupted run could resume; because the upscale step
*did* wipe and rewrite its folder, the grade found 900 stale files, graded none of them, and the
encode published a grade from an earlier build. It looks exactly like a look fix that did nothing:
the probe said foliage ΔE **3.4** and the master's own frames said **20.2** — the same material,
two numbers, one stale path. `build.sh` now does `rm -rf out/graded` first, `src/grade_dir.py`
re-grades unconditionally and raises if the output count disagrees with the input count.

**The general rule:** a resume optimisation is a correctness bug unless it validates staleness.
And when the probe and the master disagree about one material, the pipeline is the suspect — not
the texture.

---

## Iterating without rendering 900 frames

```bash
python3 kit/probe.py 60 400 700
```

Renders three frames through the real chain (raea → Lanczos → grade), then prints the metric
vector and the palette ΔE for each. ~45 s per frame. The bottleneck in this style is *looking and
naming the fault*, not rendering — so probe, name one fault, fix it, probe again.
