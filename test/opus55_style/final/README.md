# Opus 5.5 style experiment: "Rainy-night diner" (5 s)

**Clip:** `final/opus55_diner.mp4` (720x1280, 30 fps, 150 frames = 5.0 s, VP9 ~1 Mbps, the
same delivery as the fragtoons downloads). `final/opus55_diner_master.mp4` is the clean H.264
master of the same frames. Marv (the Corner cast GLB) sits in a diner booth at night, coffee
steaming, rain on the window, while the camera makes one slow continuous dolly-in.

Everything lives in `/workspace/test/opus55_style/`. No project file, reference video or
Part 13 file was modified.

## Approach

1. **Measure the references before building anything** (`analysis/`). I looked at frame
   sheets, crops, motion (optical-flow camera fit, stabilised temporal-variance heatmaps),
   per-frame look statistics (luma percentiles, saturation, Lab a/b split by shadows and
   highlights, spectral energy, flat-area fraction), the rea-video breakdowns and the
   encodes. I measured Corner Parts 11 and 12 the same way, as the baseline.
2. **Render the look instead of faking it**: Blender 5.3 Cycles (CPU), path traced, so the
   lighting is the "remastered" part (soft GI, warm pools of light, glossy bounce, DOF),
   while every *asset* is PS2-grade:
   * CC0 photo textures (Poly Haven) shrunk to 32–128 px per repeat and sampled
     **nearest**, box-projected in object space at real-world scale (texels land at about
     4–15 px on screen, as in the refs); `lib_ps2.photo_mat` (with a texel-contrast control)
   * decimated props, authored 32–96 px textures for the menu board, pie, plate, mug,
     windows and jukebox card (`prep_props_tex.py`)
   * Marv relit from glTF-unlit to Principled with a photographic MakeHuman skin on his
     own UV layout (`prep_marv_tex.py`), IK hands on the mug, breathing and a slow gaze drift
   * procedural, pixel-quantised rain and steam shaders built from math nodes
     (`nodemath.py`, an expression-to-node helper; the OSL versions cost about 30% CPU)
3. **Grade and degrade like the references** (`post.py`): bloom, ACES with a low shoulder,
   a hue-preserving highlight roll-off, a sRGB-space S-curve, red-leaning black lift,
   orange highlight tint, a Lanczos upscale (rendered at 75%) and soft/unsharp, then the
   ~1 Mbps VP9 encode (`encode.sh`).
4. **Iterate against the numbers and the eye**: render, `analysis/compare.py`
   side-by-sides, `analysis/tune_grade.py` (grade variants vs the reference stats), the
   motion tools on my own clip, and forced-choice votes with `glance`.

## What the analysis showed

* **The look is "low-res assets, high-end light".** Photo textures with visible square
  texels (fire, firewood, antlers and plaid are stair-stepped), low-poly faceted hair, and
  above that smooth path-traced lighting: warm light pools, bounce light, bloom, haze, DOF
  in close-ups. Geometry edges are anti-aliased, and the top end is soft (AI upscale plus
  compression).
* **Tone:** highlights never clip (luma p99 162–179 of 255; Corner Parts 11/12 reach
  236–243). Shadows never reach black (p1 10–20) and lean warm red (Lab a +6..+10).
  Highlights are orange (Lab a about +21), not white. Overall Lab a/b is about +14/+15..18.
* **Texture density:** every surface carries readable texture. The flat-area fraction is
  0.13–0.17 even *after* VP9 at 1 Mbps; Corner is at 0.38. Film grain does not help:
  VP9 erases it (my test went from flat 0.02 to 0.43). Only coarse texture survives the codec.
* **Motion (fragtoons):** one continuous ~8 s shot. Either near-static drift (0.17 px/frame,
  -0.4%/s) or a slow true 3D dolly-in (3.1%/s, 1.25 px/frame) with parallax. All motion
  is ambient (steam, fire, snow, breathing, strumming), with residual subject motion of
  about 0.5 px. proudly.jobless is different: cut every ~2.4 s, locked-off shots, talking
  faces, word-by-word captions.
* **Delivery:** VP9 720x1280, about 0.85–1.0 Mbps (fragtoons) and 0.2–0.37 Mbps
  (proudly.jobless). That compression is part of the softness.
* **Corner (Parts 11/12) versus the refs:** clean, evenly lit, hard shadows, crisp flat
  materials, no bloom, haze or DOF, near-clipped highlights, *less* saturated than
  fragtoons (0.42 vs 0.57), and more than twice the high-frequency energy (0.034 vs 0.014).

## Experiments that mattered (and the dead ends)

