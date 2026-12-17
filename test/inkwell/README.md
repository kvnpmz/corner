# Inkwell: painted light on low-poly surfaces

An independent look-development experiment aimed at the `fragtoons` / `proudly.jobless`
aesthetic: frames that read as 2D illustrations, with the 3D showing only through
movement, perspective and parallax. It is separate from the Part 13 production and from
the earlier submissions; nothing outside `test/inkwell` was changed.

**Output:** `out/inkwell.mp4` (720 x 1280, 30 fps, 5 s). A man sits at a kitchen table in
late-afternoon sun, looking down into his coffee. He turns his face up into the light from
the window while the camera eases in and drifts toward it.
Stills and comparisons are in `study/final/`.

**Follow-up:** `out/inkwell_afterrain.mp4` is the same shot with a new man of 7,465 triangles
dressed in the afterrain (Stella) artwork. See section 6 and `study/afterrain/`.

## 1. What separates the references from our renders

I tested the previous agent's claim (surface art and art direction, not geometry or
rendering) directly rather than taking it on trust. There were three tests.

**Image statistics** (`study/measure.py`, `study/measure.json`, all frames 720 x 1280).
The references are soft at the single-pixel scale (fine/mid band ratio 0.30 to 0.37,
against 0.43 for Vespro and 0.54 for Part 12). They are lower in contrast (lightness std
14.5 to 16.3, against 17.5 and 20.6). Their colour edges are softer than their value edges
(chroma/luma 0.83 to 0.95, where CG renders sit at 1.05 to 1.09).

**Test 1, post-processing only** (`study/test1_post_only/`). Applying a full finish (soften,
glow, grade, grain, codec) to Cedar Pass and Vespro frames moves the statistics but not the
read: the frames still look rendered. The gap is not at the image level.

**Test 2, controlled head test** (`study/test2_head/head_test_sheet.png`). The same
character was rendered four ways at matched exposure:
A, high-poly with live Cycles lighting;
B, low-poly with live lighting;
C, low-poly displaying the high-poly's lighting baked into its textures;
D, C plus a painter pass.
All four read as smooth CG, and they differ from each other far less than any of them
differs from the reference face. Polygon density alone (A vs B) changes almost nothing,
and so does the render method alone (B vs C, same light). What the reference face has
and ours lacked is surface art. The skin is a saturated painted tan, around sRGB
(178, 110, 69) in light, with coarse blotchy paint. Brows, lash line and eyes are bold
dark shapes. The hair is a chunky faceted mass with painted tufts.

**Conclusion.** The previous agent was right about the direction, but the breakdown is
more specific:

1. **Light lives on the surfaces.** In the references the lighting looks painted into the
   textures: soft bounce light, occlusion, warm pools, all simplified into a light family
   and a shadow family. Because it is fixed to the surfaces, it reads as paint while the
   camera moves. Live shading, even when good, produces exact physical gradients and
   specular that read as rendered.
2. **Texture energy sits at the texel scale, not the pixel scale.** The references are soft
   per pixel but carry strong blotchy, coarse texture at 3 to 8 px (visible texels on
   shirts, mottled skin, tufted hair). CG renders invert this: crisp edges, clean surfaces.
3. **Bold features and chunky silhouettes.** Dark painted brows and eyes, faceted masses
   (hair, shoulders). Low-poly geometry matters only as silhouette, not as polygon count.
4. **Tonal range and softness.** Darker mean, deep but open shadows, muted backgrounds
   with depth of field, soft at the pixel.

Post-processing alone can only provide point 4. Rendering technology matters only to the
extent that the light has to be fixed on the surfaces (baked) to look painted in motion.

## 2. The method

Each surface is made into an illustration (painted texture with the light already in it)
and then placed in 3D, so the parallax reveals the depth.

