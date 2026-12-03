# Rebuild render harness (t1)

## Commands (all <=330 s; driver default bound 300 s)

```bash
# 0. Read-only mandatory preflight (ran from recreated worktree a2ae169)
python3 shorts/scripts/rebuild_preflight.py > shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/preflight_t1.json

# 1. Dimensional contract
python3 shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/scene/derive_layout.py
python3 shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/scene/test_layout_contract.py

# 2. MANDATORY before any frame: explicit ACTIVE v3 path from CONTRACT_CURRENT.txt
python3 shorts/scripts/visual_contract.py check --contract shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.v3.json

# 3. Bounded spike (5 views x 2 engines = exactly 10 frames, 720x1280)
python3 shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/spike/run_spike.py

# 4. Resumable chunk render (fake self-test needs no contract or Blender)
python3 shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/render/render_chunks.py --self-test

# Real frames: engine/settings quoted EXACTLY from render/renderer.json (chosen: BLENDER_EEVEE),
# look hash = SHA-256 of the frozen rebuild/visual_contract.v3.json.
python3 shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/render/render_chunks.py \
  --scene-module shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/render/frame_scene.py \
  --frames 1-1212 --target-dir shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/frames \
  --look-hash da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece \
  --engine BLENDER_EEVEE \
  --engine-settings '{"name": "BLENDER_EEVEE", "samples": 16, "threads": 6}' --max-seconds 300
```

## Recorded preflight / contract-check exit codes (t1)

- `python3 shorts/scripts/rebuild_preflight.py` → **exit 0**, status READY; evidence:
  `rebuild/preflight_t1.json`. Handoff SHA `8319eab0c5540f5fcce2aac0adb5fe381add13971b158eec13a01f02f37df1f3`;
  `blender_render.py` SHA `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94`.
- Earlier pre-merge check on the retired default path returned **exit 3** (contract absent); no frames were rendered then.
- MANDATORY pre-frame check after t2 v3 merge, on the explicit path from `CONTRACT_CURRENT.txt`:
  `python3 shorts/scripts/visual_contract.py check --contract shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.v3.json`
  → **exit 0** (`status OK`, `checked_paths 22`, `changed_paths []`), evidence:
  `rebuild/spike/visual_contract_check.json`. Contract file SHA-256
  `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`; helper
  canonical hash `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`.
  This check ran before frame 1; no `--force`, no contract edits.
- Guard diff: `git diff --stat main -- shorts/scripts/blender_render.py shorts/scripts/picture_gate.py shorts/scripts/stylegate.py shorts/scripts/rebuild_preflight.py shorts/scripts/visual_contract.py` → **exit 0, empty output**.
- Tool SHAs: `rebuild_preflight.py` `02cf2c896490b5029aa78335e3d43e15afc2ff0ad2837ebda127a28a7918285b`,
  `visual_contract.py` `9f47362c1b094a8828944806cdad54fcb454e636d73dce4691dd725718a5e6be`.

## Checkpoint semantics

`frames.json` stores `lookHash`, `engineHash` (engine + settings), `sceneModuleSha`,
`done` and per-frame records with `pngSha256`, exit code and seconds. A frame is
complete only when `f_%05d.png` exists and its SHA matches the checkpoint.
Every frame is written to `f_%05d.png.part.png` then atomically renamed.
On re-run, complete frames are skipped. A changed look hash, engine hash or
scene-module SHA causes exit 2 before any render (no repaint). Worker pool is
6 on a 12-core host; `--max-seconds` stops scheduling new work, saves the
checkpoint and returns exit 3. Kill/resume evidence for 10 frames:
`render/self_test/resume_evidence.json` (kill exit -15 at 6/10, resume exit 0,
10/10 frames, no gaps, no repainted frames).

## Budget accounting

- Spike: **exactly 10 frames** (5 views x Cycles CPU/OIDN and EEVEE), no look stills.
  EEVEE 5 frames at mean 1.461 s/frame, command wall 7.649 s; Cycles 5 frames at
  mean 24.777 s/frame, command wall 124.267 s (both exit 0). Each Blender command
  was capped at 140 s; the outer runner at 220 s. Evidence: `spike/REPORT.md`,
  `spike/spike_report.json`, PNGs in `spike/cycles/` and `spike/eevee/`.
  Chosen renderer: EEVEE (17x faster headless here), see `render/renderer.json`.
- Look/still passes: budget 5 (owned by t6); none spent here.
- Full film: budget 1212 frames, 720x1280, 30 fps, 40.400 s; not started by t1.

## Exact guard list — files never edited

- `shorts/scripts/blender_render.py` (sha256 55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94)
- `shorts/scripts/picture_gate.py`
- `shorts/scripts/stylegate.py`
- `shorts/scripts/rebuild_preflight.py` (read-only execution only)
- `shorts/scripts/visual_contract.py` (check only, never init/force/edit)
- `thresholds.json`, `gates/profiles/*`, `video-pass/profiles/*`, `verify/*.json`
- `shorts/publish/2026-12-02/008-blue-soldier-hunts.mp4`
- `edit/mix.wav` and its 11 cues/subs
- reference frames/pixels as render inputs (analysis JSON only)
