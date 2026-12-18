"""gate.py's per-frame sat/p50/flat on one still: python3 evidence/frame_metrics.py PNG..."""
import os, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import metrics
for p in sys.argv[1:]:
    rgb = np.asarray(Image.open(p).convert("RGB").resize((720, 1280), Image.LANCZOS))
    g = rgb @ np.array([0.299, 0.587, 0.114], np.float32) / 255.0
    mx = rgb.max(axis=2).astype(np.float32) / 255.0
    mn = rgb.min(axis=2).astype(np.float32) / 255.0
    sat = float(np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0).mean())
    im960 = np.asarray(Image.fromarray(rgb).resize((960, 1707), Image.LANCZOS))
    flat = metrics.flat_fraction(im960 @ np.array([0.299, 0.587, 0.114], np.float32) / 255.0)
    print("%s sat %.3f p50 %.1f flat %.3f" % (p, sat, np.percentile(g, 50) * 255, flat))
