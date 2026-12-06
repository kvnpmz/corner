"""region_report.py - the acceptance measurements for one rendered frame: percentiles,
the road ladder, and every named region's hex, luminance and R-vs-B.

usage: python3 evidence/region_report.py FRAME.png LABEL
"""
import sys
import numpy as np
from PIL import Image

# screen points that are unambiguous in every shot of this film
REGIONS = [
    ("road mid",        300, 620,   "roada"),
    ("road near",       300, 870,   "roada"),
    ("road far",        330, 530,   "roada"),
    ("pavement left",   150, 700,   "pave"),
    ("lit facade L",    100, 560,   "facade"),
    ("right facade",    470, 780,   "facade"),
    ("sky top",         270,  20,   "sky"),
    ("sky horizon",     270, 470,   "sky"),
]

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
label = sys.argv[2] if len(sys.argv) > 2 else ""
H, W = img.shape[:2]
L = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
p5, p50, p95 = np.percentile(L, [5, 50, 95])
print(f"{label}  {W}x{H}")
print(f"  p5 {p5:.0f}  p50 {p50:.0f}  p95 {p95:.0f}   (need p50 85-115, p95 165-200)")
print(f"  road band y480-600 mean {L[480:600, :].mean():.0f}")
print("  region                hex       L    R-B")
worst = None
for name, x, y, kind in REGIONS:
    c = img[y - 6:y + 7, x - 6:x + 7].reshape(-1, 3).mean(0)
    l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    rb = c[0] - c[2]
    flag = ""
    if kind != "sky" and rb < 0:
        flag = "   <- BLUER THAN GREY"
        worst = (name, rb)
    print(f"  {name:20s} #{int(c[0]):02X}{int(c[1]):02X}{int(c[2]):02X}  {l:5.0f}  {rb:+6.0f}{flag}")
# sky fraction: pixels that are exactly one of the five band colours (+-2)
bands = ["#6E8CB2", "#A78FA2", "#D9A08A", "#EFB98D", "#F3C89E"]
tot = 0
for b in bands:
    c = np.array([int(b[i:i + 2], 16) for i in (1, 3, 5)], float)
    tot += (np.abs(img - c).max(axis=2) <= 3).sum()
print(f"  sky-band pixels: {tot} = {100*tot/(W*H):.1f}% of frame")
if worst:
    print(f"  WORST: {worst[0]} has R-B = {worst[1]:+.0f}")