| Step | What | Where |
|---|---|---|
| Character | MakeHuman CC0 base mesh with shape targets, posed with its default skeleton. A detailed mesh is used for lighting, and the male1591 low-poly proxy for display. They share one UV layout, so the detailed lighting transfers to the low-poly head (median UV error 0.0014). Hair is a chunky volume pushed out of the scalp. | `src/mh.py`, `src/character.py`, `src/anim.py` |
| Surface art | Painted in texture space from 3D fields. Skin: warm tan, sponge mottle, blotches, pores, stubble, bold brows and lash line. Hair: tufts. Sweater: chunky knit by UV island. Darkened irises. | `src/paint_char.py` |
| Set | Kitchen built from primitives with procedural materials and printed props. | `src/kitchen.py`, `src/shade.py`, `src/paint_set.py` |
| Lighting | One Cycles bake of **light only** (diffuse direct + indirect, no surface colour) per asset. The character is baked at two head poses. The set also gets a colour-only bake. | `src/scene.py -- bake`, `src/bake.py` |
| Painter pass | Light and colour are recombined on a painter's tone curve. One light pivot is shared by the whole shot. The range is compressed (a 7:1 sun-to-shade ratio becomes about 4:1), values are pulled into light and shadow families, lights are warm and shadows cool, and blotchy mottle is added. A per-asset texel density gives the face about 1 px per texel and the clothes 4 to 6 px. | `src/stylize.py`, `src/make_paint.py` |
| Display | EEVEE, every surface unlit, f/3.2 depth of field. The two head-pose bakes crossfade as the head turns. About 2 s per 1080 x 1920 frame. | `src/scene.py -- render` |
| Finish | Downsample to 720, light glow, grade, slight soften, fine grain, vignette. | `src/post.py`, `src/finish_film.py` |

Because the bakes store light only, the surface art can be repainted or recoloured
without re-rendering any lighting. The sweater went from olive to navy in seconds.

## 3. Result

`study/final/compare_refs.png` puts frames from the shot next to the references, Cedar Pass
and Vespro. The stills are `study/final/still_*.png`, and `study/final/metrics.txt` has
the statistics (15 frames across the shot). Measured against the references:

| | references | Inkwell | Cedar Pass | Vespro |
|---|---|---|---|---|
| blur (Crete, higher = softer) | 0.41 to 0.45 | 0.42 | 0.39 | 0.42 |
| mean lightness | 26 to 45 | 39 | 27 | 34 |
| lightness std (contrast) | 14.5 to 16.3 | 17.5 | 16.2 | 17.5 |
| 5th / 95th percentile | 6.5 to 17 / 56 to 68 | 13 / 65 | 7.5 / 59 | 7.2 / 66 |
| chroma / luma at edges | 0.83 to 0.95 | 1.02 | 0.98 | 1.09 |
| mid-band texture energy | 0.011 to 0.018 | 0.004 | 0.015 | 0.022 |

Inside the reference range: softness, mean lightness, saturation, shadow and highlight
percentiles, and ramp smoothness. Slightly above it: contrast and chroma/luma. The navy
sweater against warm skin pushes both; the same shot with an olive sweater measured
14.4 and 0.95, inside the range. I kept the navy because it reads closer to the
references' saturated wardrobe, and the numbers are a guide, not the target.

Clearly off: texture energy at the mid and broad scales, about 40% of the references'.
That is mostly scene content. The references' sets are busier (classrooms, offices,
streets) than one kitchen wall, and their clothes carry higher-contrast texel noise.

**What still falls short (honestly):**
- The face keeps MakeHuman's realistic proportions. The references are more stylised
  (larger eyes, bolder painted features), and our skin paint is still subtler than theirs.
- The set needs more dressing to carry the references' density of painted detail.
- Light is fixed per bake. A big pose change needs another bake (here two head poses,
  crossfaded). Breathing and blinks reuse the same lighting, and contact shadows of
  moving parts do not update.
- The low-poly interlaced fingers read as mittens.
- All texture art is procedural. A texture artist, or AI-assisted painting into the same
  UV layouts, would push the illustrated read further at no cost to the pipeline.

## 4. Pitfalls found along the way (worth knowing for production)

- **Blender bake EXRs are sRGB-encoded.** Bake images default to the sRGB colour space,
  so the floats in the file are encoded. Read as linear, they compress light by 2 to 3x and
  drain colour. This is what made the first baked head renders look pale.
  `stylize.read_exr` decodes them. Calibration: a 3.0 sun on a grey plane stores 0.980 and
  decodes to 3/pi = 0.955, matching Blender's own reader. After the fix, live render and
  bake agree within 1 to 2% on diffuse surfaces (`scratch/exptest/calib*.py`).
- MakeHuman's high-poly eyes include a cornea shell meant to be transparent. Drawn opaque
  it hides the iris, so the eyes render blank.
- Smart-UV-unwrapping a joined set into its existing UV layer destroys the printed props'
  mapping. Give the lightmap its own layer.
- A backdrop card outside a window must not cast shadows (`visible_shadow = False`).
- Light units: a 500 W area light at the window overpowered a strength-5 sun by about
  25x on the face. Check light-only bake values (E/pi) before judging a balance by eye.

