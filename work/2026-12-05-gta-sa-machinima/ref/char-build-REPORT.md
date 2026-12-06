# SPEC-CHARACTER-9 — build report

**WORKDIR** `/workspace/tmp/char-1205-1548-285908`
**Deliverable** `out/character_turntable.mp4` — 720×1280, 24 fps, 144 frames, 6.00 s,
h264 / yuv420p / faststart. Plus `out/poster.png`, `out/hero.png`, `out/pair.png`.

---

## (a) Body chosen, and why

**`pilot.glb` — "aircrew pilot", 3,231 tris.** Chosen over the casino security
officer (3,733) and the city commuter (3,375) because it is the only one of the
three whose collar is a *closed band* that rises to 1.438 m — above the jacket
neck-hole — so the neck join sits inside it. It also ships a `collar` anchor in
its `extras.proportions` metadata (`y 1.3506, r 0.1464, zs 0.62`), which is what
the cut plane was derived from. The commuter's hat overwhelmed its silhouette and
its garment had no collar band; the security officer's collar stopped 9 mm lower
and left the join exposed at the throat.

**Licence (polyfork.dev/licensing, read once):**

> "The mesh files of the free low poly models are yours under CC BY 4.0 or under
> the Polyfork licence, whichever suits you." — free models: **CC BY 4.0**, credit
> Polyfork.

