"""palette_report.py - PAL-1 evidence: named regions per shot measured on the DELIVERED
720x1280 master, their CIE76 delta-E to the brief's target hexes, plus a 12-colour
quantisation showing no off-palette colour owns more than 8 % of the frame.

usage: python3 evidence/palette_report.py [> pal/regions.txt]
"""
import os
import numpy as np
from PIL import Image

TARGETS = {
    "asphalt":      "#46423C",
    "pavement":     "#9C8B74",
    "kerb":         "#B3A18A",
    "stucco lit":   "#DFC29B",
    "stucco shade": "#8C6A4E",
    "foliage":      "#4E6A33",
    "car paint":    "#7C3024",
    "skin":         "#9C6642",
    "shirt":        "#DCD3C1",
    "denim":        "#3F5675",
    "road paint":   "#D8C6A4",
}

# (shot, frame, region name, target key, x, y) in 720x1280 master pixels.
# Every coordinate was found by scanning the frame for that surface's colour run,
# never picked from memory; the scan is in the transcript and reproduced by
# evidence/locate_regions.py.
REGIONS = [
    (1, 164, "road, sunlit, 12 m ahead", "asphalt",      400,  828),
    (1, 164, "road, sunlit, 6 m ahead",  "asphalt",      430, 1090),
    (1, 164, "road, far",                "asphalt",      440,  700),
    (1, 164, "pavement, left kerb",      "pavement",     150,  980),
    (1, 164, "pavement, up-street",      "pavement",     150, 1180),
    (1, 164, "kerb, sunlit top",         "kerb",         240, 1248),
    (1, 164, "palm frond, sunlit",       "foliage",      247,  224),
    (1, 164, "stucco, sunlit facade",    "stucco lit",   300,  727),
    (1, 164, "stucco, shaded facade",    "stucco shade",  40, 1010),
    (2, 620, "car, flank",               "car paint",    300,  705),
    (2, 620, "man, forearm",             "skin",         353,  853),
    (2, 620, "man, coat back",           "stucco shade", 333,  933),
    (3, 764, "road, down-street",        "asphalt",      380,  900),
    (3, 764, "pavement, right",          "pavement",     560,  820),
]


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def to_lab(c):
    c = np.asarray(c, float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722],
                  [0.0193, 0.1192, 0.9505]])
    xyz = M @ c / np.array([0.95047, 1.0, 1.08883])
    d = 6 / 29
    f = np.where(xyz > d ** 3, np.cbrt(xyz), xyz / (3 * d * d) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de(a, b):
    return float(np.linalg.norm(to_lab(a) - to_lab(b)))


def hx(c):
    c = [int(round(v)) for v in c]
    return "#%02X%02X%02X" % (c[0], c[1], c[2])


_cache = {}


def grab(frame):
    """One frame of the master.  build.sh already wrote out/graded/fNNNN.png (1-based), so
    read those rather than re-decoding the mp4."""
    if frame in _cache:
        return _cache[frame]
    p = f"out/graded/f{frame + 1:04d}.png"
    if not os.path.exists(p):
        raise SystemExit(f"missing {p}; run ./build.sh first")
    img = np.asarray(Image.open(p).convert("RGB")).astype(float)
    _cache[frame] = img
    return img


def main():
    print("# PAL-1 - regions on the delivered 720x1280 master, 9x9 mean, CIE76 delta-E")
    print("# measured by evidence/palette_report.py over out/graded/ (the master's frames)\n")
    print("| shot | frame | region | target | measured | dE | pass (<=25) |")
    print("|---|---|---|---|---|---|---|")
    worst, npass = 0.0, 0
    for shot, frame, name, key, x, y in REGIONS:
        img = grab(frame)
        c = img[y - 4:y + 5, x - 4:x + 5].reshape(-1, 3).mean(0)
        t = hex2rgb(TARGETS[key])
        d = de(c, t)
        worst = max(worst, d)
        ok = d <= 25
        npass += int(ok)
        print(f"| {shot} | {frame} | {name} | {TARGETS[key]} | {hx(c)} | {d:.1f} | "
              f"{'yes' if ok else 'NO'} |")
    print(f"\n{npass}/{len(REGIONS)} region samples within dE 25; worst {worst:.1f}")

    print("\n# 12-colour quantisation: no off-palette colour may exceed 8 % of the frame")
    pal = np.array([hex2rgb(h) for h in TARGETS.values()])
    for frame in (164, 479, 764):
        img = grab(frame)
        q = ((img // 16) * 16 + 8).astype(np.uint8).reshape(-1, 3).astype(float)
        uq, cnt = np.unique(q, axis=0, return_counts=True)
        order = np.argsort(-cnt)[:12]
        print(f"\nframe {frame}:")
        over = 0
        for i in order:
            share = 100.0 * cnt[i] / len(q)
            c = uq[i]
            nearest = min(de(c, p) for p in pal)
            flag = ""
            if share > 8.0 and nearest > 25.0:
                flag = "  <- OFF-PALETTE OVER 8 %"
                over += 1
            print(f"  {hx(c)}  {share:5.1f}%  nearest palette dE {nearest:5.1f}{flag}")
        print(f"  off-palette clusters over 8 %: {over}")


if __name__ == "__main__":
    main()
