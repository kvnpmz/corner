# Cedar Pass renderer optimization notes

The original implementation in `/workspace/test/gpt_amberlift/low7500/` is untouched.
All optimized code lives in this folder (`low7500_opt/`), with profiling and benchmark
scripts in `experiments/`.

## Result summary

- Character geometry, snow, and mug vertex output is bit-exact against the original
  renderer across sampled frames and all 84 dumped arrays (`experiments/dump_scene.py`).
- The final graded frame is bit-exact as well. The 150-frame optimized 5-second video
  has the same MD5 as the original video (`b65011102e611c8d58d6b05244cad47c`), and
  sample stills at frames 0/12/35/65/99/114/149 have max channel difference 0.
- `audit.py` passes all 150 frames with exactly 7,500 non-degenerate character
  triangles; `export_glb.py` still produces a valid `Diner_7500.glb`.
- Scene animation is ~9x faster per frame (single character), and the optimized
  renderer is 2-6x faster end-to-end depending on scene complexity and host load.
- A full 60-second, 1800-frame, 12-character "Part 12" crowd workload renders and
  encodes in under 10 minutes (measured below). See `experiments/bench60.py` and
  `experiments/bench60_opt.log`.

## What was slow (baseline profiling)

Per-frame pipeline: build camera/view, `scene.animate` (snow, mug, character), upload
dynamic vertices, shadow depth pass (1536x1536), main shaded pass (1920x1080, 20-tap
shadow), contact SSAO pass (36 taps), float readback, CPU `fx.grade` (steam, glow,
linear grade, shoulder curve, blur, grain, quantization), resize to 720x1280, pipe to
FFmpeg/x264.

Original single-character draw: ~207 ms/frame (quiet host). Original 12-character
crowd (the `proofs/crowd.py` staging with snow disabled) was ~548 ms/frame draw and
~745 ms/frame including resize; extrapolated 1800 frames is ~22 minutes, well over
the 10-minute target.

Dominant costs found:

1. `scene.animate`: rebuilding every static sub-mesh from scratch each frame
   (~34 ms single character), repeated Python loops, `np.cross`, `np.add.at`,
   fancy-index gathers, meshgrid/uv rebuilds, and snow RNG rebuilds.
2. `fx.grade`: ~140 ms/frame because of single-threaded OpenCV (`paint.py` sets
   threads to 1), repeated per-u `scene.action` calls for steam, huge temporary
   arrays in luma/linear/tone-curve stages, repeated Gaussian blurs, and RNG grain
   regenerated per frame even when the seed repeats.
3. Dynamic GL upload allocated buffers/VAOs per texture batch every frame.
4. `final.read(... dtype='f4')` converted float16 -> float32 during a 25 MB readback.
5. CPU grading and GPU rendering ran sequentially.

## Optimizations implemented

### Scene generation (`src/fast.py`, `src/scene.py`, `src/place.py`, `src/model.py`)

- One-time float64 template capture for all rigid sub-meshes (eyes, hat/badges, coat,
  held arm/hand, loose arm/hand, mug body). Per frame they are transformed rigidly and
  emitted as float32 rows in the original texture/batch order.
- Head/neck vertex deformation stays analytic, with precomputed topology scatter
  plans (`np.take` + `np.add.reduceat`) replacing three `np.add.at` calls; explicit
  planar cross product and fast norm matching `np.cross`/`np.linalg.norm` bit for bit;
  flattened matrix-vector rotation; skipped compact-mask copy when no degenerates.
- Vectorized arm/cuff generation with precomputed weights, ring radii, angular
  sin/cos, topology, uv, colours, normals and scatter plans.
- Snow RNG arrays, triangle indices, uv/colour, per-particle scaled offsets and rest
  attributes cached once; per-frame vertex emission vectorized; explicit cross/norm
  and precomputed flat matrix transforms.
- Mesh capture support added to `model.Mesh` without changing original geometry
  helpers or behavior.

### Post-processing (`src/fx.py`)

- Steam wake: analytic vectorized `scene.action` trajectory for all sampled u values
  (identical `cv.line` strokes) and bounding-box-only steam mixing.
- Glow/falloff retained in-place; exact original float32 linear grade sequence
  (`cvtColor` luma -> weighted mix -> contrast/offset/tint) is executed in-place in a
  small persistent NumPy thread pool (6 workers, row stripes). Every float32 rounding
  step matches the original expressions bit for bit.
- Masked shoulder tone curve (only values > 0.83 touched); cached 3-channel scaled
  grain keyed by RNG seed; in-place clip/scale/offset/quantize; in-place blur.
- OpenCV worker threads raised after texture generation (`CEDAR_THREADS`, default 6).