## 5. Reproduce

Python is `/workspace/venv/bin/python`. `src/bl` wraps headless Blender 5.3.1 and
respects the shared Blender guard.

```
cd /workspace/test/inkwell
python src/paint_set.py                 # printed props
python src/character.py bust            # head-test character + painting fields
python src/anim.py                      # seated poses (down/turn), 150-frame performance, camera
python src/paint_char.py                # skin, sweater, eyes
src/bl src/scene.py -- bake             # light-only bakes: character x2 poses + set (~10 min)
python src/make_paint.py                # painted display textures
src/bl src/scene.py -- render 0 150     # display render (~5 min)
python src/finish_film.py               # finish + out/inkwell.mp4
```

Head test: `src/bl src/headtest.py -- bake`, then
`src/bl src/headtest.py -- live hi exp=-2.5 + live lo exp=-2.5`,
`python src/paint_bust.py 0.177 raw`, `python src/paint_bust.py 0.177`, and
`src/bl src/headtest.py -- baked build/paint_bust_raw raw + baked build/paint_bust painted`.
The sheet in `study/test2_head/` was made with the character's first art pass. Later
files there are art-iteration checks.

## 6. Follow-up: the afterrain man at 7,500 triangles

**Output:** `out/inkwell_afterrain.mp4`. The kitchen, light, camera, timing and performance are
unchanged; only the man is new. The set is re-baked so his shadow matches. `out/inkwell.mp4`
is untouched. Stills, comparisons and statistics are in `study/afterrain/`
(`compare_versions*.png` side by side with the first clip, `compare_afterrain.png` next to
afterrain's own render).

### The man: 7,465 triangles

| part | triangles |
|---|---|
| head, with hair and ears | 3,109 |
| hands | 662 |
| eyes | 239 |
| shirt-jacket | 2,701 |
| turtleneck | 336 |
| trousers and feet (under the table) | 418 |
| **total** | **7,465** |

The first man was about the same size (7,652) but spent it badly for this shot: 4,120 on the
sweater, 1,060 on the eyes, 1,100 on the hands and about 1,000 on the head. This one puts
three times as many triangles into the head.

- Same MakeHuman rig, poses and performance. The head is reshaped toward the afterrain
  portrait (larger, wider-set eyes, a narrower chin, leaner cheeks, a shorter forehead) so
  the painted features land on matching forms.
- MakeHuman's open-collar shirt (`male_casualsuit03`) is repainted as afterrain's rust jacket.
  A new turtleneck tube is bound to the neck and also fills the shirt's V.
- The hair is a fuller, lumpy shell: thicker on the crown and over the ears, with clumps
  stretched front to back so the decimated silhouette breaks into chunky locks.
- The display meshes are Blender quadric decimations of the detailed meshes, with a budget
  per part and weights that keep the eyes, mouth and face. Each display vertex is bound to
  the detailed mesh by barycentric coordinates, so it follows the rig. The UV layouts match,
  so the lighting baked on the detailed meshes still drops straight onto the display meshes.

### The art

Everything comes from afterrain's `oil.png` sheet, read in place and not copied or changed.

- **Face.** The portrait is fitted to the head with a thin-plate spline through 47 landmark
  pairs: eye corners and lids, brows, nose, mouth, chin, face outline, ears, hairline and hair
  mass. It is projected from the front onto every front-facing texel of the face and hair. Its
  strong ochre is pulled toward skin by lifting green and blue, as afterrain's shader did.
  Where the head turns away from the painting's view, the paint fades into the painting's own
  local colour (blurred outward across the UV islands), stubble and hair.
- **Hair.** The wavy locks painting is wrapped over the mass from the crown, mirrored so it
  never shows a seam, and toned to the portrait's hair.
- **Jacket.** The plain rust cloth is wrapped triplanar. The pockets, flaps, buttons, badge
  and placket are cut from the jacket painting and placed at life size (13 cm pockets) on the
  front panels. The collar is brown corduroy and every edge gets a seam with stitches. The
  jacket is held 20% darker and a little calmer than the painting: under the kitchen's low
  sun it outshone the face.
- **Turtleneck and eyes.** Navy rib (the painting's turtleneck is near-black; afterrain's
  render of it reads navy) and painted amber-brown irises.

### Findings

1. **The art carries the read.** With the same set, lights, bake process and finish, and
   almost the same triangle count, the afterrain art turns the man from a CG figure in a
   painted room into a painted character. Brows, lash lines, stubble and moustache now come
   from a painting rather than procedural marks, and they survive the bake and the painter
   pass. This is section 1's conclusion again, from the other direction: surface art, not
   polygon count or renderer, carries the illustrated look.
2. **Spend the budget where the camera looks.** The decimated hair reads as the chunky,
   faceted mass the references have. The hands have fewer triangles than before (662
   against 1,100) and look the same: mittens either way. They need modelling, not triangles.
3. **Keep the painting's light.** I tried taking 0, 50 and 100% of the portrait's broad
   shading out before the bake relights it (`study/afterrain/face_shading_test.png`).
   Keeping all of it reads best: its soft frontal light sits under the baked sun without
   fighting it, which is also how afterrain used it.
4. **A front-view painting covers only what it sees.** The fit holds while his face is toward
   the camera, looking down and in three-quarter view. Near the end of the shot, as he turns
   toward the window, the temple and the ear fall back to colours sampled from the painting.
   They hold up but are less drawn. A side view painted to the same landmarks would finish
   the head.
5. **The costume costs contrast.** Measured on the same 15 frames as section 3:

   | | references | first man | afterrain man |
   |---|---|---|---|
   | blur (higher = softer) | 0.41 to 0.45 | 0.42 | 0.43 |
   | mean lightness | 26 to 45 | 39 | 36 |
   | lightness std (contrast) | 14.5 to 16.3 | 17.5 | 19.2 |
   | saturation | 0.28 to 0.57 | 0.33 | 0.47 |
   | 5th / 95th percentile | 6.5 to 17 / 56 to 68 | 13 / 65 | 7 / 65 |
   | chroma / luma at edges | 0.83 to 0.95 | 1.02 | 1.23 |
   | mid-band texture energy | 0.011 to 0.018 | 0.004 | 0.005 |

   Softness, lightness, saturation and both percentiles stay in the references' range.
   Contrast and colour edges move further out. Only the man changed, so he causes both. The
   dark jacket, turtleneck and hair deepen the darks (the 5th percentile falls from 13 to 7)
   under the same sun patch. The colour edges most likely come from the rust jacket meeting
   the navy turtleneck and the green wainscot: colours of similar value but very different
   hue. I kept the finish identical so the comparison isolates the man, and I have not tried
   a fix. A slight chroma soften in the finish or a lighter jacket are the obvious things to
   try.
6. **Smaller flaws.** The top of the hair shows blocky light patches where the locks
   painting's highlights meet the 512-texel mosaic. Frame-to-frame change peaks smoothly with
   the head turn (median 2.0, max 2.85, no pops).

### Reproduce

The new scripts are `src/ar_character.py`, `src/ar_decimate.py`, `src/ar_anim.py`,
`src/ar_landmarks.py` and `src/ar_paint.py`. The bake, painter pass, render and finish are the
same scripts as before, pointed at a separate build tree with `INKWELL_BUILD=build/ar` (their
defaults are unchanged).

```
cd /workspace/test/inkwell
python src/ar_character.py rest          # detailed parts, decimation weights, painting fields
src/bl src/ar_decimate.py                # display meshes, one budget per part (Blender)
python src/ar_character.py bind          # display -> detailed bindings
python src/ar_anim.py                    # key poses, 150-frame performance, camera
python src/ar_paint.py                   # skin, jacket, turtleneck, eyes
cp build/tex/{calendar,clock,grille,newspaper,picture,street}.png build/ar/tex/   # set props from section 5
INKWELL_BUILD=build/ar src/bl src/scene.py -- bake           # character x2 poses + set (~10 min)
INKWELL_BUILD=build/ar python src/make_paint.py
INKWELL_BUILD=build/ar INKWELL_FRAMES=out/ar/frames src/bl src/scene.py -- render 0 150
python src/finish_film.py out/ar/frames out/inkwell_afterrain.mp4
python study/afterrain/make_sheets.py    # stills, comparisons, statistics
```

The landmarks were read from gridded crops made with `scratch/ar/front_ar.py` and checked
with `scratch/ar/warp_check.py`.

## Credits

Character base mesh, targets, skeleton, proxy meshes, clothes, eyebrows, eyelashes, eyes
and skin texture: MakeHuman (CC0). Everything else (set, textures, lighting, animation) was
made procedurally for this experiment.

The second man's face, hair and jacket artwork is afterrain's `oil.png`, an original imagegen
sheet made for that experiment (see `test/afterrain/README.md`), used in place.
