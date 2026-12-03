# t84 — t83 continuation, pass 2: 13/14 on the frozen two-time gate

Task: finish t83's content solve with the thresholds frozen (ssim 0.812,
edge 0.429, two_time 5/6), the same GLB (`715e2600…`), no full render, no
publish, and every log/artifact inside this worktree.

## Result

| shot | score | hits | generated d01 (cov,cx,cy) | generated d12 | miss |
|---|---|---|---|---|---|
| c01 | **0.833** | 5/6 | -0.038, -0.014, +0.173 | -0.025, +0.045, -0.049 | d01/cx |
| c02 | **0.833** | 5/6 | +0.031, +0.017, +0.000 | -0.007, +0.030, -0.012 | d12/cx |
| c03 | **0.833** | 5/6 | +0.015, +0.050, +0.105 | -0.009, -0.074, -0.116 | d12/coverage |
| c04 | **0.833** | 5/6 | -0.041, -0.010, -0.041 | +0.017, -0.003, -0.001 | d12/cx |
| c05 | **1.000** | 6/6 | +0.046, -0.011, -0.140 | -0.004, +0.045, +0.012 | — |
| c06 | **1.000** | 6/6 | -0.064, +0.089, -0.021 | +0.004, +0.019, +0.031 | — |
| c07 | **1.000** | 6/6 | -0.001, +0.077, -0.021 | -0.041, +0.019, -0.068 | — |
| c08 | **0.333** | 2/6 | -0.012, +0.002, -0.023 | -0.359, +0.069, -0.274 | d01/coverage, d01/cx, d12/coverage, d12/cy |
| c09 | **0.833** | 5/6 | +0.006, -0.005, +0.016 | -0.030, +0.014, +0.035 | d01/coverage |
| c10 | **1.000** | 6/6 | +0.091, +0.074, -0.007 | -0.020, -0.059, -0.005 | — |
| c11 | **0.833** | 5/6 | +0.076, -0.012, +0.063 | +0.007, +0.038, +0.047 | d01/cx |
| c12 | **0.833** | 5/6 | -0.001, -0.008, +0.041 | +0.010, +0.060, -0.045 | d12/coverage |
| c13 | **1.000** | 6/6 | +0.001, -0.016, -0.012 | +0.001, +0.009, -0.021 | — |
| c14 | **0.833** | 5/6 | -0.019, -0.003, -0.018 | -0.024, -0.001, +0.023 | d12/cx |

Reference targets: `shorts/kit3d/out/t82/ref_targets.json` (unchanged).
Tolerance: coverage 0.01, cx 0.02, cy 0.02 (unchanged).
**13 of 14 shots pass; c08 remains at 2/6.** Gate rc = 1, one miss.

## What changed vs t83

t83 solved toward the raw reference deltas with an LSQ over all six checks.
Six of its nine misses were one tolerance step, because a check passes when
*both* deltas are inside tolerance **or** both are beyond it in the same
direction — targeting the raw delta is stricter than the gate and, for tiny
reference deltas, points the wrong way. Two new commands in
`shorts/kit3d/t84_shot_fix.py` (imports t83/t82 unchanged):

1. `targets` rewrites the reference deltas to the nearest gate-satisfying
   target: `|ref| > tol → 1.3·ref`, `|ref| ≤ tol → 0` (both inside the band).
2. `solve` is t83's local-Jacobian Gauss–Newton with that objective, a weight
   of 1.0 on failing checks and 0.35 on passing ones, and a bounded step.
3. `search` is a measured per-anchor ladder (no linear model): the descriptor
   of an anchor depends only on that anchor's keys, so candidates for one
   anchor can be rendered and scored one frame each; it keeps a move only when
   the gate hits improve (ties broken by distance to the safe target).

Pass B (probes at the pass-2 pose for the nine short shots, 297 stills, then
GN with safe targets) took 5/14 → 10/14. Pass C (measured search for c05,
c06, c10, c08, then the 42-sample render) took 10/14 → 13/14. c05, c06 and
c10 reached 6/6 in one to two measured steps:

