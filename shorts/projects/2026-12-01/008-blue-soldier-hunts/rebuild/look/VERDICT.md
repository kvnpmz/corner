# t6 VERDICT — DID NOT MEET the frozen v3 visual contract (HOLD)

**Status: HOLD, exit code 2.** The film is **not cleared to render**. One 14-frame
still pass was spent (the 5th and final still set); no second pass, no re-freeze,
no target/gate/threshold edits, no copied or extracted reference pixels as render
inputs. Every generated pixel comes from code/scene data.

## Pre-frame gate and external drift resolution

- Earlier, v3 `check` returned **EXIT 4** because a new `keep-warm-plain-fast-plus.json`
  / `.sha256` appeared in the frozen preset directory (reported mtime 2026-12-03 15:23).
  The four originally frozen `*.sha256` files were byte-identical.
- Root/Marlow had those two files relocated byte-identically to
  `/workspace/tools/thirdparty/keep-warm/style/plus-presets/` before this pass.
  Local hashes there:
  `keep-warm-plain-fast-plus.json` `38cf3f07dc28e68686d5c506b0fe8d22b865ecc363a80785394e2731a0b0d5f3`,
  `keep-warm-plain-fast-plus.sha256` `6c0b49b764af929e592d38cbcd06c32ecd91af20dca9fc50622157d13fb4e8c1`.
  Frozen preset SHA files in the original directory remained
  `e8006eb…`, `8835e8a…`, `9d5a4a1…`, `3f95eaf…`.
- **Pre-frame gate:** `visual_contract.py check --contract rebuild/visual_contract.v3.json`
  → **exit 0**, `status OK`, `changed_paths []`, `checked_paths 22`, evidence
  `look/contract_check_ok_pre_frame.json`. No re-freeze.
- **Final gate after the pass:** same check → **exit 0**, `status OK`, `changed_paths []`,
  evidence `look/contract_check_final.json`. Contract file SHA
  `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`;
  helper canonical SHA `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`.
  `git diff` over contract v3 + sidecar, `measure.py`, `visual_contract.py`,
  `blender_render.py`, `render_chunks.py`, `layout.json`, `shots.json` is **empty (exit 0)**.

## Still pass evidence — exactly ONE pass

Driver: existing `rebuild/render/render_chunks.py`; scene module `rebuild/look/look_scene.py`;
layout `rebuild/scene/layout.json`; frames `6,130,174,230,293,362,521,708,762,803,882,1013,1104,1161`
(the frozen mid frame of each shot); engine `BLENDER_EEVEE`, 16 samples, 6 workers,
`--max-seconds 280` (command under the 330 s cap). Look hash equals the frozen v3 SHA above.
Checkpoint `look/stills_v3/frames.json`: **14/14 done, every frame exit_code 0, 14 unique PNG SHAs**,
mean wall time **15.419 s/frame**. Stdout `look/still_pass_stdout.txt`.

`render/renderer.json` was updated before the pass to `MEASURED_REAL_SET` with the supplied
t4 real-set numbers **8.13 / 8.38 / 8.46 s/frame** (4/5/6 workers, EEVEE, 16 samples, 6 threads).
The t6 still pass itself measured 15.419 s/frame with actor GLB imports; both numbers are
disclosed, and neither changes the frozen engine settings hash.

## Image evidence and vision review

- Per-shot sheets: `look/sheets/shot_01.jpg` … `shot_14.jpg`; overview `look/overview.jpg`.
  Each sheet places the generated still beside the reference thumbnail **for comparison only**.
- Real image inspection: `look/vision_inspection.json` (decoded pixels, auto-level luminance
  maps and colour histograms for every generated still and reference thumb).
- Image-based review: `look/review_round_1.json` (1 of ≤3 rounds; no further rounds needed —
  all 14 shots fail visually). Example observations: shots 3/5/6/7/8/10–14 are essentially a
  uniform blue-black world void (~8/14/21 mean RGB), shots 1/2/4/9 show only faint bright
  wedges/patches. Treads/nosing, landings, cover behind actor, doorway recess, parapet shadow,
  1 s silhouette, hard upper-right sun shadow and material variation are **not visible** in the
  generated frames; reference thumbs are bright tan/grey with readable figures.

## Frozen metrics (unmodified `measure.py`, explicit frame manifest)

Because the still budget is one frame per shot, `look/score_manifest.json` maps all 42 frozen
sample rows (and their next-frame consistency lookups) onto those 14 stills. The resulting
`two_time` value is degenerate (identical frames), **not motion evidence**.