### Rendering pipeline (`src/render.py`)

- Single persistent dynamic GL buffer (growing power-of-two reserve) and two VAOs
  instead of per-texture buffer/VAO creation every frame; dynamic batches are copied
  into a reusable flat float32 staging array and drawn in original texture order using
  `first`/vertices ranges. Shadow pass renders the contiguous dynamic range in one draw.
- Float16 readback (`dtype='f2'`) then exact NumPy cast to float32, halving transfer
  bytes with identical values.
- `build(w)` exposes `draw.raw(t)` (scene + GPU passes + readback) and
  `draw.finish(job)` (grade); `draw(t)` remains the synchronous API used by proofs and
  benchmark tools.
- `render.main()` overlaps GPU/raw rendering of frame f+1 with grading, resize and
  pipe write of frame f using a single background worker (max 2 jobs in flight). Output
  frame order and bytes are unchanged.
- `experiments/bench60.py` provides the 60-second crowd benchmark driver with the
  same staging/camera/audio/FFmpeg settings.

## Measured performance

Scene microbenchmarks (`experiments/timing_scene.py`, quiet host):

| Stage | Original | Optimized |
|---|---:|---:|
| animate total | 38.8 ms | 4.2 ms |
| character + pack | 34.7 ms | 1.9 ms |
| snow | 5.5 ms | 1.7 ms |
| mug | 2.3 ms | 0.23 ms |

Standalone grade on captured frame input (`experiments/bench_grade_opt.py` /
`bench_grade_threads.py` / `bench_linear_inside.py`): original ~142 ms at light load
(up to ~426 ms under host contention); optimized ~60-80 ms at light load and
~95-130 ms under contention, with bit-exact output (after restoring the exact
float32 linear-stage rounding sequence).

End-to-end (external Blender jobs were active in this shared container during
measurements; see `ps`/load notes in logs):

- Full 5-second video (150 frames, 1080 internal -> 720x1280, x264 crf15 slow + AAC):
  original **83.817 s** (558.8 ms/frame) vs optimized pipeline **35.692 s**
  (238.0 ms/frame) under concurrent Blender load, **2.35x faster**. Both encoded
  files have MD5 `b65011102e611c8d58d6b05244cad47c`, identical to the original
  `Cedar_Pass_7500.mp4`. Log: `experiments/bench5_single.log`.
- 12-character crowd sample frames: original ~1.54 s/frame vs optimized ~0.35 s/frame
  under external Blender load (4.4x), sample PNGs bit-identical.
- Original 5-second crowd12 baseline (`experiments/bench60.py --src .../low7500/src
  --pipeline 0 --frames 150 --crowd 12`): **188.937 s** for 150 frames
  (1259.6 ms/frame; raw 1241.5 ms, resize 15.1 ms, pipe write 3.0 ms). Extrapolated
  to 1800 frames: **2267 s (~37.8 minutes)**.
- Optimized 60-second 1800-frame crowd12 pipeline benchmark
  (`experiments/bench60.py`, `experiments/bench60_opt.log`): **460.756 s
  (7.68 minutes)** for all 1800 frames including build, grading, resize, x264 slow
  crf15 encoding and AAC audio, under concurrent external Blender CPU/GPU load (two
  `blender.real` processes active for the entire run). Per-frame averages: raw/GPU
  225.2 ms, grade finish 244.8 ms (overlapped via pipeline), resize 5.7 ms, pipe
  write 3.3 ms, overall 256.0 ms/frame. Output:
  `Cedar_Pass_60s_crowd12.mp4`, 720x1280, 30 fps, 1800 frames, 60.000 s, 28.4 MB.
  This is a **4.9x speedup** over the extrapolated original crowd baseline, and
  meets the <10-minute target with ~2.3 minutes of margin even under contention.

## Verification

- `experiments/dump_scene.py` original vs optimized: 84/84 arrays bit-exact.
- `experiments/refs_orig_1080` vs `experiments/refs_exact`: max diff 0 for all seven
  1080 and 720 reference stills.
- `experiments/orig_5s.mp4` vs `low7500_opt/Cedar_Pass_7500.mp4`: byte-identical.
- `experiments/crowd_orig` vs `experiments/crowd_opt` frames 0/65: max diff 0.
- `python audit.py`: 150 frames, min/max triangles 7500, head/neck 3468.
- `python export_glb.py`: writes valid `Diner_7500.glb`.

## Folder layout

- `low7500_opt/src/` optimized renderer and unchanged `paint.py`, shaders, `radio.py`.
- `low7500_opt/experiments/` benchmark/profile scripts, reference stills, test videos,
  audio fixtures, and logs.
- `/workspace/test/gpt_amberlift/low7500/` original implementation, preserved.
