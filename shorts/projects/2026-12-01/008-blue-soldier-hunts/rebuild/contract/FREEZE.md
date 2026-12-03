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

## v2 correction (disclosed re-freeze) — 2026-12-03T19:34:18Z

Marlow review found two verdict-path defects in v1. Root approved a second corrective re-freeze. **No still, lookdev frame or render existed before v1 or before v2; `rebuild/look/` was absent at both freeze instants. No reference frames were used as generated inputs in any dry run.** v1 SHAs above are retained as history and are not rewritten.

**Exact defects fixed:**

1. FALSE-FAIL: `visual_contract.py evaluate` reads only top-level metrics / a `metrics` object, but v1 `measure.py` emitted contract target keys only under `helper_metrics` and never emitted the 56 `shot_NN_*` keys. Every future evaluate would have returned HOLD with 56 `missing_metrics` regardless of render quality.
2. LOOSE SECOND PATH: v1 `edge_agreement` decayed linearly outside the band, so target `0.6` could pass a per-shot edge ratio near `0.61`; overall `0.80` could pass outside the frozen `0.90–1.20` band, contradicting `measure.py`'s internal hard-band pass.

**Changed formula/code lines:** `edge_agreement(r,low,high)` is now the hard clamp `1.0 if low <= r <= high else 0.0`, using the frozen per-shot hard band (`edge_ratio_min/max`, inside `0.75–1.35`) and the overall band (`0.90–1.20`). New `metric_values()` emits all **64** numeric contract target keys at the report top level, in `metrics`, in `helper_metrics`, and via the new `score --metrics-out` flat JSON; per-shot observed values are the **minimum over that shot's 3 samples**. New `internal_verdict()` compares those same emitted keys to the same frozen targets, so `measure.py` and `visual_contract.py evaluate` cannot disagree.

### v2 SHAs (new; v1 SHAs in the block above remain history)

```
6d9e8b3cb41939197c7e1ebc7f16df4e5e0a0350b86a4a281a0c55a7a0e1d2ea  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.json
2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/metrics/measure.py
a66cdcf7f5fe6d3722d3182e29ffafb6a4b5c20ae4ec7ad8c8818340358d49a8  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/contract/visual_contract_spec.json
```

New helper canonical contract digest / `visual_contract.json.sha256`: `fd2812e6891b48c96664d33094e3e362ca099c7aa39b0ef15da11668fdb40031`. New `visual_contract.sha256` pins the three v2 file-byte SHAs above. v2 freeze commit: `f848c68498593b1e016fa55cecff12236fda6b3c` (`visual_contract.py init --force`, status `FROZEN`, `forced_overwrite:true`, helper scripts unmodified).

**v2 verification exit codes:** `rebuild_preflight.py` READY exit **0**; `visual_contract.py init --force` exit **0**; `visual_contract.py check` `OK` exit **0** at the v2 freeze instant (evidence `contract/helper_check_v2.json`); `test_freeze.py` PASS exit **0**; `measure.py guard` ok / 0 offenders exit **0**; `measure.py self-test` sane exit **0**; `metrics/test_wiring.py` all_ok exit **0**.

**Coverage output:** `contract_target_keys=64`, `emitted_keys=64`, `missing_metrics=[]`; helper synthetic PASS exit **0** with `missing_metrics=[]`; helper synthetic HOLD exit **2** with failure `shot_04_ssim_min: measured 0.43 < target 0.48`, and `measure.py internal_pass=false` with the identical failure string — one source of truth proven.

**Four band results:** ratio `0.74` -> agreement `0.0` FAIL/HOLD; `0.76` -> `1.0` PASS; `1.34` -> `1.0` PASS; `1.40` -> `0.0` FAIL/HOLD (plus overall `0.89` and `1.21` both `0.0` FAIL).

**External drift disclosed:** after the v2 preflight and the OK check, an unrelated preset `keep-warm-plain-fast.json` and its `.sha256` appeared in `/workspace/tools/thirdparty/keep-warm/style/presets/`, changing a directory aggregate captured by the helper's frozen-path guard. A later `visual_contract.py check` / CLI `evaluate` therefore returns `4 BLOCKED` on that external path before comparing metrics. `test_wiring.py` stubs only `check_frozen_paths` and runs the unmodified helper `read_contract` + `command_evaluate`, which isolates and proves the verdict wiring; evidence is `contract/wiring_v2.json`. I did not edit or bless that external path. It must be resolved by its owner or by explicit authorization for a third preflight/init.

