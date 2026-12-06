# ERA-1 — does it read as 2004 at 100 %?

Evidence: `era/compare-100.png` (the reference frame and this one side by side at 100 %),
`crop/char-head-200.png`, `crop/car-200.png`, `crop/edge-200.png`, `light/histogram.txt`,
`pal/palette.txt`.

## The reference

`work/2026-12-05-ps2-style/frames/ps2_refstyle4-7.43.png` is a 720×1280 frame of an in-engine
PS2-style character: a face lit from the front, faceted planes visible across the cheek and
jaw, colour laid in flat patches, a hard rim of shadow, warm overall, and soft at pixel level
(>40 grey adjacent-pair count 0.06 %, HF 0.35, from that project's `measurements_v2.txt`).
This frame is not the same shot — it is 4:3 street scale — so the comparison is of the rendering
language, not of the content.

## The four tells, and where each one is in this frame

| tell | in this frame | where to look |
|---|---|---|
| flat-shaded faces with visible facets | every solid is a flat-shaded manifold: no `smooth()` anywhere, no normals interpolated across a facet boundary. The head's ten-sided skull, the door's panels, the car's slabs and the road's crown each step in tone | `crop/char-head-200.png` (cheek, brow and jaw planes), `crop/car-200.png` (cabin sides) |
| painted-looking flat colour | no texture map in the scene at all: 0 maps on the character, 0 on the set. Colour comes from albedo, one sun and one fill | the whole frame; `pal/palette.png` |
| hard sun shadow | 1–2 px of penumbra at 1600 wide, 39° sun | `crop/shadow-200.png`, `light/ratio.txt` |
| warm grade, soft output | `#FFD2A0` soft light at 12 %; the master is an 800×600 engine frame lanczos'd 2× (3 px transitions on a facade edge, not 1 px) | `era/compare-100.png`, `evidence/format.txt`, `crop/edge-200.png` |

## What keeps it out of "modern low-poly"

- No ambient occlusion, no screen-space anything, no PBR metal, no environment map: a sky fill
  of 28 % of key is the only indirect light, so nothing glows in a crevice and no edge is
  outlined.
- Colour is *dull* on purpose: the palette's blues and greens are desaturated, the shadows are
  neutral-warm rather than blue, and the warm grade is a single tint rather than a
  teal-in-the-shadows / orange-in-the-highlights split.
- Geometry is coarse where it does not show: 8–12 sided limbs, a ten-sided skull, boxes for
  shoes, a nine-frond palm. 2 776 triangles for the character, 660 for the car.

## What keeps it out of "PS1"

- No dithering, no affine texture warp (there are no textures), no 1-px polygon crawl: the
  master is an 800×600 frame, not 320×240, and the upscale is a smooth 2×, not nearest.
- Actually flat-shaded per facet with per-face lighting, not vertex-lit with visible seams.

## Honest shortfall

At 100 % the frame reads a little *cleaner* than the reference: the reference's softness comes
from video compression on top of an upscale, and its colour is muddier because it is a face
close-up full of warm bounce. This frame has no bounce light at all, which is correct for the
era and for the spec's LIGHT-1, but it makes the shadow side of the character read flatter than
the reference's.