* **Grade bug that crushed 15% of the frame to black:** contrast around mid grey in
  display-*linear* space pushed everything under ~0.03 linear below zero. Moving contrast
  to an sRGB-space power S-curve plus a tinted lift gave a shadow floor (p1 ~12) and red
  shadows that match the refs.
* **Highlights:** a per-channel tone curve bleaches orange lamps toward yellow-white. A
  75% hue-preserving roll-off (curve on the max channel) keeps them orange, and the low
  shoulder holds p99 at ~175–180.
* **Texture density beats grain:** grain pushes "flat" to 0 before encoding and does
  nothing afterwards. Swapping the formica for wood grain and the plaster for low-res
  brick, adding texel contrast to the vinyl, and mottling Marv's shirt did more.
* **Framing:** my first medium shot (32 mm) read as a character portrait. A wider 28 mm,
  slightly pulled-back framing with a 2%/s dolly-in reads as the refs' "cozy diorama
  with a character idling in it".
* **Marv's shirt collar:** the shirt mesh ends in a 1–2 cm zig-zag polygon edge, so painted
  fixes could not hide it. An alpha cut was worse: the body under it shades lighter. What
  worked was fitting a smooth neckline in 3D (`probe/neckline_field.py`), snapping the
  shirt's neck and sleeve openings onto it (`marv_fix.py`, rest pose, seam-split vertices
  welded first), and rasterising the same 3D field into both atlases so the rib and the
  fabric line up across meshes (`prep_cloth_tex.py`).
* **Cost:** OSL rain/steam became SVM math-node graphs (about 30% faster). Motion blur and
  SSS are off. The final renders at 75% with 20 spp + OIDN and persistent data, then is
  Lanczos-upscaled (the refs are soft AI upscales delivered at ~1 Mbps anyway).

## Result versus the references

(filled in below)

## Remaining discrepancies

(filled in below)

## For Part 13 / future parts

Part 13 was not touched. What transfers, in order of payoff:

1. **Tone, not saturation, is the biggest gap.** Clip highlights at p99 ~175, keep a red
   shadow floor around 10–20/255, and keep lamps orange (`post.py` does this on any EXR
   or PNG sequence). Corner's p99 of 236–243 is what makes it read "clean digital".
2. **Lighting with bounce and bloom** around practical lights. A path-traced pass or
   baked GI on the existing sets, warm key pools, and DOF on close-ups.
3. **Every surface textured at PS2 texel size:** 32–128 px per repeat, nearest-sampled,
   world-scale mapped, with enough contrast to survive a 1 Mbps encode.
4. **fragtoons motion grammar** for ambient beats: one continuous shot, a slow dolly-in
   of about 2–3%/s or a near-static drift, and only idle motion. Talking-head beats keep
   proudly.jobless's 2.4 s locked-off cuts.
5. **Marv's shirt neck and sleeve fix** (`marv_fix.py` + `prep_cloth_tex.py`) applies to any
   render of `marv.glb` (it is a mesh and texture fix, not a scene fix).

## Files

| path | what |
|---|---|
| `final/opus55_diner.mp4` | the clip (VP9 ~1 Mbps, like the refs) |
| `final/opus55_diner_master.mp4` | H.264 CRF 14 master of the same frames |
| `final/compare_*.jpg` | my frame next to fragtoons A and B at matching relative times |
| `work/render_final.sh` | render 150 frames, then post, then encode (one command) |
| `work/build_diner.py` | the whole scene: set, props, lights, Marv, animation, camera, render settings |
| `work/lib_ps2.py` | PS2 texture helpers (`photo_mat`, nearest downscale, primitives, glTF import) |
| `work/nodemath.py` | Python expressions to Cycles math-node graphs (rain, steam) |
| `work/marv_fix.py`, `work/probe/neckline_field.py`, `work/prep_cloth_tex.py` | shirt neckline and sleeve fix |
| `work/prep_marv_tex.py`, `work/prep_props_tex.py` | skin/eye atlases; authored low-res prop textures |
| `work/post.py` | grade: EXR to graded 720x1280 PNG |
| `work/encode.sh` | VP9 delivery encode + H.264 master |
| `work/fetch_ph.py` | CC0 Poly Haven downloader (assets in `assets/ph/`) |
| `analysis/look_stats.py`, `motion_stats.py`, `motion_heatmap.py` | reference measurements |
| `analysis/compare.py`, `tune_grade.py`, `eval_final.sh` | comparison and grade tuning |
| `analysis/eval/glance_votes.md` | forced-choice style votes vs the Corner look |
| `analysis/final_eval/` | measurements of the final clip |