## v3 active freeze (new path, no --force) — 2026-12-03T19:40:32Z

Marlow authorized a v3 at a NEW path after confirming the helper hashes the whole keep-warm presets directory and a port-7881 run introduced drift outside our control. Root instructed: do **not** edit/delete the external preset file. v3 commit: `96f25636521b6abc915522fa0402bf256a1e6b3b` (`visual_contract.py init --out rebuild/visual_contract.v3.json`, no `--force`, `forced_overwrite:false`). **No still, lookdev frame or render existed before v1, v2 or v3; `rebuild/look/` was absent at all three freeze instants. No reference frames were used as generated inputs in any dry run.** v1 and v2 SHAs above remain history and are unmodified.

### v3 SHAs

```
da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.v3.json
2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/metrics/measure.py
19d8965efecbf5674c40fcc201e3b07d262552c47b864ccd2b45b74789853379  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/contract/visual_contract_spec.json
```

Helper canonical v3 digest / `visual_contract.v3.json.sha256`: `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`. `rebuild/CONTRACT_CURRENT.txt` names the ACTIVE contract/sidecars and the exact `check` / `guard` / `evaluate` commands. Because `measure.py` is frozen with a default `--contract` pointing at the retired v2 path, always pass the active `--contract` from that file. `rebuild/visual_contract.sha256` is now the active-pointer alias to `visual_contract.v3.sha256`; the v2 sidecar and its exact v2 contract/spec bytes are retained as `visual_contract.v2.sha256`, `visual_contract.v2.json`, and `contract/visual_contract_spec.v2.json`.

### External drift evidence and proof of non-modification

The external file is `/workspace/tools/thirdparty/keep-warm/style/presets/keep-warm-plain-fast.json`, SHA-256 `dc7957cca203f63d0dd6858861738d7a11a0c0dac7a1542e0c7fc71a347efc4a`, mtime `2026-12-03 13:31:14.253625819 -0600`, size `13663`; its sidecar `keep-warm-plain-fast.sha256` is `9d5a4a1da5e50adebd69376557cfb7ad92dd4821c7f5c7cfa523026d46d4345a`, same mtime, size `221`. These SHAs/mtime were captured read-only and are included in the v3 preflight's presets-directory aggregate `b1b5e323bccff244c804ded58b891cbdbe22d78b35e8b8e590863b2eefc3f63c`. They were **not** edited, deleted or restored by t2; the mtime predates the v3 freeze timestamp.

### v3 verification exit codes

Fresh `rebuild_preflight.py`: `READY`, exit **0**. `visual_contract.py init --out rebuild/visual_contract.v3.json` (no `--force`): `FROZEN`, exit **0**. `visual_contract.py check --contract rebuild/visual_contract.v3.json`: `OK`, `changed_paths:[]`, exit **0**. `measure.py guard --contract rebuild/visual_contract.v3.json`: `ok:true`, 30 render inputs and 15 scene modules checked, 0 offenders, exit **0**. `test_freeze.py` (active v3 + retained v2 snapshots + history): `PASS`, exit **0**. `measure.py self-test`: sane, exit **0**. `test_wiring.py` now calls the **unmodified helper CLI evaluate with the real frozen-path check** against the active v3 contract: synthetic PASS exit **0** with `missing_metrics=[]`, synthetic HOLD exit **2**, `measure.py internal_pass=false` with the same failure; 64/64 keys emitted; band results `0.74 FAIL`, `0.76 PASS`, `1.34 PASS`, `1.40 FAIL` — all checks exit **0**. Protected-path `git diff --stat main -- …` remains empty, exit **0**.

**Residual risk:** the helper still hashes the entire keep-warm presets directory. If another port adds/changes a preset again, full `visual_contract.py check` / `evaluate` will return `BLOCKED 4` until a further preflight/freeze at another new path is explicitly authorized. Do not edit the external preset to work around it, and do not edit old gates/thresholds or any frozen contract/measure to force a pass.
