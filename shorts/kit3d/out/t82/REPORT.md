# t82 — per-shot camera/actor tracks, 42-sample two_time gate

Thresholds frozen: ssim 0.812 / edge 0.429 / two_time 0.833 (5/6). GLB sha 715e2600…, renderer sha as committed. Two tuning passes only; stopped after pass 2.

## Reference targets (t67 sample times, overlay-masked)

| shot | start/mid/end (s) | ref d01 cov,cx,cy | ref d12 cov,cx,cy |
|---|---|---|---|
| c01 | 0.215 / 2.150 / 4.085 | -0.0719, -0.0555, +0.1313 | -0.0571, +0.0455, -0.0685 |
| c02 | 4.320 / 4.350 / 4.380 | +0.0274, +0.0091, +0.0041 | +0.0000, +0.0000, +0.0000 |
| c03 | 4.550 / 5.800 / 7.050 | +0.0500, +0.0578, +0.1459 | -0.0544, -0.0859, -0.1504 |
| c04 | 7.350 / 7.650 / 7.950 | -0.0340, +0.0063, -0.0301 | +0.0140, -0.0295, +0.0180 |
| c05 | 8.265 / 9.750 / 11.235 | +0.0368, -0.0200, -0.1086 | -0.0007, +0.0490, +0.0157 |
| c06 | 11.550 / 12.050 / 12.550 | -0.0613, +0.0561, -0.0229 | +0.0017, -0.0057, +0.0376 |
| c07 | 13.083 / 17.392 / 21.700 | -0.0000, +0.0735, -0.0201 | -0.0835, +0.0176, -0.1212 |
| c08 | 22.160 / 23.600 / 25.040 | +0.0500, +0.0821, -0.0215 | +0.0711, +0.0371, +0.0695 |
| c09 | 25.350 / 25.400 / 25.450 | -0.0121, +0.0012, -0.0042 | -0.0250, +0.0112, +0.0492 |
| c10 | 25.750 / 26.750 / 27.750 | +0.0659, +0.0915, +0.0020 | -0.0713, -0.1244, +0.0114 |
| c11 | 28.050 / 29.400 / 30.750 | +0.0742, -0.0616, +0.0983 | -0.0005, +0.0311, +0.0511 |
| c12 | 31.185 / 33.750 / 36.315 | -0.0092, -0.0110, +0.0368 | +0.0149, +0.0556, -0.0464 |
| c13 | 36.750 / 36.800 / 36.850 | +0.0037, -0.0034, -0.0116 | +0.0007, +0.0086, -0.0241 |
| c14 | 38.250 / 39.240 / 40.230 | -0.0215, +0.0173, -0.0075 | -0.0241, -0.0318, +0.0433 |

## Pass 2 result (authoritative gate run)

