#!/usr/bin/env python3
"""Build VERDICT.md and the exception evidence record from the pass-3 artifacts."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

L = Path(__file__).resolve().parent
R2 = L.parent
P = R2.parent
E = L / "evidence"

EXCEPTION = (
    "Root-approved corrected t13 pass (d557/d559). This is the ONE-TIME ROOT EXCEPTION: "
    "exactly ONE corrected 720x1280 still pass (pass 3 of 3) plus ONE third decoded-pixel "
    "vision-review round (round 3; normal cap 2). Record the exception verbatim in "
    "VERDICT.md and evidence."
)
STOP = ("STOP after this pass + review: no further passes, no 1212-frame render, no publish. "
        "If targets still miss, did-not-meet stands.")


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ev(name: str) -> dict:
    return json.loads((E / name).read_text())


def jload(name: str) -> dict:
    return json.loads((L / name).read_text())


exception_doc = {
    "exception_verbatim": EXCEPTION,
    "stop_instruction_verbatim": STOP,
    "approved_by": "Root (d557/d559)",
    "task": "t16 / t13 CORRECTED pass",
    "budget_normal_caps": {"still_passes": 3, "vision_review_rounds": 2},
    "exception_used": {"still_pass": 3, "vision_review_round": 3},
    "contract_sha256_canonical": "7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd",
    "budget_sha256": sha(R2 / "visual_budget.json"),
    "freeze_check_exit_code": ev("freeze_check_t16.json")["exit_code"],
    "freeze_check_sha256": sha(E / "freeze_check_t16.json"),
    "no_frozen_file_edits": True,
    "no_further_passes_authorized": True,
}
(E / "root_exception.json").write_text(json.dumps(exception_doc, indent=2, sort_keys=True) + "\n")

m = jload("evidence/measure_report_corrected.json")
met = m["metrics"]
res = jload("evidence/contract_evaluate_result_corrected.json")
rev = jload("review_round_3.json")
ckpt = {**ev("render_pass_03_1_7.json"), **ev("render_pass_03_8_14.json")}
c1 = ev("render_pass_03_1_7.json")
c2 = ev("render_pass_03_8_14.json")
stills = {int(s["shot"]): s for s in (c1 | c2)["shots"].items()} if False else {}
stills = {int(k): v for k, v in {**c1["shots"], **c2["shots"]}.items()}
rows = []
for shot in range(1, 15):
    r = rev["shots"][shot - 1]
    s = stills[shot]
    rows.append(
        f"| {shot} | {s['frame']} | `{s['path'].replace(str(L) + '/', '')}` | "
        f"`{s['png_sha256']}` | {s['camera_dot_solved']:.9f} | {s['landmark_rms_px']:.3f} | "
        f"{r['luminance_p10_p50_p90'][1]:.2f} | {r['actors_visible']} | {r['set_visible']} | "
        f"{met[f'shot_{shot:02d}_ssim_min']:.6f} | {met[f'shot_{shot:02d}_edge_agreement_min']:.3f} | "
        f"{met[f'shot_{shot:02d}_actor_iou_min']:.6f} |"
    )
metrics_rows = [
    ("overall_ssim", 0.55), ("overall_edge", 0.8), ("overall_actor_iou", 0.45),
    ("overall_chroma", 0.82), ("overall_thumbnail", 0.6),
    ("per_shot_min_ssim", 0.45), ("per_shot_min_edge", 0.6), ("two_time", 0.85),
]
mrows = "\n".join(
    f"| `{k}` | {met[k]:.6f} | {t:.3f} | {'PASS' if (k in ('overall_chroma', 'two_time') and met[k] >= t) or (k not in ('overall_chroma', 'two_time') and met[k] >= t) else 'FAIL'} |"
    for k, t in metrics_rows
)
review_rows = "\n".join(
    f"| {r['shot']} | {r['mean_rgb']} | {r['luminance_p10_p50_p90']} | {r['actors_visible']} | "
    f"{r['set_visible']} | {r['concrete_material_visible']} | {r['sun_shadow_visible']} |"
    for r in rev["shots"]
)

text = f"""# t16 — t13 CORRECTED pass 3: DID NOT MEET — STOP

## Root exception (verbatim)

> {EXCEPTION}
>
> {STOP}

Recorded in `rebuild2/look/evidence/root_exception.json` (SHA-256 `{sha(E / 'root_exception.json')}`). This is the one-time exception: pass 3 of 3 stills and review round 3 (normal cap 2). No fourth pass, no film render, no publish.

