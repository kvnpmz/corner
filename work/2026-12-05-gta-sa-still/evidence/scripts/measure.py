"""Measure the finished frame against the spec: format, palette regions, histogram, quantisation."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TARGETS = {
    "asphalt": ("55524B", [(980, 1010), (860, 940), (700, 700)]),
    "pavement": ("9C9384", [(1330, 852), (1400, 830)]),
    "dirt": ("B99A63", [(1511, 829), (1480, 820)]),
    "foliage": ("4E6A33", [(351, 377)]),
    "stucco": ("D8C7A6", [(1460, 380), (1380, 300)]),
    "skyUp": ("5C8FC4", [(800, 120), (400, 200)]),
    "skyHorizon": ("C6D3D6", [(900, 640), (1000, 630)]),
    "skin": ("8A5A3B", [(505, 700), (512, 828)]),
    "shirt": ("E4DFD2", [(470, 762), (470, 790)]),
    "denim": ("3F5675", [(462, 900), (500, 960)]),
}


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def lin(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lab(rgb):
    r, g, b = lin(np.asarray(rgb, dtype=float))
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) / 0.95047
    y = (r * 0.2126 + g * 0.7152 + b * 0.0722) / 1.0
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) / 1.08883
    f = np.where(np.asarray([x, y, z]) > 0.008856, np.asarray([x, y, z]) ** (1 / 3), 7.787 * np.asarray([x, y, z]) + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de(a, b):
    return float(np.linalg.norm(lab(a) - lab(b)))


def main(path="final.png"):
    img = Image.open(path).convert("RGB")
    a = np.asarray(img).astype(float)
    lines = []
    lines.append("file %s  size %dx%d  mode %s  bands %d" % (path, img.width, img.height, img.mode, len(img.getbands())))

    # ---- region samples
    lines.append("\nREGION SAMPLES (9x9 mean, CIE76 dE to the spec tone, <=25 passes)")
    ok_all = True
    for name, (hx, pts) in TARGETS.items():
        t = hexrgb(hx)
        best = None
        for (x, y) in pts:
            p = a[y - 4:y + 5, x - 4:x + 5].reshape(-1, 3)
            m = p.mean(axis=0)
            s = p.std(axis=0).mean()
            d = de(m, t)
            if best is None or d < best[0]:
                best = (d, m, s, x, y)
        d, m, s, x, y = best
        line = "  %-11s #%s  at (%4d,%4d) sampled #%02X%02X%02X  sd %.1f  dE %5.1f  %s" % (
            name, hx, x, y, int(m[0]), int(m[1]), int(m[2]), s, d, "ok" if d <= 25 else "FAIL")
        if d > 25:
            ok_all = False
        lines.append(line)

    # ---- histogram
    lum = (0.2126 * lin(a[..., 0]) + 0.7152 * lin(a[..., 1]) + 0.0722 * lin(a[..., 2]))
    lum255 = np.where(lum <= 0.0031308, lum * 12.92, 1.055 * lum ** (1 / 2.4) - 0.055) * 255
    p5, p50, p95 = [float(np.percentile(lum255, q)) for q in (5, 50, 95)]
    lines.append("\nLUMINANCE p5 %.0f (20-45)  p50 %.0f (85-115)  p95 %.0f (200-240)" % (p5, p50, p95))

    # ---- quantisation to 10 colours
    q = img.quantize(colors=10, method=Image.MEDIANCUT)
    pal = np.array(q.getpalette()[:30]).reshape(10, 3)
    counts = np.bincount(np.asarray(q).ravel(), minlength=10)
    total = counts.sum()
    lines.append("\n10-COLOUR QUANTISATION (a cluster over 8 % must sit within dE 25 of a spec tone)")
    worst = 0.0
    for i in np.argsort(-counts):
        share = 100 * counts[i] / total
        dmin = min(de(pal[i], hexrgb(h)) for h, _ in TARGETS.values())
        flag = ""
        if share > 8:
            flag = "ok" if dmin <= 25 else "FAIL"
        lines.append("  #%02X%02X%02X  %5.1f%%  nearest tone dE %5.1f  %s" % (*pal[i], share, dmin, flag))
        if share > 8:
            worst = max(worst, dmin)

    # ---- corners vs centre (no vignette)
    c = [a[0:80, 0:80].mean(), a[0:80, -80:].mean(), a[-80:, 0:80].mean(), a[-80:, -80:].mean()]
    mid = a[a.shape[0] // 2 - 40:a.shape[0] // 2 + 40, a.shape[1] // 2 - 40:a.shape[1] // 2 + 40].mean()
    lines.append("\nCORNERS %.1f %.1f %.1f %.1f   centre %.1f   corner/centre %.2f" % (*c, mid, np.mean(c) / mid))

    txt = "\n".join(lines)
    print(txt)
    return txt


if __name__ == "__main__":
    main(*sys.argv[1:])
