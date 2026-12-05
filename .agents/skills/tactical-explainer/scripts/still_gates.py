#!/workspace/venv/bin/python
"""Still gates: the look frames of a film must be legible, not dark, not blank.

Usage: still_gates.py PROJECT

Reads film.json for width/height and the still frames to judge (the same frames `novelty.py` and the
review use), then requires every still to have: size, brightness, contrast, white caption pixels,
blue soldier pixels, red soldier pixels, orange line-of-sight pixels. The thresholds are about
"present and visible", not about any particular set.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    film = json.loads((root / "film.json").read_text())
    frames = [int(f) for f in film["stills"]]
    W, H = int(film.get("width", 1080)), int(film.get("height", 1920))
    stats = {}
    for f in frames:
        p = root / "stills" / f"frame-{f:04d}.png"
        if not p.exists():
            p = root / "stills" / f"frame_{f:04d}.png"
        if not p.exists():
            print(json.dumps({"passed": False, "failed": ["missing_still", str(p)]}, indent=2))
            raise SystemExit(1)
        a = load(p)
        lum = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
        stats[str(f)] = {
            "size": list(Image.open(p).size),
            "mean_luma": round(float(lum.mean()), 4),
            "p01_luma": round(float(np.percentile(lum, 1)), 4),
            "std": round(float(lum.std()), 4),
            "white_caption_px": int(((a[:, :, 0] > 0.85) & (a[:, :, 1] > 0.85) & (a[:, :, 2] > 0.85)).sum()),
            "blue_px": int(((a[:, :, 2] > 0.35) & (a[:, :, 2] > a[:, :, 0] * 1.4) & (a[:, :, 2] > a[:, :, 1] * 1.1)).sum()),
            "red_px": int(((a[:, :, 0] > 0.35) & (a[:, :, 0] > a[:, :, 1] * 1.4) & (a[:, :, 0] > a[:, :, 2] * 1.4)).sum()),
            "orange_line_px": int(((a[:, :, 0] > 0.6) & (a[:, :, 1] > 0.25) & (a[:, :, 1] < 0.65) & (a[:, :, 2] < 0.25)).sum()),
        }
    checks = {
        "stills_present": len(stats) == len(frames) and len(frames) >= 4,
        "sizes_ok": all(s["size"] == [W, H] for s in stats.values()),
        "no_dark_frames": min(s["mean_luma"] for s in stats.values()) >= 0.18,
        "no_blank_frames": min(s["std"] for s in stats.values()) >= 0.03,
        "captions_present": all(s["white_caption_px"] >= 500 for s in stats.values()),
        "blue_soldier_present": all(s["blue_px"] >= 500 for s in stats.values()),
        "red_soldier_present": all(s["red_px"] >= 200 for s in stats.values()),
        "line_of_sight_present": all(s["orange_line_px"] >= 100 for s in stats.values()),
    }
    out = {"passed": all(checks.values()), "checks": checks, "stills": stats}
    (root / "stills" / "gates.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    raise SystemExit(0 if out["passed"] else 1)


if __name__ == "__main__":
    main()
