# HISTORY — t6 hold before the single still pass (SUPERSEDED)

This document records the earlier EXIT-4 external-drift hold. It is **superseded**: the
pane was restored, the pre-frame v3 check returned exit 0, and the ONE 14-frame pass was
rendered and evaluated. Current result: **HOLD / did-not-meet** in `look/VERDICT.md`, with
failure attribution in `look/DIAGNOSIS.md`. The exit-4 section below is retained as evidence
only and is no longer the active status.

## Exact gate evidence

Command (before frame 1):

```
python3 shorts/scripts/visual_contract.py check --contract shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.v3.json
```

Result: exit **4**, `status=BLOCKED`, `changed_paths=["/workspace/tools/thirdparty/keep-warm/style/presets"]`,
`missing_paths=[]`, `checked_paths=22`, canonical contract SHA
`0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`
(file SHA `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`).

Cause: after v3 froze four `*.sha256` files in that external directory, two files
appeared: `keep-warm-plain-fast-plus.json` and `keep-warm-plain-fast-plus.sha256`
(mtime 2026-12-03 15:23). The four originally frozen files remain byte-identical;
the helper's directory aggregate hash changed. I escalated to Marlow immediately,
asked Root (tool timed out with no answer), and was told by Marlow to **hold the
render** until the owning goal restores the pane. I did not re-freeze, edit the
contract/targets/gates/thresholds, delete the new files, or work around the gate.

Evidence: `look/contract_check_exit4.json`.

## Zero-render preconditions completed (all writes inside kit-t6)

1. **Overrides applied and SHA-proven.** `look/apply_effective_blocking.py --commit`
   applied all 15 t5 `blocking_overrides` to `scene/blocking.json`; applied set ==
   override set; canonical SHA
   `86254e537ae570441e0df090ee655fa8db27e3474a156d158d8f6cb6174657c1` matched
   `camera/shots.json blocking_overrides_sha256`. Derived `root_motion_m` was
   recomputed from applied endpoints. Full applied table:
   `look/effective_blocking.json` (SHA `c20f6131e93ea7257e9c66aa5d5246f11f308dbbd5ecfc7f81fd782b028492d2`).
   `test_blocking.py`: 10 tests, **9 pass / 1 fail** (`test_flash_and_whip_continuity`:
   shot-2 blue to shot-3 red distance **9.113 m > 6.0 m**). This failure is caused by
   the mandatory shot-3 override moving red to `y=-5.4889`; I did not undo the
   override or move reference boxes to satisfy the test. Output:
   `look/test_blocking_after_overrides.txt`.
2. **Renderer measurement updated.** `render/renderer.json`: `estimate_status=
   MEASURED_REAL_SET`, engine `BLENDER_EEVEE`, 16 samples, 6 threads,
   8.13 / 8.38 / 8.46 s/frame at 4 / 5 / 6 workers (1212-frame estimate
   10258.32 s at 6 workers if it ever proceeds).
3. **Zero-render geometric preflight** (`look/preflight_zero_render.json`): all 14
   cameras present at 720x1280, focal 560 px / 28 mm. All actors inside
   `blocking.json set_bounds_m`; zero solid penetrations in cover/walls. Screen
   heights at frozen mid frames: shot 1 blue 164 px, 2 blue 152, 3 red 78, 4 no
   actor (set-only stair), 5 blue 107, 6 red 94 (doorway composition; t5
   `solve_failed`, no actor expected), 7 red **543 px and outside frame**, blue
   135, 8 red 85, blue **1018 px (implausibly large)**, 9 red **827 px** (whip/set
   shot), blue 183, 10 blue 144/red 60, 11 blue 135/red 84, 12 blue 150/red 76,
   13 blue 152/red 59, 14 red 117. Shot 7's out-of-frame red, shot 8's 1018 px blue,
   and shot 9's 827 px red are disclosed **before** rendering as geometry/framing
   risks from t5's framing-seed cameras; I did not move cameras to fix the scorer.

Frozen-file diff (`git diff` over contract v3 + sidecar, measure.py, visual_contract.py,
blender_render.py, gates, layout.json, shots.json, render_chunks.py): **empty, exit 0**.
Contract and measure.py SHAs unchanged (`da399e8…`, `2e7dfb2…`).

## Superseded work list

The items below were completed after the pane was restored: ONE 14-frame pass with all
per-frame exit codes 0 (`look/stills_v3/frames.json`), 14 sheets + overview, one image-based
review round (`look/review_round_1.json`), `measure.py score` (exit 2), `visual_contract.py
evaluate` (exit 2 / HOLD), `VERDICT.md` and `DIAGNOSIS.md`.

## Superseded decision

The active recommendation is in `look/VERDICT.md`: film not cleared; a 1212-frame render is
not worth spending because the frozen contract was missed with structural causes.
