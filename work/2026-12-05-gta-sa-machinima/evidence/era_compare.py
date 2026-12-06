"""era_compare.py - ERA-1 evidence: the film's shot-1 mid-frame beside the era anchor at
100 %, plus 200 % crops of the head, a hand, the car and a shadow edge.

Both images are normalised to the same width so the comparison is like-for-like at 100 %:
the anchor is 1600x1200 (4:3, from the still project), the film is 720x1280 (9:16).  A
side-by-side at 100 % therefore puts two different crops of the world next to each other,
which is the point: it compares the RENDERING LANGUAGE, not the framing.

usage: python3 evidence/era_compare.py
"""
import os
import numpy as np
from PIL import Image

os.makedirs("era", exist_ok=True)

film = Image.open("out/graded/f0165.png").convert("RGB")     # shot 1, t = 5.47 s
anchor = Image.open("ref/era-anchor.png").convert("RGB")

# 100 % comparison: each at its own size, side by side on a neutral mat, tops aligned
H = max(film.height, anchor.height)
W = film.width + anchor.width + 24
canvas = Image.new("RGB", (W, H), (24, 24, 24))
canvas.paste(anchor, (0, 0))
canvas.paste(film, (anchor.width + 24, 0))
canvas.save("era/compare-100.png")
print(f"wrote era/compare-100.png  {canvas.width}x{canvas.height}"
      f"  (anchor {anchor.width}x{anchor.height} | film {film.width}x{film.height})")

# 200 % crops
crops = {
    "era/crop-head-200.png":   ("out/graded/f0165.png", (96, 396, 216, 516)),
    "era/crop-hand-200.png":   ("out/graded/f0621.png", (300, 830, 420, 950)),
    "era/crop-car-200.png":    ("out/graded/f0621.png", (250, 660, 490, 820)),
    "era/crop-shadow-200.png": ("out/graded/f0165.png", (180, 1080, 400, 1200)),
}
for out, (src, box) in crops.items():
    im = Image.open(src).convert("RGB").crop(box)
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    im.save(out)
    print(f"wrote {out}  {im.width}x{im.height}  (from {src} {box})")


def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


print()
print("## Numeric era comparison at 100 %")
print()
print("| measure | anchor (2004-era render) | this film | what it says |")
print("|---|---|---|---|")
for tag, img in (("anchor", np.asarray(anchor).astype(float)),
                 ("film", np.asarray(film).astype(float))):
    L = lum(img)
    print(f"| {tag} p5/p50/p95 | | ", end="")
    print(f"{np.percentile(L,5):.0f} / {np.percentile(L,50):.0f} / "
          f"{np.percentile(L,95):.0f} | |")
print()
print("| measure | anchor | film | note |")
print("|---|---|---|---|")
for tag, img in (("anchor", np.asarray(anchor).astype(float)),
                 ("film", np.asarray(film).astype(float))):
    g = img.mean(axis=2)
    gx = np.abs(np.diff(g, axis=1)).mean()
    gy = np.abs(np.diff(g, axis=0)).mean()
    print(f"| {tag} mean abs neighbour difference (HF energy) | "
          f"{0.5*(gx+gy):.2f} | | a lower number is a softer, more upscaled image |")
