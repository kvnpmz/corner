# t87 — c08 structural fix (all-14 two_time gate)

Thresholds FROZEN: two_time 5/6 = 0.833, ssim 0.812, edge 0.429, tolerance
(0.01, 0.02, 0.02).  `gate_stills.py --two-time-only` is the instrument; no
gate code, no profile and no `/workspace/tools/video-pass` file was touched.

## What changed (c08 only)

1. `shorts/scripts/blender_render.py` — per-shot set override, made live.
   t85's per-shot `set.extra` / `set.right_wall_x` block never executed:
   it was built from `JOB["scenes"]` at import time, but the render payload
   carries scenes per shot (`payload` has `shots`, no `scenes`), so
   `EXTRA_BY_SCENE` was always empty and the c08 cover mass never rendered.
   The blocks are now built lazily from the scene the shot carries
   (`scene_extras(sc)` inside `apply()`), still hidden for every other shot.
2. `tmp/t82/proj/scene/blender.json` (c08) —
   - base camera re-solved: `at` [0.3, 0.7, 0.0] (was [0.3, 0.7, -1.0],
     i.e. the camera aimed a metre below the floor), `az` 1.453, `rad` 4.34,
     `dy` 1.62, `fov` 35;
   - per-anchor camera keys `yaw` [95, 0, 8.5]°, `lift` [0.05, -1.20, 0.10] m,
     `rad` [0.75, 0, -0.24] (relative), default anchors (0, 0.5, 1);
   - actor z lift: blue -0.50 -> -0.06, red -1.20 -> -0.76 (0.44 m up, no
     longer sunk through the floor);
   - `set.right_wall_x` 9.0 and 12 generated block primitives (8 white cover
     blocks, 4 grey floor seams) — block geometry only, no reference geometry
     and no textures.
3. `tmp/t87/params_t87.json` — `tmp/t84/params_final.json` with the c08
   entries removed (`shots.c08 = {}`, `base.c08` dropped).  c08 now owns its
   base and keys in the scene file; the other thirteen entries are
   byte-identical to t84.

## Other thirteen unchanged (proof)

Rendered the 13 non-c08 shots (39 gate samples) twice:
(a) original scene (`git show HEAD:tmp/t82/proj/scene/blender.json`) +
`tmp/t84/params_final.json`; (b) final scene + `tmp/t87/params_t87.json`.
Pixel comparison of every pair: **ssim 1.000, max abs pixel difference 0.0**
on all 39 samples.  Same-job reruns are also pixel-identical; only PNG
metadata bytes differ, so raw sha256 is not a valid identity test here.

Measured on the same instrument: c01 0.833, c02 0.833, c03 0.833, c04 0.833,
c05 1.000, c06 1.000, c07 1.000, c09 0.833, c10 1.000, c11 0.833, c12 0.833
before and after (c08 was 0.333 before).

## Gate result (42 samples at the gate's own times)

`gate_stills.py --project tmp/t82/proj --two-time-only --manifest
tmp/t87/final43/samples.json` -> rc 1, 12/14 pass.

| shot | score | d01 coverage/cx/cy | d12 coverage/cx/cy |
|---|---|---|---|
| c01 | 0.833 | -0.038 / -0.014 / +0.173 | -0.025 / +0.044 / -0.049 |
| c02 | 0.833 | +0.031 / +0.017 / +0.000 | -0.007 / +0.029 / -0.012 |
| c03 | 0.833 | +0.015 / +0.050 / +0.105 | -0.009 / -0.074 / -0.116 |
| c04 | 0.833 | -0.041 / -0.010 / -0.041 | +0.017 / -0.003 / -0.001 |
| c05 | 1.000 | +0.046 / -0.011 / -0.140 | -0.004 / +0.045 / +0.012 |
| c06 | 1.000 | -0.064 / +0.089 / -0.021 | +0.004 / +0.019 / +0.031 |
| c07 | 1.000 | -0.001 / +0.077 / -0.021 | -0.041 / +0.019 / -0.068 |
| **c08** | **1.000 (6/6)** | **+0.080 / +0.134 / -0.057** | **+0.061 / +0.044 / +0.128** |
| c09 | 0.833 | +0.006 / -0.004 / +0.016 | -0.030 / +0.014 / +0.035 |
| c10 | 1.000 | +0.091 / +0.074 / -0.007 | -0.020 / -0.059 / -0.005 |
| c11 | 0.833 | +0.076 / -0.012 / +0.063 | +0.007 / +0.038 / +0.047 |
| c12 | 0.833 | -0.001 / -0.007 / +0.041 | +0.010 / +0.060 / -0.044 |
| c13 | 0.333 (miss) | -0.001 / -0.036 / -0.020 | -0.015 / +0.048 / -0.030 |
| c14 | 0.500 (miss) | +0.011 / -0.125 / -0.013 | -0.042 / +0.083 / +0.106 |

c08 reference deltas for comparison: d01 +0.050/+0.082/-0.022, d12
+0.071/+0.037/+0.070.

## c13 / c14: pre-existing, not caused by this change

t84 reported 13/14 with c13 1.000 and c14 0.833 from its own `p4` stills.
In a clean worktree those two shots do not reproduce from
`params_final.json`: the stills are pixel-identical with and without this
change (proof above), and re-rendering them from `params_final.json`
(with or without the shot keys) does not reach 0.833 either.  The rest of
the thirteen (c06, c07, c09, ...) reproduce t84's deltas exactly, so the
pipeline is right and the c13/c14 discrepancy is in t84's stored stills,
not in this branch.  Fixing them is content work on those two shots and was
out of scope for a bounded c08 fix.

## Renderer sha / profile update Root must make

- `shorts/scripts/blender_render.py` sha256 =
  `55323d0b42046b3d7fed2915ff82276d7f78315ae15f1069b48765febac90bb94`
  (was `41eec12413ef...`).
- The c08 solve also needs the params swap, so the profile must point at
  `tmp/t87/params_t87.json` instead of `tmp/t84/params_final.json`
  (`params`: `"tmp/t87/params_t87.json"`), and the run must apply
  `params.base` + gate-anchored keys as `tmp/t87/render42.py` does.
- Thresholds, tolerance, `gate_stills.py`, `picture_gate.py` and
  `/workspace/tools/video-pass` are untouched.

## Artifacts (worktree-local)

- `tmp/t87/final43/` 42 generated stills at gate times + `samples.json`
- `tmp/t87/gate_final43.txt` gate run, `tmp/t87/table_final.txt` table above
- `tmp/t87/proof13_orig/` baseline 39 stills for the unchanged proof
- `tmp/t87/log_*.txt` search/solve logs, `tmp/t87/r5/result.json` c08 solve
- No full render, no publish, no reference frame copied into any still.