## Honest verdict

**DID NOT MEET.** The corrected 720x1280 stills are real generated Blender 5.0 renders from the t10 real PolyFork set, t11 corrected cameras and t12 staging, but the frozen g2 numeric targets are still missed. `measure.py score` exits **2**, `visual_contract.py evaluate` returns **`HOLD`/exit 2**. Per the frozen stop rules: STOP. t7 stays blocked; nothing is published.

## What was corrected

- Invalid pass-2 stills/evidence were preserved intact (not deleted) at `rebuild2/look/invalid_pass02/`: 90 files, manifest `rebuild2/look/invalid_pass02_manifest.json` (SHA-256 `{sha(L / 'invalid_pass02_manifest.json')}`), marked `INVALID / SUPERSEDED` in `rebuild2/look/INVALID_PASS02.md`. Those artifacts are evidence only and were never used as render inputs.
- Corrected pass-3 set: exactly 14 unique PNGs, **720x1280 (9:16)**, at `rebuild2/look/stills_corrected/f_*.png`. The reference video is **1080x1920 (9:16)**. The earlier 1440x1440 claim is false and is not repeated here except as the reason pass 2 was invalidated.
- Inputs are unchanged: `camera/shots2.json` SHA-256 `{sha(R2 / 'camera/shots2.json')}`, `camera/staging2.json` SHA-256 `{sha(R2 / 'camera/staging2.json')}`, `assets/polyfork_manifest.json` SHA-256 `{sha(R2 / 'assets/polyfork_manifest.json')}`. All 14 camera dot(solved, actual) in [{min(s['camera_dot_solved'] for s in stills.values()):.9f}, {max(s['camera_dot_solved'] for s in stills.values()):.9f}], i.e. the t8 180-degree -Z inversion is fixed.
- No frozen file was edited: `visual_budget.json` SHA-256 `{sha(R2 / 'visual_budget.json')}`, frozen contract canonical SHA-256 `{exception_doc['contract_sha256_canonical']}` (raw-file SHA-256 `{sha(R2 / 'visual_contract.json')}` differs only by the trailing newline, as the t12 freeze record documents), `targets_g2.json` SHA-256 `{sha(R2 / 'targets_g2.json')}`, unmodified `rebuild/metrics/measure.py` SHA-256 `{m['measure_sha256']}`, frozen v3 contract SHA-256 `{m['contract_sha256']}`.

## Commands, evidence and exact exit codes

| step | command (bounded) | child exit | seconds | evidence SHA-256 |
|---|---|---:|---:|---|
| freeze verification | `python3 shorts/scripts/visual_contract.py check --contract rebuild2/visual_contract.json` | 0 | {ev('freeze_check_t16.json')['elapsed_seconds']} | `{sha(E / 'freeze_check_t16.json')}` |
| render pass 3, shots 1-7 | `/usr/sbin/blender -b --factory-startup --python rebuild2/look/render_stills.py -- --render-pass 3 --shots 1-7 ... --max-seconds 285` | 0 | {ev('render_pass03_1_7.json')['elapsed_seconds']} | `{sha(E / 'render_pass03_1_7.json')}` |
| render pass 3, shots 8-14 | same, `--shots 8-14` | 0 | {ev('render_pass03_8_14.json')['elapsed_seconds']} | `{sha(E / 'render_pass03_8_14.json')}` |
| review round 3 + contact sheets | `python3 rebuild2/look/review_stills.py` (final run) | 0 | {ev('review_round3_final.json')['elapsed_seconds']} | `{sha(E / 'review_round3_final.json')}` |
| scoring-input size adaptation | `python3 rebuild2/look/prepare_score_inputs.py` | 0 | {ev('prepare_score_inputs.json')['elapsed_seconds']} | `{sha(E / 'prepare_score_inputs.json')}` |
| frozen score | `python3 rebuild2/look/run_measure.py score --contract rebuild/visual_contract.v3.json --manifest rebuild2/look/score_manifest_v3_scaled.json` | 2 (HOLD) | {ev('measure_score_corrected_final.json')['elapsed_seconds']} | `{sha(E / 'measure_score_corrected_final.json')}` |
| frozen evaluate | `python3 shorts/scripts/visual_contract.py evaluate --contract rebuild2/visual_contract.json --metrics rebuild2/look/evidence/evaluate_metrics_corrected.json` | 2 (HOLD) | {ev('contract_evaluate_corrected.json')['elapsed_seconds']} | `{sha(E / 'contract_evaluate_corrected.json')}` |