| shot | two_time | hits | d01 gen (cov,cx,cy) | ref | d12 gen | ref | misses |
|---|---|---|---|---|---|---|---|
| c01 | **0.833** | 5/6 | +0.0071, -0.0863, +0.1018 | -0.0719, -0.0555, +0.1313 | -0.0442, +0.0783, -0.0769 | -0.0571, +0.0455, -0.0685 | d01/coverage |
| c02 | **0.500** | 3/6 | -0.0010, -0.0121, +0.0156 | +0.0274, +0.0091, +0.0041 | +0.0124, +0.0273, -0.0052 | +0.0000, +0.0000, +0.0000 | d01/coverage, d12/coverage, d12/cx |
| c03 | **0.500** | 3/6 | +0.4059, -0.0960, +0.0893 | +0.0500, +0.0578, +0.1459 | -0.1805, -0.0103, +0.0810 | -0.0544, -0.0859, -0.1504 | d01/cx, d12/cx, d12/cy |
| c04 | **0.167** | 1/6 | -0.0504, +0.0414, -0.0168 | -0.0340, +0.0063, -0.0301 | +0.0001, -0.0198, -0.0465 | +0.0140, -0.0295, +0.0180 | d01/cx, d01/cy, d12/coverage, d12/cx, d12/cy |
| c05 | **0.833** | 5/6 | +0.0309, -0.0310, -0.0456 | +0.0368, -0.0200, -0.1086 | -0.0024, +0.0483, +0.0020 | -0.0007, +0.0490, +0.0157 | d01/cx |
| c06 | **0.333** | 2/6 | +0.0113, -0.0726, -0.1387 | -0.0613, +0.0561, -0.0229 | -0.0217, +0.0866, +0.1494 | +0.0017, -0.0057, +0.0376 | d01/coverage, d01/cx, d12/coverage, d12/cx |
| c07 | **0.333** | 2/6 | +0.0365, -0.0149, -0.0868 | -0.0000, +0.0735, -0.0201 | +0.0067, +0.1085, -0.0541 | -0.0835, +0.0176, -0.1212 | d01/coverage, d01/cx, d12/coverage, d12/cx |
| c08 | **0.333** | 2/6 | +0.0115, -0.2113, -0.0074 | +0.0500, +0.0821, -0.0215 | -0.0171, +0.2638, -0.0805 | +0.0711, +0.0371, +0.0695 | d01/cx, d01/cy, d12/coverage, d12/cy |
| c09 | **0.167** | 1/6 | +0.0509, -0.0347, +0.0240 | -0.0121, +0.0012, -0.0042 | -0.0557, +0.0770, +0.0089 | -0.0250, +0.0112, +0.0492 | d01/coverage, d01/cx, d01/cy, d12/cx, d12/cy |
| c10 | **0.333** | 2/6 | +0.0035, +0.0393, +0.0561 | +0.0659, +0.0915, +0.0020 | -0.0309, -0.0157, -0.0861 | -0.0713, -0.1244, +0.0114 | d01/coverage, d01/cy, d12/cx, d12/cy |
| c11 | **0.667** | 4/6 | +0.0239, +0.0159, +0.0555 | +0.0742, -0.0616, +0.0983 | +0.0239, +0.0306, +0.0374 | -0.0005, +0.0311, +0.0511 | d01/cx, d12/coverage |
| c12 | **0.500** | 3/6 | +0.0105, +0.0239, +0.0442 | -0.0092, -0.0110, +0.0368 | +0.0371, -0.1111, -0.0773 | +0.0149, +0.0556, -0.0464 | d01/coverage, d01/cx, d12/cx |
| c13 | **0.000** | 0/6 | -0.0148, -0.0836, -0.0518 | +0.0037, -0.0034, -0.0116 | +0.0643, +0.0342, +0.0574 | +0.0007, +0.0086, -0.0241 | d01/coverage, d01/cx, d01/cy, d12/coverage, d12/cx, d12/cy |
| c14 | **0.333** | 2/6 | -0.0217, -0.0930, -0.0198 | -0.0215, +0.0173, -0.0075 | -0.0077, +0.0483, +0.0179 | -0.0241, -0.0318, +0.0433 | d01/cx, d12/coverage, d12/cx, d12/cy |

Pass 1 vs pass 2 scores: c01 5→5/6, c02 4→3/6, c03 2→3/6, c04 4→1/6, c05 3→5/6, c06 3→2/6, c07 2→2/6, c08 2→2/6, c09 2→1/6, c10 1→2/6, c11 4→4/6, c12 2→3/6, c13 3→0/6, c14 2→2/6

- Passing per-shot bar (≥0.833): **2** of 14.

## Tuned per-shot parameters (pass 2)

