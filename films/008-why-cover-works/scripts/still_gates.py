#!/workspace/venv/bin/python
"""Still gates for six look frames of the tactical explainer."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
STILLS = ROOT / "stills"
FRAMES = [98, 292, 488, 683, 877, 1072]
W, H = 1080, 1920

def load(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255.0
    return a

def main():
    stats = {}
    for f in FRAMES:
        p = STILLS / f"frame-{f:04d}.png"
        if not p.exists():
            p = STILLS / f"frame_{f:04d}.png"
        if not p.exists():
            print(json.dumps({"passed": False, "failed": ["missing_stills", str(p)]}, indent=2))
            raise SystemExit(1)
        a = load(p)
        lum = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
        stats[str(f)] = {
            "size": list(Image.open(p).size),
            "mean_luma": float(lum.mean()),
            "p01_luma": float(np.percentile(lum, 1)),
            "std": float(lum.std()),
            "white_caption_px": int(((a[:, :, 0] > 0.85) & (a[:, :, 1] > 0.85) & (a[:, :, 2] > 0.85)).sum()),
            "blue_px": int(((a[:, :, 2] > 0.35) & (a[:, :, 2] > a[:, :, 0] * 1.4) & (a[:, :, 2] > a[:, :, 1] * 1.1)).sum()),
            "red_px": int(((a[:, :, 0] > 0.35) & (a[:, :, 0] > a[:, :, 1] * 1.4) & (a[:, :, 0] > a[:, :, 2] * 1.4)).sum()),
            "orange_line_px": int(((a[:, :, 0] > 0.6) & (a[:, :, 1] > 0.25) & (a[:, :, 1] < 0.65) & (a[:, :, 2] < 0.25)).sum()),
        }
    checks = {
        "six_stills_present": len(stats) == 6,
        "sizes_1080x1920": all(s["size"] == [W, H] for s in stats.values()),
        "no_dark_frames": min(s["mean_luma"] for s in stats.values()) >= 0.18,
        "no_blank_frames": min(s["std"] for s in stats.values()) >= 0.03,
        "captions_present": all(s["white_caption_px"] >= 500 for s in stats.values()),
        "blue_soldier_present": all(s["blue_px"] >= 500 for s in stats.values()),
        "red_soldier_present": all(s["red_px"] >= 200 for s in stats.values()),
        "line_of_sight_present": all(s["orange_line_px"] >= 100 for s in stats.values()),
    }
    out = {"passed": all(checks.values()), "checks": checks, "stills": stats}
    (STILLS / "gates.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    raise SystemExit(0 if out["passed"] else 1)

if __name__ == "__main__":
    main()