| shot | round | move | hits |
|---|---|---|---|
| c05 | 1 | end blue y -1.278 m | 4→6 |
| c06 | 1 | end blue y +1.215 m | 4→6 |
| c10 | 1 | start rad +0.105 | 4→5 |
| c10 | 2 | end yaw 0.0 deg | 5→6 |

## c08: what remains and why (stop table)

Reference deltas: d01 = (+0.050, +0.082, -0.022), d12 = (+0.071, +0.037,
+0.070). Safe targets after ×1.3: d01 = (+0.065, +0.107, -0.028),
d12 = (+0.092, +0.048, +0.090).

Measured anchor descriptors (coverage, cx, cy):

| anchor | generated | chain target (mid ± safe) |
|---|---|---|
| start | 0.522, 0.502, 0.513 | 0.446, 0.397, 0.518 |
| mid | 0.511, 0.504, 0.490 | (anchor kept fixed) |
| end | 0.152, 0.573, 0.216 | 0.603, 0.552, 0.580 |

The end anchor has to gain **+0.45 coverage and +0.36 cy**, and d12 has to
reverse sign: the generated shot loses coverage between mid and end (-0.359)
where the reference gains (+0.071). Three measured rounds moved the end anchor
toward the target (coverage 0.152 → 0.195 → 0.202 → 0.255; cy 0.216 → 0.266 →
0.349 → 0.327) without crossing a single check, because the end target
(coverage 0.603) sits above what the set produces at any anchor of this shot
(measured 0.152–0.522). The 30 candidate end framings tried (10 knobs ×
±1–2 ε, three rounds) peaked at 0.255, so the gap is a set/framing limit,
not an unsolved offset.
The ladder stops at 2/6. That is a set/framing limit, not a missing camera
offset: the shot would need a different backdrop for the end anchor (a denser
edge field than anything in c08's framing) or a different reference target.
The measured search's last c08 camera move (end yaw +18.7 deg) gained no hits,
so c08 was reverted to its pass-B keys in `params_final.json`; the shot keeps
the smaller camera travel.

## Gate record

| fact | value |
|---|---|
| gate command | `gate_stills.py --project tmp/t82/proj --two-time-only --manifest tmp/t84/p4/samples.json` |
| gate output | `gate_p4.txt` — rc 1, 1 miss of 14 (c08 0.333 < 0.833) |
| thresholds | ssim 0.812, edge 0.429, two_time 5/6 (unchanged, non-gating ssim/edge still printed) |
| solver | `shorts/kit3d/t84_shot_fix.py` (targets / solve / search) |
| unit tests | `test_t84_shot_fix.py` — 8 tests pass (no Blender) |
| params | `params_final.json` = pass B + pass C keys; `params_p3.json` = pass B |
| samples | `samples_p3.json`, `samples_p4.json` (42 stills each, gate times) |
| measurements | `p3_measure.json` (10/14), `p4_measure.json` (13/14) |
| probes | `tmp/t84/probeB/` 297 stills + `rec.json` |
| search | `search_report.json` (rounds, descriptors, per-shot stop data) |
| GLB | `shorts/kit3d/out/soldier.glb` 1 529 552 B, sha 715e2600… (untouched) |
| logs | `tmp/t84/logs/*.log`, `tmp/t84/gate_p2.txt` (pass-2 reproduction: 5/14) |

Pass-2 reproduction in this worktree (before any change) matched t83 exactly:
`tmp/t84/gate_p2.txt` — 5/14, same nine misses, same scores.

## Preservation

- No full render, no publish, no publish path touched.
- Every log, probe, still and manifest was written under
  `/root/.agentcraft/goose/worktrees/workspace/kit-t84/tmp/t84/` with
  `TMPDIR` pointed at the worktree; no `/tmp` path and nothing outside the
  repo.
- `/workspace` was read-only: the project copy scored here is the committed
  `tmp/t82/proj`; the 1212 project frames and their checksum evidence are
  untouched.
- No reference frame was copied into any still. `.png` stills are not
  committed; manifests and measurements are.
- `picture_gate.py` thresholds and the GLB are unchanged.
