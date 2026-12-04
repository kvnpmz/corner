#!/usr/bin/env python3
"""t21 scoring-only surrogates: frozen measure.resize_rgb on 14 generated stills."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
MEASURE = PROJECT / "rebuild/metrics/measure.py"
STILLS = HERE / "stills"
SURROGATES = HERE / "score_inputs"
TEMPLATE = PROJECT / "rebuild2/look/score_manifest_v3.json"
MANIFEST = HERE / "score_manifest_g3.json"
EVIDENCE = HERE / "evidence/score_input_upscale_g3.json"
FRAME_BY_SHOT = {
    1: 6, 2: 130, 3: 174, 4: 230, 5: 293, 6: 362, 7: 521,
    8: 708, 9: 762, 10: 803, 11: 882, 12: 1013, 13: 1104, 14: 1161,
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def decode_rgb(path: Path, w: int, h: int) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
           "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    raw = subprocess.run(cmd, check=True, capture_output=True, timeout=90).stdout
    if len(raw) != w * h * 3:
        raise RuntimeError(f"decode size {len(raw)} != {w*h*3}: {path}")
    return np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)


def main() -> int:
    spec = importlib.util.spec_from_file_location("frozen_measure_g3", MEASURE)
    measure = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(measure)
    SURROGATES.mkdir(parents=True, exist_ok=True)
    rows = []
    for shot in range(1, 15):
        frame = FRAME_BY_SHOT[shot]
        src = STILLS / f"f_{frame:05d}.png"
        rgb = decode_rgb(src, 720, 1280)
        scaled = measure.resize_rgb(rgb, 1920, 1080)  # frozen function, unmodified file
        if scaled.shape != (1920, 1080, 3):
            raise RuntimeError(f"resize shape {scaled.shape}")
        target = SURROGATES / src.name
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-s", "1080x1920", "-i", "pipe:0",
                        "-frames:v", "1", str(target)],
                       input=scaled.tobytes(), check=True, capture_output=True, timeout=90)
        rows.append({"shot": shot, "frame": frame, "source": str(src),
                     "source_sha256": sha(src), "surrogate": str(target),
                     "surrogate_sha256": sha(target)})
    source = json.loads(TEMPLATE.read_text())["frames"]
    entries = []
    for row in source:
        shot, frame = int(row["shot"]), int(row["frame"])
        entries.append({"shot": shot, "frame": frame,
                        "path": f"score_inputs/f_{FRAME_BY_SHOT[shot]:05d}.png"})
    MANIFEST.write_text(json.dumps({"frames": entries}, indent=2, sort_keys=True) + "\n")
    doc = {
        "purpose": "scoring-only size adaptation; frozen measure.py unmodified",
        "resize": "unmodified rebuild/metrics/measure.py resize_rgb (centre-aligned bilinear)",
        "measure_sha256": sha(MEASURE),
        "source_manifest": str(TEMPLATE.relative_to(PROJECT)),
        "source_manifest_sha256": sha(TEMPLATE),
        "output_manifest": str(MANIFEST.relative_to(PROJECT)),
        "output_manifest_sha256": sha(MANIFEST),
        "generated_stills": 14, "scored_entries": len(entries),
        "surrogate_size": [1080, 1920], "reference_pixels_used": False,
        "render_input_used": False, "files": rows,
    }
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"surrogates": len(rows), "manifest_entries": len(entries),
                      "evidence": str(EVIDENCE.relative_to(PROJECT)),
                      "evidence_sha256": sha(EVIDENCE)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
