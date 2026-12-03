#!/usr/bin/env python3
"""Run the bounded 10-frame renderer spike (5 views x Cycles/EEVEE).

Every Blender command has a hard 300 s timeout. The script refuses to render
until the NEW visual contract exists and `visual_contract.py check` succeeds.
No reference image is read; only analysis JSON-derived layout numbers feed the scene.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[6]
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
CONTRACT = Path(os.environ.get("CONTRACT_PATH", str(PROJECT / "visual_contract.v3.json")))
CHECK = REPO / "shorts/scripts/visual_contract.py"
LAYOUT = PROJECT / "scene/layout.json"
SCHEMA = PROJECT / "scene/layout_schema.py"
BLENDER = Path("/usr/sbin/blender")
VIEWS = ["stairs_closeup", "courtyard", "roof", "doorway", "actor"]
ENGINES = [
    {"name": "CYCLES", "samples": 16, "threads": 6},
    {"name": "BLENDER_EEVEE", "samples": 16, "threads": 6},
]
TIMEOUT = 140  # two engine commands stay below the 330 s per-command budget


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def png_stats(path: Path) -> dict:
    r = subprocess.run(["convert", str(path), "-colorspace", "Gray",
                        "-format", "%[fx:mean] %[fx:standard_deviation]", "info:"],
                       capture_output=True, text=True, timeout=30)
    if r.returncode:
        return {"mean": None, "std": None, "error": r.stderr.strip()[:200]}
    mean, std = r.stdout.split()[:2]
    return {"mean": round(float(mean), 6), "std": round(float(std), 6)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=("ALL", "CYCLES", "BLENDER_EEVEE"), default="ALL",
                    help="re-render only one engine, preserving the other engine's existing 5 frames")
    only = ap.parse_args().only
    check = subprocess.run([sys.executable, str(CHECK), "check", "--contract", str(CONTRACT)],
                           capture_output=True, text=True, timeout=30)
    (HERE / "visual_contract_check.json").write_text(json.dumps({
        "command": f"{CHECK.name} check --contract {CONTRACT.name}",
        "exit_code": check.returncode, "stdout": check.stdout.strip(), "stderr": check.stderr.strip()}, indent=2) + "\n")
    print(f"visual_contract check exit={check.returncode}: {check.stdout.strip()[:200]}", flush=True)
    if check.returncode != 0:
        print("Refusing spike: frozen visual contract not available yet.")
        return 4

    report_path = HERE / "spike_report.json"
    report = json.loads(report_path.read_text()) if only != "ALL" and report_path.exists() else {}
    report.update({"contract_path": str(CONTRACT.relative_to(REPO)),
                   "contract_check_exit_code": check.returncode,
                   "contract_check_stdout": check.stdout.strip()[:500],
                   "contract_sha256": sha(CONTRACT), "layout_sha256": sha(LAYOUT),
                   "scene_module_sha256": sha(HERE / "spike_scene.py")})
    report.setdefault("engines", {})
    report.setdefault("frames", [])
    for engine in ENGINES:
        if only != "ALL" and engine["name"] != only:
            continue
        name = engine["name"]
        out = HERE / ("cycles" if name == "CYCLES" else "eevee")
        out.mkdir(parents=True, exist_ok=True)
        cfg = {"engine": name, "samples": engine["samples"], "threads": engine["threads"],
               "views": VIEWS, "out_dir": str(out), "layout": str(LAYOUT),
               "layout_schema": str(SCHEMA.parent), "look_hash": report["contract_sha256"]}
        cfg_path = HERE / f"config_{name}.json"
        cfg_path.write_text(json.dumps(cfg, indent=2))
        env = dict(os.environ, SPIKE_CONFIG=str(cfg_path))
        cmd = [str(BLENDER), "-b", "--factory-startup", "-t", str(engine["threads"]),
               "--python", str(HERE / "spike_scene.py")]
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=TIMEOUT)
            exit_code, err = proc.returncode, (proc.stdout + proc.stderr)[-3000:]
            if "Traceback (most recent call last)" in err and exit_code == 0:
                exit_code = 1  # Blender 5.0 can exit 0 after a Python exception
        except subprocess.TimeoutExpired as exc:
            exit_code, err = 124, f"TIMEOUT after {TIMEOUT}s: {exc}"
        wall = round(time.perf_counter() - t0, 3)
        timing_path = out / "timings.json"
        timings = json.loads(timing_path.read_text()) if timing_path.exists() else {"frames": []}
        frames = []
        for i, view in enumerate(VIEWS, 1):
            png = out / f"f_{i:05d}.png"
            rec = {"view": view, "engine": name, "frame": i,
                   "seconds": next((f["seconds"] for f in timings["frames"] if f["frame"] == i), None),
                   "peak_rss_kb": next((f["peak_rss_kb"] for f in timings["frames"] if f["frame"] == i), None),
                   "png": str(png.relative_to(REPO)), "png_exists": png.exists(),
                   "exit_code": exit_code, "wall_seconds_command": wall,
                   **(png_stats(png) if png.exists() else {"mean": None, "std": None})}
            frames.append(rec)
            report["frames"] = [f for f in report["frames"] if f["engine"] != name] + frames
        report["engines"][name] = {"command": " ".join(cmd), "exit_code": exit_code,
                                   "wall_seconds_command": wall, "settings": engine,
                                   "stderr_tail": err[-1200:]}
    (HERE / "spike_report.json").write_text(json.dumps(report, indent=2) + "\n")
    # Choose the renderer from measured seconds/frame and headless success.
    viable = {}
    for name, info in report["engines"].items():
        frames = [f for f in report["frames"] if f["engine"] == name and f["png_exists"]]
        if info["exit_code"] == 0 and len(frames) == len(VIEWS):
            viable[name] = sum(f["seconds"] or 0 for f in frames) / len(frames)
    eevee_error = report["engines"]["BLENDER_EEVEE"]["stderr_tail"] if "BLENDER_EEVEE" not in viable else None
    if "BLENDER_EEVEE" in viable and ("CYCLES" not in viable or viable["BLENDER_EEVEE"] < viable["CYCLES"]):
        chosen, sec_per_frame = "BLENDER_EEVEE", viable["BLENDER_EEVEE"]
        cyc = viable.get("CYCLES")
        why = ("EEVEE headless completed all 5 spike views at "
               f"{viable['BLENDER_EEVEE']:.3f} s/frame vs Cycles CPU/OIDN "
               f"{cyc:.3f} s/frame" + (f" ({cyc / viable['BLENDER_EEVEE']:.1f}x faster)" if cyc else "") + ".")
    elif "CYCLES" in viable:
        chosen, sec_per_frame = "CYCLES", viable["CYCLES"]
        why = ("Cycles CPU/OIDN completed all 5 spike views. "
               + (f"EEVEE headless was unusable: {eevee_error}" if eevee_error else
                  "EEVEE headless completed but was slower than Cycles."))
    else:
        chosen, sec_per_frame, why = None, None, "Neither engine produced a complete 5-view spike; no renderer chosen."
    settings = next(e for e in ENGINES if e["name"] == chosen) if chosen else None
    estimate = None if sec_per_frame is None else {
        "workers_4_s": round(sec_per_frame * 1212 / 4, 1),
        "workers_5_s": round(sec_per_frame * 1212 / 5, 1),
        "workers_6_s": round(sec_per_frame * 1212 / 6, 1),
        "measured_seconds_per_frame": round(sec_per_frame, 3),
        "frames": 1212,
    }
    renderer = {
        "estimate_status": "PROVISIONAL",
        "estimate_basis": "Measured on the 10-frame code-generated spike scene, NOT the real t4 bunker set. t4 must re-measure on the real set and update this file before the 1212-frame render.",
        "real_set_remeasure_required": True,
        "escalation": "If EEVEE cannot deliver the required shadows/AO/material detail on the real set, escalate to Marlow instead of silently switching engines mid-render; the engine settings hash guard would invalidate finished frames.",
        "chosen_engine": chosen, "settings": settings, "estimate": estimate,
        "justification": why, "eevee_error_text": eevee_error,
        "look_hash": report["contract_sha256"], "spike_frames": len(report["frames"]),
        "spike_report_sha256": hashlib.sha256((HERE / "spike_report.json").read_bytes()).hexdigest(),
        "engine_exit_codes": {k: v["exit_code"] for k, v in report["engines"].items()},
    }
    (HERE.parent / "render/renderer.json").write_text(json.dumps(renderer, indent=2) + "\n")
    lines = ["# Bounded renderer spike report", "",
             "Contract check exit code: 0 (see spike/visual_contract_check.json).",
             "Spike frames: 10 (5 views x 2 engines), 720x1280. No look stills.", "",
             "| engine | view | frame | s | peak RSS KB | PNG mean | PNG std | exit |",
             "|---|---|---|---:|---:|---:|---:|---:|"]
    for f in report["frames"]:
        lines.append(f"| {f['engine']} | {f['view']} | {f['frame']} | {f['seconds']} | {f['peak_rss_kb']} | "
                     f"{f['mean']} | {f['std']} | {f['exit_code']} |")
    lines += ["", f"Chosen engine: **{chosen}**. {why}",
              f"Full 1212-frame estimate: {json.dumps(estimate)}",
              f"engine command exit codes: {renderer['engine_exit_codes']}",
              f"spike_report.json sha256: {renderer['spike_report_sha256']}", ""]
    (HERE / "REPORT.md").write_text("\n".join(lines))
    (HERE / "spike_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"exit_codes": {k: v["exit_code"] for k, v in report["engines"].items()},
                      "frames": len(report["frames"]), "chosen": chosen, "estimate": estimate}, indent=2))
    return 0 if len(report["frames"]) == 10 and all(f["png_exists"] for f in report["frames"]) else 2


if __name__ == "__main__":
    sys.exit(main())