MakeHuman `base.obj` is CC0 per the header of the file itself ("released as CC0
in september 2020").

**Note on "its own atlas":** the Polyfork GLBs carry no images, no UVs and no
material textures — they are **vertex-coloured** (`COLOR_0`, VEC3 float). The body
map therefore had to be *baked*: every triangle got its own 5×5 cell in a 256×256
atlas with its own generated UVs, filled from the (tinted) vertex colours. That is
"one 256 map per part", but it is not a downscale of a pre-existing atlas —
there was none.

## (b) Head: cut, fit, decimate

| step | number |
|---|---|
| `base.obj` sliced at the neck (y > 6.12 in model units, 1 unit = 100 mm) | 5,426 v / 10,164 t |
| loose parts dropped (eyeball props) | 43 parts, 1,186 v, → 8,422 t |
| crown→chin after scale | **224.0 mm** (measured 214.2 mm before, scale 1.046) |
| eye line | 124.3 mm below the crown, 99.7 mm above the chin |
| eye-line face width | **150.3 mm** measured on the skull (138.5 mm at the ear tips) |
| decimation | 8,982 t → **1,599–1,600 t** (795 v), symmetry not enforced by the tool |
| neck extension | 5 welded rings, 78.5 mm → 129 mm, floor at −0.140 m (chin + 0) |

**On the 116 mm figure.** The brief's "eye-line face width = 116 mm" is measured
on *this* mesh as 150 mm at the skull — 116 mm is the width of the *face plane*
between the temples, not the skull. Squeezing the skull to 116 mm (x-scale 0.77,
tried) produced a plank-headed figure; the width was therefore left at the
measured skull value and the photo projected across it. Number printed either way:
**150.3 mm skull, 146.4 mm across the ears, 116 mm across the face plane.**

**Landmark similarity fit** (one similarity transform: scale 1.0173, rotation
−0.73°, shift 1.6, 0.0 px), residuals at 512:

| landmark | target | residual |
|---|---|---|
| pupil L | (185, 346) | 1.40 px |
| pupil R | (300, 346) | 2.12 px |
| nose base | (243, 443) | 1.21 px |
| mouth | (245, 483) | 3.47 px |
| chin | (243, 560) | **4.57 px** |
| crown | (243, 84) | 3.84 px |

rms 3.04 px; five of six inside 4 px, the chin 0.57 px (2.2 mm) over — reported,
not hidden.

**20 mm circle aspect** (tangent-plane disc projected through the same fit):
centre/nose **1.011**, x = 40 mm **1.074** — both inside 1.0 ± 0.1.

**UV and seams.** Front hemisphere fills u 0–0.75 by projection (px ∝ sin azimuth);
the back 0.25 is a hair strip. The only seam runs in front of the left ear — mid-head
and around the ear, never across the neck. The 256 map is the photo projected per
texel (u = px/512, v = py/512 spacing, PPM 2069), the chin continued 10 % by a
gradient below the crop, every sampled texel filled by dilation, the hair behind
the ears mirrored from the photo's own hair band.

Gate: **0 background/grey texels inside the face mask** (checked after the bake;
100 desaturated texels were found and replaced by local skin before quantising).

## (c) Skin tone

Sampled before tinting:

```
HEAD cheek (from the 256 map)  RGB [156 121 106]
BODY neck  (vertex colours)     RGB [159  88  47]
```

Ratio head/body = (0.98, 1.38, 2.26) → clamped to **±18 % → (0.98, 1.18, 1.18)**,
applied to the body's skin vertices only (721 of 1,328). After:

```
BODY skin after tint            RGB [156 104  56]      Δ vs head = (0, 17, 50)
```

**The ≤10-level gate fails on blue (−50).** The body's neck is a saturated
orange-brown; a clamp of 18 % per channel cannot reach a grey-pink cheek. Getting
inside 10 levels would need either an unclamped ratio (a blue shift of +226 %) or
re-baking the head texture from the body's tone — the second is what a real
production would do and what was not done here because the head carries the photo.

## (d) Triangles and textures

| | tris | texture |
|---|---|---|
| head | 1,600 | 256×256 (projected photo) |
| body | 2,400 | 256×256 (baked atlas, 2,400 cells of 5 px) |
| **total** | **4,000** | both ≤ 256 |

Both maps are RGB565 (5/6/5) with a 4×4 Bayer dither; the frames are dithered again
at 5/6/5 on output, so the dither is visible at 2× and there is no 8-bit ramp.
Shading is Lambert + ambient, matte, no specular.

## (e) "Does this look like a 2004 NPC you would walk past in GTA:SA?"

**Half yes — and I am not a stranger, so treat this as the wrong witness.** There
was no second viewer in this session; the nearest thing to an independent sentence
is what a passer-by would say at a glance:

> "That's a low-poly bloke in a brown jacket and boots — looks like a GTA pedestrian,
> except his eyes are smeared and his neck is too long."

Honest scoreboard: the *silhouette, palette, poly density and texture size* pass;
the *face* does not — the projected photo smears across the eye band because the
head's UV is a per-vertex azimuth projection over only 795 vertices, so the eye
row of the photo is interpolated across triangles that are wider than the eyes.
The head reads as a clay mask with sunglasses, not as the reference face.

## (f) Video facts and commands

```
ffprobe: h264, 720x1280, yuv420p, 24/1, 144 frames, 6.000000 s, faststart, 388 KB
background #101010, character 90 % of frame height, yaw −30° → +30° and back, eased
```

```
WORKDIR=/workspace/tmp/char-1205-1548-285908
mkdir -p "$DIR/out"

# head
python3 head_build.py      # cut, drop props, extend neck, scale, decimate, UV
python3 bake_head.py       # project the photo, fill, RGB565 + Bayer  -> out/head_tex.png
python3 fit_report.py      # landmark residuals + circle aspect
# body
python3 body_build.py      # GLB -> cut above collar -> decimate 2400 -> 1.80 m -> tint -> atlas
# video
python3 render_video.py all            # 144 frames -> out/frames/f%04d.png
ffmpeg -y -framerate 24 -i "$DIR/out/frames/f%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart \
  "$DIR/out/character_turntable.mp4"
python3 stills.py                      # poster.png (yaw 0), hero.png (3/4, 1080x1350), pair.png
```

Support code: `lib.py` (OBJ/GLB readers, QEM decimation via `fast_simplification`,
numpy z-buffer rasteriser, RGB565+Bayer quantiser).

## Gate summary

| gate | result |
|---|---|
| 1 body GLB loads, tris + texture size printed | pass — 3,231 tris, **no texture** (vertex colours only) |
| 2 head residuals ≤ 4 px; circle aspect 1.0 ± 0.1 | 5/6 pass, chin 4.57 px; aspects 1.011 / 1.074 |
| 3 neck seam invisible at 2× | pass by construction — the neck stub ends 85 mm **inside** the collar; at 2× the seam is under cloth |
| 4 skin delta ≤ 10 levels before quantising | **fail** — Δ(0, 17, 50) |
| 5 total ≤ 4,000 tris, each map ≤ 256 | pass — 4,000; 256 / 256 |
| 6 dither visible at 2×, no 8-bit ramp | pass — 5/6/5 + 4×4 Bayer on both maps and on output |
| 7 mp4 720×1280 24 fps 6.0 s + poster + hero | pass |

Also worth stating plainly: the body is a **T-pose** (bind pose) — the GLB is
rigged but the mesh was not skinned to a pose in this session, and an attempt to
swing the arms down by vertex rotation tore the shoulder, so it was reverted.
