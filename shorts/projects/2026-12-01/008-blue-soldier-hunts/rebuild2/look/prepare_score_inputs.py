#!/usr/bin/env python3
"""Create scoring-only 1080x1920 PNGs from the corrected 720x1280 stills.

The frozen measure.py decode_image() demands exactly reference-sized RGB bytes
(1080x1920), so its own unmodified resize_rgb() is applied here to each generated
still. These surrogate PNGs are SCORING INPUTS ONLY: no reference pixels are read,
and neither the renderer nor the vision review consumes them.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np

LOOK = Path(__file__).resolve().parent
PROJECT = LOOK.parent.parent
MEASURE = PROJECT / "rebuild/metrics/measure.py"
MANIFEST = LOOK / "score_manifest_v3.json"
OUT_DIR = LOOK / "evidence/score_inputs"
OUT_MANIFEST = LOOK / "score_manifest_v3_scaled.json"
EVIDENCE = LOOK / "evidence/score_input_upscale.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    spec = importlib.util.spec_from_file_location("frozen_measure_resize", MEASURE)
    measure = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(measure)
    src = json.loads(MANIFEST.read_text())
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    mapping: dict[Path, Path] = {}
    rows = []
    for src_name in sorted({entry["path"] for entry in src["frames"]}):
        source = (LOOK / src_name).resolve()
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-nostdin", "-i", str(source),
             "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"],
            check=True, capture_output=True, timeout=60,
        ).stdout
        if len(raw) != 720 * 1280 * 3:
            raise RuntimeError(f"expected 720x1280 RGB for {source}, got {len(raw)} bytes")
        rgb = np.frombuffer(raw, dtype=np.uint8).reshape(1280, 720, 3)
        scaled = measure.resize_rgb(rgb, 1920, 1080)  # frozen function, unmodified file
        target = OUT_DIR / source.name
        subprocess.run(
            ["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", "1080x1920", "-i", "pipe:0",
             "-frames:v", "1", str(target)],
            input=scaled.tobytes(), check=True, capture_output=True, timeout=60,
        )
        mapping[source] = target
        rows.append({"source": str(source), "source_sha256": sha(source),
                     "scoring_surrogate": str(target), "surrogate_sha256": sha(target)})
    entries = [{"shot": int(e["shot"]), "frame": int(e["frame"]),
                "path": str(mapping[(LOOK / e["path"]).resolve()].relative_to(LOOK))}
               for e in src["frames"]]
    OUT_MANIFEST.write_text(json.dumps({"frames": entries}, indent=2, sort_keys=True) + "\n")
    doc = {
        "purpose": "scoring-only size adaptation; frozen measure.py unchanged",
        "generated_stills": "720x1280 from Blender pass 3",
        "scoring_surrogate_size": [1080, 1920],
        "resize": "unmodified rebuild/metrics/measure.py resize_rgb (centre-aligned bilinear, rint/clip)",
        "measure_sha256": sha(MEASURE),
        "source_manifest": str(MANIFEST), "source_manifest_sha256": sha(MANIFEST),
        "output_manifest": str(OUT_MANIFEST), "output_manifest_sha256": sha(OUT_MANIFEST),
        "reference_pixels_used": False, "render_input_used": False,
        "files": rows,
    }
    EVIDENCE.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"scored_entries": len(entries), "surrogates": len(rows),
                      "evidence": str(EVIDENCE), "sha256": sha(EVIDENCE)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
