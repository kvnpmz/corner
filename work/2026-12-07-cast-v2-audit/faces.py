"""faces.py - sample faces from the ps2_refstyle frame corpus, cropped around the head.

The corpus is 209 stills from four videos. Rather than guess which ones contain a face, this
scans each frame for a skin-coloured blob of head-ish size with dark hair directly above it, and
exports the 24 strongest hits as a contact sheet. Contact sheet, not a verdict - it is there so
a human can pick the faces that are worth matching.
"""
import glob
import os

import numpy as np
from PIL import Image

FR = "/workspace/work/2026-12-05-ps2-style/frames"
OUT = "/workspace/work/2026-12-07-cast-v2-audit"


def score(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = 480 / float(w)
    small = np.asarray(im.resize((480, int(h * s)), Image.LANCZOS)).astype(np.float32)
    r, g, b = small[..., 0], small[..., 1], small[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    skin = (r > g) & (g > b) & (r - b > 22) & (lum > 45) & (lum < 225)
    if skin.mean() < 0.004 or skin.mean() > 0.25:
        return None
    # row bands: a face has a dark band (hair) 0.4-1.2 head heights above a skin band
    dark = lum < 60
    rows = skin.sum(axis=1)
    best = None
    for y in range(int(0.30 * small.shape[0]), small.shape[0] - 12):
        if rows[y] >= 8 and rows[y] <= 0.30 * 480:
            xs = np.nonzero(skin[y])[0]
            if len(xs) < 8:
                continue
            wid = xs.max() - xs.min()
            if wid < 12 or wid > 0.35 * 480:
                continue
            # hair above: dark pixels in the band just above
            y0 = max(0, y - 22)
            hair = dark[y0:y, xs.min():xs.max() + 1].sum()
            sc = wid * (1.0 + min(1.0, hair / 40.0))
            if best is None or sc > best[0]:
                best = (sc, xs.min(), xs.max(), y)
    return best, small.shape


def main():
    files = sorted(glob.glob(os.path.join(FR, "*.png")))
    hits = []
    for p in files:
        try:
            r = score(p)
        except Exception:
            continue
        if not r:
            continue
        best, shape = r
        if not best:
            continue
        hits.append((best[0], p, best, shape))
    hits.sort(key=lambda t: -t[0])
    print("%d candidate frames" % len(hits))
    tiles = []
    for sc, p, (_, x0, x1, y), shape in hits[:24]:
        im = Image.open(p).convert("RGB")
        W, H = im.size
        k = W / 480.0
        cx = int((x0 + x1) / 2 * k)
        cy = int(y * k)
        hw = int(max(60, (x1 - x0) * 0.85 * k))
        hh = int(hw * 1.35)
        box = (max(0, cx - hw), max(0, cy - hh // 2), min(W, cx + hw), min(H, cy + hh // 2))
        if box[2] - box[0] < 40 or box[3] - box[1] < 40:
            continue
        t = im.crop(box)
        t = t.resize((180, int(180 * t.height / t.width)), Image.LANCZOS)
        tiles.append((os.path.basename(p), t))
    cols = 6
    tw, th = 190, 260
    rows = (len(tiles) + cols - 1) // cols
    out = Image.new("RGB", (cols * tw, rows * th), (22, 22, 24))
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    for i, (nm, t) in enumerate(tiles):
        cx, cy = (i % cols) * tw + 5, (i // cols) * th + 16
        out.paste(t, (cx, cy))
        d.text((cx, cy - 12), nm.replace("ps2_refstyle", "").replace(".png", ""), fill=(255, 255, 0))
    out.save(os.path.join(OUT, "faces_sheet.png"))
    print("saved", out.size, "with", len(tiles), "faces")


if __name__ == "__main__":
    main()
