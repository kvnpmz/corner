# FREEZE — new port-7882 bunker visual contract

**UTC timestamp of freeze commit:** `2026-12-03T19:20:29Z`  
**Freeze commit id:** `1c685f4b728c1577f30469697f72cc5bf2b63a29`  
**Branch:** `agentcraft/wren/t2-frozen-visual-contract` (worktree `wren-t2`, main base `a2ae1699956214e40350e9e2d3798a725acca106`)

This is a **NEW** contract for the fresh 7882 bunker visual rebuild. It is explicitly **NOT** the old 7878 gate (`video-pass/profiles`, `gates/profiles`, `thresholds.json`, `picture_gate.py`, `stylegate.py`, renderer hashes). No old gate, profile, threshold or decision was imported or edited. No still, lookdev frame or any render was produced in this task. **No reference frame/image is a render input**: reference pixels are read only by `metrics/measure.py` during scoring, decoded to memory, never written, never supplied to a renderer, scene, texture, plate or camera solve.

## Frozen files and SHA-256 (`sha256sum` output at freeze)

```
88f11ec121fea59139bfa2b21af32cfb55aeab60e737ec4597a34f5bb1b59674  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.json
4c381acfbf53baaa9dae0d8ea0dc47525e3666695cab02f60fc1d16eecc2fdbf  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/metrics/measure.py
363fbf1d701f12098a7b6c456369b64f668ced47013de5140c0edd87ebebc1cc  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/contract/visual_contract_spec.json
```

Sidecar: `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.sha256`  
Helper canonical contract digest (from `visual_contract.py init`, not the file-byte SHA above): `b0c383a25d8f4adbc2be53ea46b7abfbb5fd5fd5fcf717dbd460cf7d5e96f23b`; sidecar `rebuild/visual_contract.json.sha256`.

The helper contract `rebuild/visual_contract.json` embeds the full human/machine-readable spec in its `note` field as JSON with schema `bunker_rebuild_visual_contract_spec_v1`. The structured duplicate is `rebuild/contract/visual_contract_spec.json`. The scorer SHA is pinned in both `metrics.sha256` and `provenance.frozen_tool_shas["metrics/measure.py"].sha256`. One pre-commit corrective re-freeze was performed after an end-to-end guard path check, with Root's approval; `visual_contract.py init` was run with `forced_overwrite:false`, helper scripts were not edited, and no still existed at any point.

## Freeze proof

- `python3 shorts/scripts/rebuild_preflight.py` → status `READY`, exit **0**, JSON at `rebuild/preflight.json`.
- `python3 shorts/scripts/visual_contract.py init --out rebuild/visual_contract.json --targets rebuild/contract/targets.json --preflight rebuild/preflight.json ...` → `FROZEN`, exit **0**, `forced_overwrite:false`.
- `python3 shorts/scripts/visual_contract.py check --contract rebuild/visual_contract.json` → `OK`, exit **0**.
- `python3 rebuild/metrics/test_freeze.py` → `PASS`, exit **0**.
- `python3 rebuild/metrics/measure.py guard` → `ok:true`, 30 render inputs checked, 15 scene modules checked, 0 offenders, exit **0**.
- `python3 rebuild/metrics/measure.py self-test` → `sane:true`, SSIM `1.0`, edge-density ratio `1.0`, mean-gradient ratio `1.0`, actor IoU `1.0`, chroma `0.0`, thumbnail retention `1.0`, exit **0**.
- `python3 rebuild/metrics/measure.py score` was **not** run on any rendered film because no render exists in this task; an in-memory ffmpeg decode smoke test of reference frame 6 returned shape `(1920, 1080, 3)`, exit **0**.
- `python3 shorts/scripts/visual_contract.py evaluate --contract ... --metrics rebuild/contract/helper_eval_smoke.json` → `PASS`, exit **0**; this used synthetic placeholder numbers and is a wiring smoke test, **not** a visual pass or a measured result.
- `sha256sum` of the preserved audio mix `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/edit/mix.wav` is `decbb16b16aa971ed8f160a3739cb1c62c93808b216a0b89744c42ea567fcd9a` (unchanged, not regenerated).

**Statement:** no still/look render existed before freeze commit `1c685f4b728c1577f30469697f72cc5bf2b63a29`. `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/look/` was **absent** at freeze time (verified immediately before and after the commit). No still or look render was made in this task.

## Protected paths

`git diff --stat main -- shorts/scripts/picture_gate.py shorts/scripts/stylegate.py shorts/scripts/blender_render.py shorts/scripts/thresholds.json shorts/gates shorts/video-pass shorts/verify` → **empty**, exit **0**. SHA-256 records are in `rebuild/contract/PROTECTED_SHA256.txt`; `picture_gate.py` `89d84708...`, `blender_render.py` `55323d0b...`; the other listed paths are absent on this main base and therefore recorded as `ABSENT`.

## Frozen targets summary

14 explicit per-shot rows in `rebuild/contract/targets.json` and in the embedded spec (`ssim_min` 0.45–0.48, actor IoU min 0.45–0.47, thumbnail retention min 0.60–0.63, per-shot edge hard bands within 0.75–1.35); overall SSIM >= 0.55, actor-box IoU mean >= 0.45, thumbnail edge retention >= 0.60, chroma/histogram distance <= 0.18, edge-density ratio within 0.90–1.20 overall; absolute floors: per-shot SSIM >= 0.45 and no shot below 0.40, edge ratio 0.75–1.35 per shot. Exact formulas, sample frames (3 x 14 = 42), mask, provenance and pass/fail rule are in the frozen spec.

Next tasks must run `visual_contract.py check` before the first frame, use `measure.py guard`, and judge real rendered frames. Any failure is reported honestly as did-not-meet; nothing in this frozen set may be edited to force a pass.
