# t75 — gate mode: two-time-only (Option C) acceptance

Worktree `agentcraft/wren/t71-publish-mix-vo-subs`, base `04dbc3d` (main).
Thresholds and sampling are untouched.

## What changed

| file | change |
|---|---|
| `shorts/scripts/picture_gate.py` | `ACCEPTANCE_STRICT` / `ACCEPTANCE_TWO_TIME`; `evaluate(..., acceptance=...)` and `gate_project(..., acceptance=...)`; report gains `acceptance`, `diagnostics`, `gating`; `ok` = no *gating* miss. `print_result` names the mode and prints the actual ssim/edge diagnostics; `--two-time-only` / `--acceptance` CLI. |
| `shorts/scripts/gate_stills.py` | `--two-time-only` (and `--acceptance` / `PICTURE_ACCEPTANCE`), rc from two_time acceptance; default (no flag) is still strict. |
| `shorts/scripts/frames.py` | `--gate-two-time` / `--acceptance` / `PICTURE_ACCEPTANCE`; pre-render gate uses the selected mode and still empties `frames/f_*.png` on failure; `--gate-strict` still means strict. |
| `shorts/scripts/picture_gate.py` | manifest samples now carry the still sidecar `t` as `rendered_t`, so a stale manifest still is named and fails instead of being re-labelled (docstring already claimed this). |
| `shorts/scripts/PICTURE_GATE.md` | documents the modes and commands. |
| `shorts/scripts/test_picture_gate.py` | +10 tests (24 → 34): two-time pass with ssim/edge misses, strict still fails, static track fails, stale fails, missing sample fails, unknown mode rejected, manifest sidecar staleness, gate_stills rc forwarding (pass/fail/default-strict). |

Semantics: in `two_time` mode only the per-shot two-time track and integrity
misses (missing/unreadable still, sample outside the shot interior, stale
sidecar) gate. SSIM and edge are still computed and printed with their
actual numbers as non-gating diagnostics. No threshold or tolerance changed.

## Real-data check (t70 final stills, reference fs-ytP2dzZs)

Manifest: `tmp/t75/samples.json` (c01 start 0.215 / mid 2.15 / end 4.085,
stills `shorts/kit3d/out/t70/final/`).

```
gate_stills.py --project /workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts \
  --strict --manifest tmp/t75/samples.json          # rc=1 (unchanged strict)
  --two-time-only --manifest tmp/t75/samples.json   # rc=0 (two-time acceptance)
```

two_time 1.000 (6/6) PASS (bar 0.833). Diagnostics (non-gating, actual):
ssim 0.750 / 0.795 / 0.809 (bar 0.812); edge 0.313 / 0.273 / 0.143 (bar
0.429, known block-primitive cap). Stale probe (`tmp/t75/stale.json`, end
sample labelled 4.250 for a 4.085 still) → rc=1, named as stale.

## Tests

- `shorts/scripts`: `python -m unittest test_picture_gate` → 34/34 OK.
- `python test_blender_motion.py` → STEP ok blender motion.
- `python test_blender_parallel.py` → STEP ok blender parallel.

No render was run in this task; no reference frame copied; nothing outside
the worktree written.
