---
name: sculta-check
description: Measure .sculta geometry before calling a stage done — mesh health, dimensions, contacts, floating parts, shells and silent no-op edits. Use whenever a Sculta model is edited, before render/critique, and whenever an edit claims to have changed volume, bbox or a part.
---

# Sculta check

Two rules govern every stage:

1. **The numbers beat your eyes.** A plausible render is not evidence. Never
   call a stage done while `sculta_check.py` reports errors; fix them first.
2. **Edit the script; never regenerate it.** Make targeted edits to the same
   `.sculta` file, then re-measure. A rewrite breaks comparability with the
   baseline and hides regressions.

`<skill>` is the folder containing this SKILL.md.

## Tools

| file in `<skill>/` | what it does |
|---|---|
| `sculta_check.py` | **entry point.** One `sculta eval --scene --critique --strict --json` observation + scene GLB; emits coded findings with measured/expected/delta/tolerance |
| `sculta_views.py` | 4-view review sheet (`sculta render --view quad`, or one render per view tiled 2x2). The no-Blender replacement for blender-modeler's `render_views.py` |
| `README.md` | CLI, spec keys, check codes, exit codes, worked example on `car_v3.sculta` |
| `tests/test_sculta_check.py` | offline tests: pass, fail, floating part, shell contract, silent no-op pair |
| `tests/run_tests.py` | runs those tests without pytest installed |

## Workflow loop

1. Write a spec (optional but required for dimension/shell/attachment gates).
   Real dimensions, `parts.<name>.solids`, `attached_to`, `expect_embedded`.
2. Run `python3 <skill>/sculta_check.py model.sculta --spec spec.json --out report.json`.
   Read every error first. Fix the specific numbers, re-run. For a GLB-style
   Y-up scene add `--up y` so grounding uses bbox-min Y; `--depth-pairs N`
   (default 60) controls how many embedded pairs get a penetration estimate,
   and a `PENETRATION_DEPTH_CAPPED` info finding flags any that were skipped.
3. Before an edit, keep the report as a baseline. After the edit, run:
   `python3 <skill>/sculta_check.py model.sculta --baseline report.json --expect-change volume`.
   Exit 4 means the claimed edit changed nothing: stop and fix the edit.
   Use `--expect-change part:<name>:volume` to gate one named part (also
   `bbox|size|components|tags`); unknown part names report
   `BASELINE_PART_MISSING` and fail, not a tool error.
4. Only after 0 errors, render and critique. Do not let the image override the
   numbers.

Exit codes: 0 clean, 1 tool/IO error, 2 usage error (including a missing input
file), 3 geometry findings, 4 expected change not detected, 5 strict/invariant
failure. Precedence: 5 > 1 > 4 > 3 > 0, so a no-op never masks a strict failure.
`--json` prints the full report; `--json <path>` also writes it (same as
`--json --out <path>`); `--verbose` prints every finding instead of
the first 80 lines. Each contact reports `min_distance_basis` (`sculta` when
Sculta supplied `min_distance`, else `vertex`) so a distance is never a mix of
the two measurements.
