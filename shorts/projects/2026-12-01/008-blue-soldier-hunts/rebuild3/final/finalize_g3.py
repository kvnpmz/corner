#!/usr/bin/env python3
"""t21 finalize: evaluate frozen contract, 3 sheets, decoded-pixel review, verdict."""
from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ROOT = PROJECT.parents[3]
SCORE = json.loads((HERE / "evidence/measure_score_g3_final_stdout.txt").read_text())
METRICS = SCORE["metrics"]
CONTRACT = json.loads((PROJECT / "rebuild2/visual_contract.json").read_text())
TARGETS = CONTRACT["targets"]
STILLS = HERE / "stills"
REF = Path("/workspace/shorts/ref/fs-ytP2dzZs/analysis/shots")
SHEETS = HERE / "sheets"
FRAME = {1: 6, 2: 130, 3: 174, 4: 230, 5: 293, 6: 362, 7: 521,
         8: 708, 9: 762, 10: 803, 11: 882, 12: 1013, 13: 1104, 14: 1161}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def bounded(cmd: list[str], name: str) -> dict:
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)
    out = HERE / "evidence" / f"{name}_stdout.txt"
    out.write_text(proc.stdout + proc.stderr)
    return {"name": name, "command": cmd, "exit_code": proc.returncode,
            "elapsed_seconds": round(time.monotonic() - t0, 3),
            "stdout": str(out.relative_to(ROOT)), "stdout_sha256": sha(out)}


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                          "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"],
                         check=True, capture_output=True, timeout=90).stdout
    # reference jpgs decode to their native size; read dimensions from ffmpeg probe
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height", "-of",
                            "csv=p=0:s=x", str(path)], check=True, capture_output=True,
                           text=True, timeout=60).stdout.strip()
    w, h = (int(x) for x in probe.split("x")[:2])
    if len(raw) != w * h * 3:
        raise RuntimeError(f"decode mismatch {path}: {len(raw)} vs {w*h*3}")
    return np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)


