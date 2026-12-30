"""_diag2.py - why each failing gate fails, on the delivered master frames.

Prints, for a frame: the sky-mask share of every 5 % row band; the lowest row that is still
sky-like in the central third; the five sky-only slice luminances of the top 40 %; the sky-only
colour of the top quarter; and the darkest-object bbox the subject gate uses.
"""
import sys

import numpy as np
from PIL import Image

W = 960


def load(p, w=W):
    im = Image.open(p).convert("RGB")
    h = max(1, round(im.height * w / im.width))
    im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


def grey(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


def sky_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = grey(rgb)
    return (b > r + 0.02) & (lum > 0.35)


def report(p):
    rgb = load(p)
    g = grey(rgb)
    m = sky_mask(rgb)
    h, w = g.shape
    print("\n==", p.split("/")[-1], rgb.shape)
    print("  row band   sky%   lum(mean)  lum(sky)")
    for i in range(20):
        a, b = int(h * i / 20), int(h * (i + 1) / 20)
        print("  %3d-%3d%%  %5.1f   %6.1f    %6.1f" % (
            i * 5, (i + 1) * 5, 100 * m[a:b].mean(), 255 * g[a:b].mean(),
            255 * g[a:b][m[a:b]].mean() if m[a:b].any() else float("nan")))
    cen = m[:, int(w * 0.33):int(w * 0.67)]
    rows = np.where(cen.mean(axis=1) > 0.3)[0]
    print("  lowest central sky row %.3f" % (rows[-1] / h if len(rows) else -1))
    rows2 = np.where(m.mean(axis=1) > 0.5)[0]
    print("  lowest >50%%-sky row    %.3f" % (rows2[-1] / h if len(rows2) else -1))
    top = g[: int(h * 0.40)]
    mt = m[: int(h * 0.40)]
    edges = np.linspace(0, top.shape[0], 6).astype(int)
    sl = [255 * top[edges[i]:edges[i + 1]][mt[edges[i]:edges[i + 1]]].mean()
          for i in range(5)]
    sl_have = [mt[edges[i]:edges[i + 1]].mean() for i in range(5)]
    print("  sky slices", [round(x, 1) for x in sl], "have", [round(x, 2) for x in sl_have])
    print("  steps(sky-only)", round(max(abs(np.diff(sl))), 1))
    q = rgb[: h // 4][m[: h // 4]]
    print("  top-quarter sky colour #%02X%02X%02X (n=%d)" % (
        *(int(round(c * 255)) for c in q.mean(0)), len(q)))
    dark = g < max(0.22, np.percentile(g, 8))
    rows3 = dark[int(h * 0.06):int(h * 0.98)].mean(axis=1)
    ys = np.where(rows3 > 0.4 * rows3.max())[0]
    print("  subject bbox rows %.3f-%.3f (h %.3f)" % (
        (ys[0] + int(h * 0.06)) / h, (ys[-1] + int(h * 0.06)) / h,
        (ys[-1] - ys[0] + 1) / h))


for p in sys.argv[1:]:
    report(p)
