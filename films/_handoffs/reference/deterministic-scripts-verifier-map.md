# Deterministic scripts verifier map

> **Stale paths (checked 2026-12-05).** Every `/workspace/tools/thirdparty/keep-warm/...`
> command below now lives at `/workspace/archive/legacy/keep-warm/...`.

This map is read-only. `session_verifiers.py` prints the mapped commands by default. It runs them only with `--run`. It writes no files. It does not edit gates, thresholds, profiles, reference frames, or AgentCraft state.

Use `--port` to filter one or more ports. Repeat `--port` for more ports. Use `--self-test` to check that mapped paths exist. `--self-test` does not run verifiers.

## Human gate for still checks

`picture_gate.py` and `gate_stills.py` are human-gated. They may collect scores and evidence. They do not decide eye PASS. A human decides eye PASS.

## Exact commands by port

### 7879 frameloop

```bash
python3 /workspace/frameloop/gates/run_gate.py
python3 /workspace/frameloop/renderers/blender/hero_camera_probe.py
python3 /workspace/frameloop/renderers/blender/hero_asset_level_probe.py
python3 /workspace/frameloop/renderers/blender/hero_actor_move_probe.py
python3 /workspace/frameloop/renderers/blender/hero_graded_stage2_probe.py
```

### 7880 film

```bash
python3 /workspace/films/001-first-3d-film/fast-lane-004/tools/verify_t22.py
python3 /workspace/films/001-first-3d-film/fast-lane-005/tools/g5_pipeline.py
python3 /workspace/shorts/scripts/picture_gate.py
python3 /workspace/shorts/scripts/gate_stills.py
```

Human-gated commands in this port:

```bash
python3 /workspace/shorts/scripts/picture_gate.py
python3 /workspace/shorts/scripts/gate_stills.py
```

### 7881 keepwarm

```bash
python3 /workspace/tools/thirdparty/keep-warm/probe_plain_fast_eevee.py
python3 /workspace/tools/thirdparty/keep-warm/probe_plain_fast_cycles.py
python3 /workspace/tools/thirdparty/keep-warm/src/stylegate.py
python3 /workspace/tools/thirdparty/keep-warm/tools/kwm30_driver.py
```

### 7882 bunker

```bash
python3 /workspace/shorts/scripts/rebuild_preflight.py
python3 /workspace/shorts/scripts/visual_contract.py check
python3 /workspace/shorts/scripts/picture_gate.py
python3 /workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/render/render_chunks.py --self-test
```

Human-gated command in this port:

```bash
python3 /workspace/shorts/scripts/picture_gate.py
```

`visual_contract.py` is check only. Do not use init, force, or edit modes.

## Guard list from the bunker HARNESS.md: never edit

- `shorts/scripts/blender_render.py`
- `shorts/scripts/picture_gate.py`
- `shorts/scripts/stylegate.py`
- `shorts/scripts/rebuild_preflight.py` (read-only execution only)
- `shorts/scripts/visual_contract.py` (check only, never init/force/edit)
- `thresholds.json`, `gates/profiles/*`, `video-pass/profiles/*`, `verify/*.json`
- `shorts/publish/2026-12-02/008-blue-soldier-hunts.mp4`
- `edit/mix.wav` and its 11 cues/subs
- reference frames/pixels as render inputs (analysis JSON only)

## No universal gate command

Do not create a universal gate command. Keep one port per command set. Use the exact commands above.
