#!/usr/bin/env python3
"""Fail-loud preflight for a tactical-explainer project.

Usage: python3 scripts/preflight.py .
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

TOTAL_SECONDS = 39.0


def fail(msg: str) -> None:
    raise SystemExit(f"preflight: FAIL — {msg}")


def dur(path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip())


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ep_path = root / "episode.json"
    if not ep_path.exists():
        fail("missing episode.json")
    ep = json.loads(ep_path.read_text())
    script = [str(s).strip() for s in ep.get("script", [])]
    caps = ep.get("captions", [])
    speech = ep.get("speech", [])
    if len(script) != 6:
        fail("script must have exactly 6 lines")
    if any("TODO" in s or not s for s in script):
        fail("script still has TODO/empty lines")
    words = sum(len(s.split()) for s in script)
    if not 80 <= words <= 95:
        fail(f"script is {words} words; keep it 80–95 for six 6.5 s beats")
    if len(caps) != 6 or any(not isinstance(c, list) or not c for c in caps):
        fail("captions must be six non-empty arrays")
    if any("TODO" in t for c in caps for t in c):
        fail("captions still contain TODO")
    for i, c in enumerate(caps, 1):
        if not 4 <= len(c) <= 6:
            fail(f"beat {i} has {len(c)} fragments; use 4–6")
    if len(speech) != 6 or any(len(x) != 2 for x in speech):
        fail("speech windows missing; run build_audio.py")
    v = ep.get("variant") or {}
    if str(v.get("camera", "A")) not in ("A", "B", "C"):
        fail("variant.camera must be A, B or C")
    if not 1.2 <= float(v.get("gridSpacing", 1.5)) <= 2.2:
        fail("variant.gridSpacing must be 1.2–2.2")

    required = [
        root / "src" / "episode.ts",
        root / "src" / "shots.ts",
        root / "edit.tsx",
        root / "media" / "blue-soldier.glb",
        root / "media" / "rifle.glb",
        root / "media" / "shot.wav",
        root / "audio" / "master.wav",
        root / "scripts" / "still_gates.py",
        root / "scripts" / "numeric_check.py",
    ]
    for p in required:
        if not p.exists():
            fail(f"missing {p}")
    got = dur(root / "audio" / "master.wav")
    if abs(got - TOTAL_SECONDS) > 0.001:
        fail(f"master.wav is {got:.6f}s, expected {TOTAL_SECONDS:.6f}s")

    print(f"PASS  {ep.get('id', root.name)}  {len(script)} lines / {words} words / {sum(len(c) for c in caps)} caption fragments")
    print(f"audio {got:.6f}s  project {root}")


if __name__ == "__main__":
    main()
