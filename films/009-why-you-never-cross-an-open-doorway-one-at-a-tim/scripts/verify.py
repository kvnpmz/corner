#!/usr/bin/env python3
"""Verify the delivered final.mp4: ffprobe, numeric frames, raea check.

Usage: python3 scripts/verify.py .
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

RAEA = os.environ.get("RAEA", "/workspace/tools/raea-dist/raea/bin/raea")
PY = "/workspace/venv/bin/python"


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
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
    if p.returncode != 0:
        failures.append("ffprobe failed")
        probe = {}
    else:
        probe = json.loads(p.stdout)
    streams = probe.get("streams", [])
    v = next((s for s in streams if s.get("codec_name") == "h264"), {})
    a = next((s for s in streams if s.get("codec_name") == "aac"), {})
    if (v.get("width"), v.get("height")) != (1080, 1920):
        failures.append(f"video size {v.get('width')}x{v.get('height')}")
    if str(v.get("nb_read_frames")) != "1170":
        failures.append(f"video frames {v.get('nb_read_frames')}")
    try:
        if abs(float(probe.get("format", {}).get("duration", 0)) - 39.0) > 0.001:
            failures.append("duration is not 39.000 s")
    except Exception:
        failures.append("duration unreadable")
    if not a:
        failures.append("no AAC audio stream")

    p = run([PY, "scripts/numeric_check.py"], root)
    if p.returncode != 0:
        failures.append("numeric_check failed")
    (frames / "numeric_stdout.json").write_text(p.stdout + p.stderr)

    p = run([RAEA, "check", "final.mp4", "-o", "frames/check.json"], root)
    if p.returncode != 0:
        failures.append("raea check failed")
    check = {}
    cp = frames / "check.json"
    if cp.exists():
        check = json.loads(cp.read_text())
        if check.get("findings"):
            failures.append(f"raea findings: {check['findings']}")

    print(f"video {v.get('codec_name')} {v.get('width')}x{v.get('height')} {v.get('nb_read_frames')} frames")
    print(f"audio {a.get('codec_name')} {a.get('sample_rate', '')} Hz")
    print(f"duration {probe.get('format', {}).get('duration', '?')} s  size {probe.get('format', {}).get('size', '?')} bytes")
    print(f"raea check: {len(check.get('findings', []))} findings")
    if failures:
        for f in failures:
            print(f"FAIL {f}")
        raise SystemExit(1)
    print("PASS")


if __name__ == "__main__":
    main()