| shot | yaw s/e (deg) | pitch s/e (deg) | rad s/e (frac) | lift s/e | hero move start (m) | hero move end (m) |
|---|---|---|---|---|---|---|
| c01 | +2.12 / +7.66 | -2.95 / -2.75 | -0.018 / -0.052 | +1.08 / -0.07 | [1.6816, 2.4, 0.991] | [-1.0976, -1.3994, -0.1017] |
| c02 | -12.40 / -1.54 | +2.18 / -0.76 | +0.002 / +0.025 | -0.11 / +0.09 | [-0.7148, -0.7087, -0.5504] | [-0.7822, -0.2748, -0.0784] |
| c03 | -18.00 / +18.00 | +12.00 / +12.00 | -0.240 / -0.064 | -1.80 / -1.80 | [0.0, 0.0, 0.0] | [0.0, 0.0, 0.0] |
| c04 | +9.02 / -0.76 | -4.38 / -1.84 | +0.012 / -0.025 | -0.30 / -0.33 | [0.1342, -0.3993, -0.5916] | [0.1333, -0.3802, -0.266] |
| c05 | -10.07 / +2.49 | +8.87 / +3.75 | +0.079 / +0.045 | -0.18 / +0.07 | [-1.0888, 0.2468, -0.846] | [-0.3057, -0.0178, 0.6237] |
| c06 | -14.96 / -16.30 | +5.88 / -2.15 | +0.057 / +0.036 | +0.17 / -1.69 | [2.02, -0.5342, -0.7466] | [0.3745, 0.1372, 0.7609] |
| c07 | -9.33 / +18.00 | -7.02 / +3.87 | -0.106 / -0.240 | -0.14 / -1.80 | [0.1028, -0.846, -0.4567] | [-2.4, 2.4, -1.5] |
| c08 | -2.58 / -18.00 | -3.09 / +12.00 | -0.036 / -0.240 | +1.80 / +1.20 | [0.2624, -2.4, -1.3954] | [-0.6118, -2.4, 0.5522] |
| c09 | +2.99 / +8.55 | +8.99 / +6.60 | -0.082 / -0.025 | +0.53 / +0.48 | [-0.0142, 1.1152, -0.3314] | [-0.5349, 0.6299, -0.2581] |
| c10 | -18.00 / -18.00 | +9.65 / +11.35 | -0.185 / +0.240 | -1.58 / -1.80 | [-2.4, 2.4, -0.2982] | [-2.4, 2.4, 1.5] |
| c11 | -18.00 / -10.97 | +11.65 / +12.00 | -0.240 / +0.184 | -1.51 / +0.62 | [-2.4, 2.4, 0.5748] | [-0.6217, 0.2763, 0.1606] |
| c12 | -3.51 / +1.33 | -1.43 / -8.16 | -0.098 / +0.066 | +1.45 / +0.79 | [0.2178, 1.7622, -0.1633] | [1.1433, 2.3702, 1.0952] |
| c13 | +9.43 / -14.99 | +0.98 / -1.76 | -0.021 / -0.240 | -0.02 / +0.81 | [-0.1656, -0.1332, -0.0982] | [0.7283, -2.4, -0.6119] |
| c14 | -3.69 / -4.80 | +4.00 / +8.58 | +0.006 / +0.108 | +0.68 / +0.48 | [-0.2415, -0.0529, 0.2574] | [-1.8272, -0.0434, -0.6539] |

Each shot is keyed at its own gate sample times (u anchors), not the shot edges; mid stays zero so the authored/solved mid pose is untouched.

## What remained unreachable

- c03 start is a flat wall in the block set: the generated descriptor is (0.536, 0.505, 0.498) with 0.009 max Jacobian, so no keyed offset can produce the reference motion (coverage −0.07, cy +0.13). c03 end is reachable.
- c04, c07, c08, c10, c12, c14, c09, c13, c02, c06, c11 keep one or more sign flips: the residual direction is opposite to the reference on a coordinate whose reference motion is a subject/staging change, not a camera pan.
- Shots whose start/mid/end fall within 0.10–0.40 s (c02, c09, c13) expose the limit of a 3-key smoothstep: the reference jumps between decoded frames while the renderer may only bend one key.
- Answer: with the current 14 authored base poses and block set the renderer **cannot** meet 0.833 per shot (2/14). It can on c01/c05; the rest need per-shot base-camera re-solve against the reference (content work), not offset tuning, which was the t78 finding.

## Hash and gate record

| fact | value |
|---|---|
| `shorts/scripts/blender_render.py` | `41eec124…c2bd0` (916-line ae07576a base + per-shot keys/anchors) |
| `shorts/kit3d/out/soldier.glb` | `715e2600…b810a` (unchanged) |
| gate command | `gate_stills.py --project tmp/t82/proj --two-time-only --manifest tmp/t82/pass2_samples.json` |
| gate output | `gate_two_time.txt` — rc 1, 12 misses of 14 shots, thresholds 0.812/0.429/0.833 |
| samples | `samples_pass2.json`, contact sheet `sheet_pass2.jpg` (42 tiles) |

## Preservation

- No full render was made and no reference frame was copied into a still. `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames/` still holds 1212 frames; nothing in `/workspace` was written by this task.
- Honest note: those on-disk frames do **not** match `kit-t78/tmp/t78/HANDOFF.sha256` (all 1212 FAILED, and decoded pixels differ from kit-t78's frames), i.e. the t78 handoff was never copied into `/workspace` and `/workspace` still holds the earlier content pass. That is pre-existing and outside t82; nothing was re-rendered or replaced here.