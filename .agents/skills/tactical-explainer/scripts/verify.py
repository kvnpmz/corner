#!/usr/bin/env python3
"""Verify the delivered final.mp4 against the film's own declared shape.

Usage: verify.py PROJECT

Checks: the container's size, fps, duration and frame count match film.json; the decode is clean
(numeric_check.py); the film's own stills pass the look gates; `raea check` reports 0 findings (when a
render manifest is present it is passed through, so the check measures the render it came from).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

RAEA = os.environ.get("RAEA", "/workspace/tools/raea-dist/raea/bin/raea")
PY = "/workspace/venv/bin/python"
HERE = Path(__file__).resolve().parent


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    film = json.loads((root / "film.json").read_text())
    W, H = int(film.get("width", 1080)), int(film.get("height", 1920))
    FPS = int(film.get("fps", 30))
    DUR = float(film["duration"])
    N = int(round(DUR * FPS))
    final = root / "final.mp4"
    if not final.exists():
        raise SystemExit("verify: missing final.mp4")
    frames = root / "frames"
    frames.mkdir(exist_ok=True)
    failures: list[str] = []

    p = run(["ffprobe", "-v", "error", "-count_frames",
             "-show_entries", "format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_read_frames",
             "-of", "json", str(final)], root)
    (frames / "ffprobe_final.json").write_text(p.stdout)
    probe = json.loads(p.stdout) if p.returncode == 0 else {}
    if p.returncode != 0:
        failures.append("ffprobe failed")
    streams = probe.get("streams", [])
    v = next((s for s in streams if s.get("codec_name") == "h264"), {})
    a = next((s for s in streams if s.get("codec_name") == "aac"), {})
    if (v.get("width"), v.get("height")) != (W, H):
        failures.append(f"video size {v.get('width')}x{v.get('height')}, declared {W}x{H}")
    if str(v.get("nb_read_frames")) != str(N):
        failures.append(f"video frames {v.get('nb_read_frames')}, declared {N}")
    num, den = (v.get("r_frame_rate") or "0/1").split("/")
    got_fps = float(num) / float(den or 1)
    if abs(got_fps - FPS) > 0.01:
        failures.append(f"fps {got_fps}, declared {FPS}")
    try:
        if abs(float(probe.get("format", {}).get("duration", 0)) - DUR) > 0.001:
            failures.append(f"duration {probe.get('format', {}).get('duration')}, declared {DUR:.3f}")
    except Exception:
        failures.append("duration unreadable")
    if not a:
        failures.append("no AAC audio stream")

    p = run([PY, str(HERE / "numeric_check.py"), str(root)], root)
    (frames / "numeric_stdout.json").write_text(p.stdout + p.stderr)
    if p.returncode != 0:
        failures.append("numeric_check failed")

    p = run([PY, str(HERE / "still_gates.py"), str(root)], root)
    (frames / "still_stdout.json").write_text(p.stdout + p.stderr)
    if p.returncode != 0:
        failures.append("still_gates failed")

    manifest = root / "render.json"
    cmd = [RAEA, "check", "final.mp4", "-o", "frames/check.json"]
    if manifest.exists():
        cmd += ["--manifest", "render.json"]
    p = run(cmd, root)
    check = {}
    cp = frames / "check.json"
    if cp.exists():
        check = json.loads(cp.read_text())
    findings = check.get("findings") or []
    if p.returncode != 0 and not findings:
        failures.append("raea check failed")
    if findings:
        failures.append(f"raea findings: {findings}")

    print(f"video {v.get('codec_name')} {v.get('width')}x{v.get('height')} {v.get('nb_read_frames')} frames at {got_fps:g} fps")
    print(f"audio {a.get('codec_name')} {a.get('sample_rate', '')} Hz")
    print(f"duration {probe.get('format', {}).get('duration', '?')} s  size {probe.get('format', {}).get('size', '?')} bytes")
    print(f"raea check: {len(findings)} findings")
    if failures:
        for f in failures:
            print(f"FAIL {f}")
        raise SystemExit(1)
    print("PASS")


if __name__ == "__main__":
    main()