Every final command completed under the frozen 330 s cap; the longest was {ev('measure_score_corrected_final.json')['elapsed_seconds']} s. `run_measure.py` loads the unmodified frozen `measure.py` bytes and only injects its stale `--contract` display global (same as g1). Report: `rebuild2/look/evidence/measure_report_corrected.json` SHA-256 `{sha(E / 'measure_report_corrected.json')}`; flat metrics: `rebuild2/look/evidence/evaluate_metrics_corrected.json` SHA-256 `{sha(E / 'evaluate_metrics_corrected.json')}`; evaluator result: `rebuild2/look/evidence/contract_evaluate_result_corrected.json` SHA-256 `{sha(E / 'contract_evaluate_result_corrected.json')}`. Scorer failures: {len(m['failures'])}; evaluator failures: {len(res['failures'])}.

Scoring disclosure: the frozen scorer decodes generated images at the reference resolution and cannot accept 720x1280 bytes. The scorer's own unmodified `resize_rgb()` (centre-aligned bilinear) was applied in `prepare_score_inputs.py` to create 1080x1920 scoring-only PNGs under `rebuild2/look/evidence/score_inputs/`. No reference pixel entered the renderer, the review classifier or those surrogates; no copied or extracted reference frame was used as a render input. The v3 contract was supplied to the scorer only to reproduce the frozen 14-mid-frame sample/reference definition; acceptance was evaluated against the NEW `rebuild2/visual_contract.json`. Reference: `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`, SHA-256 `{m['reference']['sha256']}`, {m['reference']['width']}x{m['reference']['height']}. `two_time=1.0` is degenerate (one still per shot reused for the adjacent sample) and is not motion proof.

Non-final failed attempts (retained, not hidden): the first review run exited **1** because it read only the shots 1-7 checkpoint (`rebuild2/look/evidence/review_round3.json`, SHA-256 `{sha(E / 'review_round3.json')}`); the first score attempt exited **3** because 720x1280 bytes do not satisfy the frozen decoder's 1080x1920 byte count (`rebuild2/look/evidence/measure_score_corrected.json`, SHA-256 `{sha(E / 'measure_score_corrected.json')}`). Two evaluator capture attempts stalled under the wrapper before producing evidence; the final bounded capture used `rebuild2/look/capture_eval.py` and returned exit 2 from the evaluator. None of these attempts edited a frozen file or produced an extra still pass.

## Corrected stills and per-shot evidence

| shot | frame | PNG (720x1280) | SHA-256 | camera dot | landmark RMS px | median lum | actors seen | set seen | SSIM | edge | actor IoU |
|---:|---:|---|---|---:|---:|---:|:---:|:---:|---:|---:|---:|
{chr(10).join(rows)}

## Round-3 decoded-pixel vision review

`rebuild2/look/review_round_3.json` (SHA-256 `{sha(L / 'review_round_3.json')}`) contains all 14 per-shot decoded-PNG observations (ffmpeg rawvideo rgb24, ASCII luminance thumbnails, colour counts) — not a claim from filenames. Per-shot sheets `rebuild2/look/sheets_corrected/shot_01.jpg` … `shot_14.jpg` and `rebuild2/look/sheets_corrected/overview.jpg` (15 sheets total) place a generated still beside a reference thumbnail for comparison only.

| shot | mean RGB | lum p10/p50/p90 | actors seen | set seen | concrete | sun/shadow |
|---:|---|---|:---:|:---:|:---:|:---:|
{review_rows}

The review finds most frames very dark (median luminance 13 in 11/14 shots), with clear set/light reads only in shots 4, 8, 13 and 14 and actor-colour reads in only 6/14 shots. This corroborates the SSIM/edge/IoU miss rather than excusing it.

## Measured vs frozen targets

| metric | measured | target | result |
|---|---:|---:|:---:|
{mrows}

Scorer internal verdict `pass=False` with {len(m['failures'])} failures; evaluator `result=HOLD`, `status=HOLD`, `ok=false`, {len(res['failures'])} failures. Per-shot SSIM/edge/IoU thresholds all fail. Chroma and the degenerate two_time value meet their numbers but do not change the verdict.

## Final state

One corrected still pass and one exception review round are complete. No fourth pass, no 1212-frame render, no publish, no threshold/budget/contract/renderer-hash edit. **DID NOT MEET — STOP**; t7 remains blocked.
"""
(L / "VERDICT.md").write_text(text)
print("VERDICT", sha(L / "VERDICT.md"), "exception", sha(E / "root_exception.json"))