- Direct frozen CLI `measure.py score` exits **1** because of a pre-existing frozen-code bug at
  `measure.py:746` (`contract_path` undefined). `look/run_frozen_score.py` supplies only that
  missing global, with **unmodified frozen measure.py bytes and unchanged metric maths**.
  Score then runs to completion: **exit 2 (HOLD)**, `look/latest_metrics.json`,
  `look/evaluate_metrics.json`, `look/score_stdout.json`.
- `measure.py guard` exits **4** for a pre-existing t1 offender: `scene/derive_layout.py`
  contains reference-tree strings. This is a provenance-scanner finding, not a changed frozen
  file; it was not edited (out of t6 scope). Evidence: `look/measure_guard.json`.
- `visual_contract.py evaluate` → **exit 2**, `result/status HOLD`, `ok=false`,
  `look/evaluate_stdout.json`. Official contract status is **BLOCKED/HOLD, never PASS**.

Overall measured vs frozen target:

| metric | measured | target |
|---|---:|---:|
| overall_ssim | 0.21794 | 0.55 |
| overall_edge | 0.0 | 0.8 |
| overall_actor_iou | 0.0 | 0.45 |
| overall_chroma | 0.74953 | 0.82 |
| overall_thumbnail | 0.08713 | 0.6 |
| per_shot_min_ssim | 0.13215 | 0.45 |
| per_shot_min_edge | 0.0 | 0.6 |

Per-shot (SSIM / edge / actor IoU / thumbnail; all **FAIL**):

| shot | frame | SSIM | edge | IoU | thumbnail |
|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 0.1801 | 0.0 | 0.0 | 0.0 |
| 2 | 130 | 0.1323 | 0.0 | 0.0 | 0.5556 |
| 3 | 174 | 0.1639 | 0.0 | 0.0 | 0.0 |
| 4 | 230 | 0.1321 | 0.0 | 0.0 | 0.0861 |
| 5 | 293 | 0.1678 | 0.0 | 0.0 | 0.0 |
| 6 | 362 | 0.2686 | 0.0 | 0.0 | 0.0 |
| 7 | 521 | 0.1759 | 0.0 | 0.0 | 0.0 |
| 8 | 708 | 0.2038 | 0.0 | 0.0 | 0.0 |
| 9 | 762 | 0.2039 | 0.0 | 0.0 | 0.4217 |
| 10 | 803 | 0.1846 | 0.0 | 0.0 | 0.0 |
| 11 | 882 | 0.1865 | 0.0 | 0.0 | 0.0 |
| 12 | 1013 | 0.2175 | 0.0 | 0.0 | 0.0 |
| 13 | 1104 | 0.2446 | 0.0 | 0.0 | 0.0 |
| 14 | 1161 | 0.1606 | 0.0 | 0.0 | 0.0 |

Failure list count from `measure.py`: **101** (stored in `look/latest_metrics.json`);
evaluate reports every overall and per-shot target as unmet. Full attribution: `look/DIAGNOSIS.md`.

## Honest structural attribution and decision

The dominant cause is **structural**, not a threshold problem: the t5 base cameras are a
framing seed, not a validated solve (self-consistency IoU 0.004, structural RMS mean 2104 px,
shot 6 solve_failed). Shot 1's forward vector is approximately `[-0.388, +0.870, -0.305]`,
pointing toward +Y, while the built courtyard occupies `y = -6.077…0`. Most cameras therefore
see only the dark world background. The rendered set was the **procedural** t4 build from
`layout.json`, not real source geometry. Real PolyFork assets are now available at
`/workspace/tools/polyfork` (kit `world-war-ii-ba2289` plus `concrete-pillbox-ea855a`,
`sanctuary-stair-run-0a2120`, `ammo-crate-ee3ec0`) and are the candidate remedy for the weak
stairs/cover/doorway/material detail, but they do not fix the +Y camera error. T5's preflight
also disclosed shot 7 red out of frame, shot 8 blue 1018 px and shot 9 red 827 px; these
persist. Applying the mandatory shot-3 blocking override leaves the t3 whip continuity check
at **9.113 m > 6.0 m** (shot 2 blue → shot 3 red; different character across a 0.1 s flash
cut). These require a new camera/layout/staging plan and a new contract; they were **not**
fixed by moving reference boxes, retargeting the scorer, or editing the frozen contract.

**Recommendation:** do **not** spend the 1212-frame render. At ~8.46–15.42 s/frame it costs
roughly 2.85–5.2 hours, and the frozen visual contract misses by 0.33 SSIM, 0.80 edge, 0.45 IoU
and 0.51 thumbnail with an empty-frame root cause. Root decides, but t6 recommends stopping
and re-planning cameras/staging under a new contract rather than rendering the film.