def stats(rgb: np.ndarray) -> dict:
    lum = rgb.astype(np.float64).mean(axis=2)
    gx = np.abs(np.diff(lum, axis=1)).mean()
    gy = np.abs(np.diff(lum, axis=0)).mean()
    strong = float(0.5 * ((np.abs(np.diff(lum, axis=1)) > 12).mean()
                          + (np.abs(np.diff(lum, axis=0)) > 12).mean()))
    r, g, b = [rgb[:, :, i].astype(np.float64) for i in range(3)]
    actor = float(((b > r * 1.35) & (b > g * 1.1) & (b > 45)).mean())
    warm = float(((r > b * 1.25) & (r > 60)).mean())
    flat = rgb.reshape(-1, 3)
    colors, counts = np.unique(flat, axis=0, return_counts=True)
    top = int(counts.argmax())
    rows, cols = 20, 40
    crop_l = lum[:rows * (lum.shape[0] // rows), :cols * (lum.shape[1] // cols)]
    grid = crop_l.reshape(rows, lum.shape[0] // rows, cols, lum.shape[1] // cols).mean(axis=(1, 3))
    ramp = " .:-=+*#%@"
    ascii_rows = ["".join(ramp[min(9, int(v / 256 * 10))] for v in row) for row in grid]
    return {"size": [int(rgb.shape[1]), int(rgb.shape[0])],
            "mean_rgb": [round(float(x), 2) for x in rgb.mean(axis=(0, 1))],
            "lum_mean": round(float(lum.mean()), 2),
            "lum_p10": round(float(np.percentile(lum, 10)), 2),
            "lum_median": round(float(np.median(lum)), 2),
            "lum_p90": round(float(np.percentile(lum, 90)), 2),
            "edge_mean_abs_gradient": round(float(gx + gy), 3),
            "strong_edge_fraction": round(strong, 5),
            "blue_actor_like_fraction": round(actor, 5),
            "warm_actor_like_fraction": round(warm, 5),
            "modal_rgb": [int(x) for x in colors[top]],
            "modal_fraction": round(float(counts[top] / len(flat)), 5),
            "ascii_luminance_thumbnail_20x40": ascii_rows}


def main() -> int:
    metrics_path = HERE / "evaluate_metrics_g3.json"
    metrics_path.write_text(json.dumps(METRICS, indent=2, sort_keys=True) + "\n")
    evaluate = bounded(["python3", str(ROOT / "shorts/scripts/visual_contract.py"), "evaluate",
                        "--contract", str(PROJECT / "rebuild2/visual_contract.json"),
                        "--metrics", str(metrics_path)], "contract_evaluate_g3")
    eval_stdout = json.loads((HERE / "evidence/contract_evaluate_g3_stdout.txt").read_text())
    SHEETS.mkdir(parents=True, exist_ok=True)
    sheets = []
    overview = SHEETS / "overview_14_generated.jpg"
    cmd = ["montage", *(str(STILLS / f"f_{FRAME[s]:05d}.png") for s in range(1, 15)),
           "-label", "g3 generated final still", "-tile", "4x4", "-geometry", "180x320+5+5",
           "-background", "#181818", "-fill", "white", "-pointsize", "12", str(overview)]
    b = bounded(cmd, "sheet_overview")
    sheets.append({"path": str(overview.relative_to(ROOT)), "sha256": sha(overview),
                   "exit_code": b["exit_code"], "layout": "14 generated stills, 4x4"})
    for group, shots in (("a", range(1, 8)), ("b", range(8, 15))):
        paths = []
        for s in shots:
            gen = STILLS / f"f_{FRAME[s]:05d}.png"
            ref = REF / f"shot_{s:03d}.jpg"
            g = SHEETS / f"g_{s:02d}.png"
            r = SHEETS / f"r_{s:02d}.png"
            bounded(["convert", str(gen), "-resize", "300x534", "-background", "#101010",
                     "-gravity", "center", "-extent", "300x534", str(g)], f"resize_gen_{s:02d}")
            bounded(["convert", str(ref), "-resize", "300x534", "-background", "#101010",
                     "-gravity", "center", "-extent", "300x534", str(r)], f"resize_ref_{s:02d}")
            paths += [str(g), str(r)]
        out = SHEETS / f"compare_{group}.jpg"
        b = bounded(["montage", *paths, "-tile", "2x7", "-geometry", "+5+5",
                     "-background", "#181818", str(out)], f"sheet_compare_{group}")
        sheets.append({"path": str(out.relative_to(ROOT)), "sha256": sha(out),
                       "exit_code": b["exit_code"],
                       "layout": f"generated left / reference right, shots {min(shots)}-{max(shots)}"})

    rows = []
    review_lines = ["# g3 T5 decoded-pixel vision review (one pass, 14 generated stills)", "",
                    "Generated 720x1280 PNGs were decoded with ffmpeg rgb24. Reference thumbnails "
                    "were decoded beside them for comparison only and never used as render inputs.", "",
                    "| shot | gen SHA-256 | lum mean/median/p10/p90 | edge | strong-edge | blue/warm actor-like | modal frac | ref median lum / edge |",
                    "|---:|---|---|---:|---:|---:|---:|---|"]
    for s in range(1, 15):
        p = STILLS / f"f_{FRAME[s]:05d}.png"
        gs = decode(p)
        rs = decode(REF / f"shot_{s:03d}.jpg")
        g, r = stats(gs), stats(rs)
        rec = {
            "shot": s, "frame": FRAME[s], "path": str(p.relative_to(ROOT)), "sha256": sha(p),
            "generated": g, "reference_comparison_only": r,
            "frozen_targets": {
                "ssim_min": TARGETS[f"shot_{s:02d}_ssim_min"],
                "edge_agreement_min": TARGETS[f"shot_{s:02d}_edge_agreement_min"],
                "actor_iou_min": TARGETS[f"shot_{s:02d}_actor_iou_min"],
                "thumbnail_min": TARGETS[f"shot_{s:02d}_thumbnail_min"]},
            "measured": {
                "ssim": METRICS["per_shot_ssim"][str(s)],
                "edge": METRICS["per_shot_edge"][str(s)],
                "actor_iou": METRICS[f"shot_{s:02d}_actor_iou_min"],
                "thumbnail": METRICS[f"shot_{s:02d}_thumbnail_min"]},
        }
        rows.append(rec)
        review_lines.append(
            f"| {s} | `{rec['sha256'][:12]}…` | {g['lum_mean']}/{g['lum_median']}/{g['lum_p10']}/{g['lum_p90']} "
            f"| {g['edge_mean_abs_gradient']} | {g['strong_edge_fraction']} "
            f"| {g['blue_actor_like_fraction']}/{g['warm_actor_like_fraction']} | {g['modal_fraction']} "
            f"| {r['lum_median']} / {r['edge_mean_abs_gradient']} |")
    review_lines += ["", "## ASCII luminance thumbnails (generated, 20x40 ramp ' .:-=+*#%@')", ""]
    for rec in rows:
        review_lines += [f"### shot {rec['shot']} generated", "```text",
                         *rec["generated"]["ascii_luminance_thumbnail_20x40"], "```", ""]
    (HERE / "VISION_REVIEW.md").write_text("\n".join(review_lines))

    jsonl = HERE / "SCORES.jsonl"
    jsonl.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    md = ["# g3 frozen-target scores (one final 14-still pass)", "",
          "Frozen ladder: `rebuild2/visual_contract.json` (canonical SHA 7997a5eb…62a8cd). "
          "Measure exit 2 (HOLD); evaluate exit 2 (HOLD). No threshold edit.", "",
          "| shot | ssim (target) | edge (target) | actor IoU (target) | thumbnail (target) | gen lum median |",
          "|---:|---:|---:|---:|---:|---:|"]
    for rec in rows:
        m, t = rec["measured"], rec["frozen_targets"]
        md.append(f"| {rec['shot']} | {m['ssim']:.6f} ({t['ssim_min']}) | "
                  f"{m['edge']:.6f} ({t['edge_agreement_min']}) | "
                  f"{m['actor_iou']:.6f} ({t['actor_iou_min']}) | "
                  f"{m['thumbnail']:.6f} ({t['thumbnail_min']}) | "
                  f"{rec['generated']['lum_median']} |")
    overall = {k: METRICS[k] for k in ("overall_ssim", "overall_edge", "overall_actor_iou",
                                       "overall_thumbnail", "overall_chroma",
                                       "per_shot_min_ssim", "per_shot_min_edge", "two_time")}
    md += ["", "Overall: " + json.dumps(overall, sort_keys=True), "",
           "Targets: " + json.dumps({k: TARGETS[k] for k in (
               "overall_ssim", "overall_edge", "overall_actor_iou", "overall_thumbnail",
               "overall_chroma", "per_shot_min_ssim", "per_shot_min_edge", "two_time")},
               sort_keys=True), ""]
    (HERE / "SCORES.md").write_text("\n".join(md))

    verdict = ["# g3 T5 VERDICT — DID-NOT-MEET (STOP)", "",
               "Exactly ONE final pass of 14 generated 720x1280 stills was rendered via "
               "`rebuild3/scene/render_g3.py` in two resumable chunks of the SAME checkpoint "
               "(shots 1-7, 8-14; wrapper repaired before the first successful still; failed "
               "starts produced zero PNGs). No second pass, no extra diagnostic, no full-film "
               "render, no publish, no frozen-file edit.", "",
               "Frozen targets are unchanged. Overall SSIM improved from g2 0.2582919190879844 "
               f"to {METRICS['overall_ssim']} (target 0.55), but overall edge agreement remains "
               f"{METRICS['overall_edge']} (target 0.8), actor IoU {METRICS['overall_actor_iou']} "
               f"(target 0.45) and per-shot minimum SSIM {METRICS['per_shot_min_ssim']} "
               "(target 0.45). Evaluate status: " + eval_stdout.get("status", "?") + ".", "",
               "## Evidence", "",
               f"- measure.py score (unmodified via run_measure.py) exit {SCORE.get('exit_code')}, "
               "stdout SHA-256 " + sha(HERE / "evidence/measure_score_g3_final_stdout.txt") + ".",
               f"- visual_contract.py evaluate exit {evaluate['exit_code']}, stdout SHA-256 "
               + sha(HERE / "evidence/contract_evaluate_g3_stdout.txt") + ".",
               f"- evaluate failures: {len(eval_stdout.get('failures', []))}.",
               f"- contract canonical SHA-256: {eval_stdout.get('contract_sha256')}.",
               f"- measure.py SHA-256: {SCORE.get('measure_sha256')}.",
               "- budget raw SHA-256 f509f475…6a79 verified unchanged before first still.",
               "- gate: 14/14 pass; contract check exit 0; see "
               "`rebuild3/final/evidence/pre_still_verification_t21.json`.", "",
               "## Outputs", "", "- `rebuild3/final/stills/` — 14 PNGs with SHA-256 in `SCORES.jsonl`.",
               "- `rebuild3/final/score_inputs/` — 14 scoring-only 1080x1920 surrogates "
               "(unmodified frozen `measure.resize_rgb`).",
               "- `rebuild3/final/SCORES.jsonl`, `SCORES.md`, `VISION_REVIEW.md`.",
               "- contact sheets (3): " + ", ".join(f"`{x['path']}`" for x in sheets) + ".", "",
               "Stop rule: targets still fail, so STOP. No fourth diagnostic, no extra final pass, "
               "no 1212-frame render, no publish.", ""]
    (HERE / "VERDICT.md").write_text("\n".join(verdict))
    summary = {"measure_exit_code": SCORE.get("exit_code"),
               "evaluate_exit_code": evaluate["exit_code"],
               "evaluate_status": eval_stdout.get("status"),
               "overall": overall, "stills": len(rows), "sheets": sheets,
               "verdict": "DID-NOT-MEET"}
    (HERE / "evidence/FINAL_SUMMARY.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
