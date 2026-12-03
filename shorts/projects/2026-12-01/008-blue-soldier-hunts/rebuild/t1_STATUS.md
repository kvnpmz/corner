# t1 status — REVIEW (post-Marlow corrections)

Worktree: `/root/.agentcraft/bunker-rebuild/worktrees/workspace/kit-t1`, branch
`agentcraft/kit/t1-render-harness-layout`, merged main `d470fc6` (`git merge main` exit 0).
All writes remain inside this worktree/project rebuild dir. No publish/network.

## Marlow review fixes (all applied)

1. **Mislabeled stair dimensions corrected**
   - `stair.nosing_overhang`: old `0.506429 m` (25 board px step face) → **0.03 m**,
     provenance marked `assumption, not measured`; wireboard cannot resolve a nosing.
     It is within 0.02–0.05 m and `< 0.2 * going` (0.11344 m).
   - `stair.stringer_thickness`: old `0.810286 m` (40 board px bunker wall) →
     **0.12 m**, provenance `assumption, not measured`, `< stair.width 1.418 m`.
   - Added explicit `stair.step_face_height = 0.506429 m` (25 px, correctly labeled),
     `stair.tread_depth = 0.5672 m` (28 px going), `stair.rise_over_going = 1.5`
     (measured 42/28). Tread width 70 px, rise 42 px and going 28 px are unchanged.
   - Landing depths no longer copy step face height / bunker wall: upper `0.607714 m`
     (measured 30 px slab), lower `0.810286 m` (measured 40 px wall footprint),
     both `>= going`. Roof thickness/parapet/lintel retain the 25 px step face source.
2. **HARNESS.md corrected**: mandatory check uses explicit active v3 path from
   `CONTRACT_CURRENT.txt`; real render example uses `--engine BLENDER_EEVEE` and
   `--engine-settings '{"name": "BLENDER_EEVEE", "samples": 16, "threads": 6}'`
   quoted exactly from `renderer.json`, with the frozen v3 file SHA as `--look-hash`.
3. **renderer.json**: estimate marked `PROVISIONAL`, basis = spike scene not real
   t4 set; t4 must re-measure and update before the 1212-frame render. Explicit
   escalation to Marlow if EEVEE cannot deliver required shadows/AO/material detail;
   no silent engine switch mid-render (engine hash guard would invalidate frames).

## Contract gate (re-checked after layout change)

- `python3 shorts/scripts/visual_contract.py check --contract shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.v3.json`
  → **exit 0**, `status OK`, `checked_paths 22`, `changed_paths []`, `writes []`
  (evidence `rebuild/spike/visual_contract_check.json`). Contract SHA-256
  `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`, helper
  canonical hash `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`.
  Never edited/regenerated, no `--force`.
- Preflight `rebuild_preflight.py`: exit **0** (READY; `rebuild/preflight_t1.json`).

## New schema asserts and negative test

`layout_schema.validate()` now fails on: nosing outside `[0.02,0.05]` or not
`< 0.2*going`; `tread_depth < 0.25*actor scale`; stringer `>= stair.width`;
landing depth `< going`; doorway height `>= wall height`; recorded
`rise_over_going` differing from `rise/going` or from measured `42/28`.

Evidence that the old values fail loudly:

```
OLD_NOSING_ERRORS: ['stair.nosing_overhang: value 0.506429 outside [0.02,0.05]',
                    'stair.nosing_overhang 0.506429 must be < 0.2*going (0.1134)']
OLD_STRINGER_ERRORS: ['stair.stringer_thickness: value 0.810286 outside [0.05,0.4]']
```

`test_layout_contract.py` has 8 tests (was 6), including
`test_mislabeled_nosing_and_stringer_fail_loudly` and
`test_recorded_ratio_and_plausibility`; **8/8 pass, exit 0**.

## Current SHAs

| File | SHA-256 |
|---|---|
| `rebuild/scene/layout.json` | `e88b7cc918d2a519cac9383cd37018691d7fd347ee7ca7fc9aa0668ac39faab6` |
| `rebuild/scene/layout_schema.py` | `4dade26344e811b709c9138e1a7cb319c25e05b783df7865ce292c488e2f7f32` |
| `rebuild/scene/test_layout_contract.py` | `277a6cf1e4053cd66f21731b853d95ef9e5d45a8838346ebb36f96ee83b9f4e9` |
| `rebuild/scene/derive_layout.py` | `11926e4018e8575204eaa84060438cb509652d2a60502ac5bdfa4d922a1d92d0` |
| `rebuild/spike/spike_scene.py` | `f633e8db08f960d826bac6c5ce551925d4c5924e8391869c434d51a9c2ce05b1` |
| `rebuild/spike/run_spike.py` | `0934932946173e64a2e44e14d782e4fb5b105f7fb1ca77afff0be2879b30b1a0` |
| `rebuild/render/render_chunks.py` | `b42694c68f0ded251ede0f6260282af8aec164aed1f9679bdc3e3a469b93e1c8` |
| `rebuild/render/renderer.json` | `9eca77dd4ccc84b4a2b99d4c8a7c196ad199b5c7b96902a1161058ed0460503e` |
| `rebuild/spike/REPORT.md` | `b4955bdf6b74f7d093b193e0928951fdc954d360bb634b06409f1af31a749cc2` |
| `rebuild/spike/spike_report.json` | `95a226c49175ce87bec50f4f412bb2055c6388bde370f9790535cccc8f037e4c` |

## Unchanged spike / driver evidence

Exactly 10 PNGs (5 views x Cycles CPU/OIDN + EEVEE), 720x1280; EEVEE mean 1.461
s/frame (command exit 0, wall 7.649 s), Cycles mean 24.777 s/frame (exit 0, wall
124.267 s), per-frame RSS/PNG mean+std in `spike/REPORT.md`; each Blender command
capped at 140 s. Chosen EEVEE; provisional 1212-frame estimate 4w 442.6 s / 5w
354.0 s / 6w 295.0 s. Chunk driver self-test: kill `-15` at 6/10, resume `0`,
10/10 frames, gaps `[]`, repainted `[]`. `py_compile` exit 0. Guard diff for
`blender_render.py`, `picture_gate.py`, `stylegate.py`, `rebuild_preflight.py`,
`visual_contract.py`: exit **0**, empty. `render_chunks.py` has no reference-image
reads and imports no gate module.

Downstream ownership unchanged: 14-shot camera solve, actor blocking, set lookdev
(5 still-pass budget), vision reviews, 1212-frame render and encode belong to t3–t7.
