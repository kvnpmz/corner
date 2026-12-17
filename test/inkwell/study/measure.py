"""Image statistics that separate the references from the earlier experiments.

Each metric is computed per frame on luminance or CIELAB and averaged per source.
Frames are all 720 x 1280 so the pixel-scale numbers are comparable.
"""
import glob
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).parent


def lum(img):
    return cv.cvtColor(img, cv.COLOR_BGR2GRAY).astype(np.float32) / 255.0


def crete_blur(L):
    # Crete et al. 2007 no-reference blur metric: 0 sharp ... 1 blurry.
    k = np.ones((1, 9), np.float32) / 9
    out = []
    for axis in (0, 1):
        kk = k if axis == 1 else k.T
        B = cv.filter2D(L, -1, kk)
        dF = np.abs(np.diff(L, axis=axis))
        dB = np.abs(np.diff(B, axis=axis))
        V = np.maximum(0, dF - dB)
        sF, sV = dF.sum(), V.sum()
        out.append((sF - sV) / max(sF, 1e-6))
    return float(max(out))


def bands(L, edge_mask):
    # Energy per spatial band, measured away from silhouettes and hard edges.
    g1 = cv.GaussianBlur(L, (0, 0), 1.0)
    g4 = cv.GaussianBlur(L, (0, 0), 4.0)
    g16 = cv.GaussianBlur(L, (0, 0), 16.0)
    fine = L - g1
    mid = g1 - g4
    broad = g4 - g16
    m = ~edge_mask
    e = lambda b: float(np.sqrt(np.mean(b[m] ** 2)))
    return e(fine), e(mid), e(broad)


def edge_mask(L):
    g = cv.GaussianBlur(L, (0, 0), 1.5)
    gx = cv.Sobel(g, cv.CV_32F, 1, 0)
    gy = cv.Sobel(g, cv.CV_32F, 0, 1)
    mag = np.hypot(gx, gy)
    thr = np.percentile(mag, 92)
    m = mag > thr
    return cv.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0


def chroma_vs_luma(img, edge):
    lab = cv.cvtColor(img, cv.COLOR_BGR2LAB).astype(np.float32)
    Ls, a, b = lab[..., 0] * 100 / 255, lab[..., 1] - 128, lab[..., 2] - 128

    def local_std(x, s=4.0):
        mu = cv.GaussianBlur(x, (0, 0), s)
        return np.sqrt(np.maximum(cv.GaussianBlur(x * x, (0, 0), s) - mu * mu, 0))

    sl = local_std(Ls)
    sc = np.hypot(local_std(a), local_std(b))
    m = ~edge
    return float(np.mean(sc[m]) / max(np.mean(sl[m]), 1e-6)), float(np.mean(sl[m])), float(np.mean(sc[m]))


def colour(img):
    hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV).astype(np.float32)
    lab = cv.cvtColor(img, cv.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255
    return {
        "L_mean": float(L.mean()),
        "L_std": float(L.std()),
        "sat_mean": float(hsv[..., 1].mean() / 255),
        "L_p05": float(np.percentile(L, 5)),
        "L_p95": float(np.percentile(L, 95)),
    }


def gradient_smoothness(L, edge):
    # Share of interior pixels where luminance is a smooth ramp: the second derivative
    # is tiny compared to the first. CG shading on untextured or weakly textured
    # surfaces produces many of these; painted surfaces very few.
    g = cv.GaussianBlur(L, (0, 0), 1.0)
    gx = cv.Sobel(g, cv.CV_32F, 1, 0, ksize=3) / 8
    gy = cv.Sobel(g, cv.CV_32F, 0, 1, ksize=3) / 8
    lap = np.abs(cv.Laplacian(g, cv.CV_32F, ksize=3)) / 4
    grad = np.hypot(gx, gy)
    m = (~edge) & (grad > 0.0015)
    if m.sum() == 0:
        return 0.0
    return float(np.mean(lap[m] < 0.15 * grad[m]))


def measure(path):
    img = cv.imread(path)
    if img.shape[1] != 720:
        img = cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA)
    L = lum(img)
    edge = edge_mask(L)
    f, mid, br = bands(L, edge)
    cr, sl, sc = chroma_vs_luma(img, edge)
    out = {
        "blur": crete_blur(L),
        "fine": f,
        "mid": mid,
        "broad": br,
        "mid_over_broad": mid / max(br, 1e-6),
        "fine_over_mid": f / max(mid, 1e-6),
        "chroma_over_luma": cr,
        "smooth_ramp": gradient_smoothness(L, edge),
    }
    out.update(colour(img))
    return out


GROUPS = {
    "ref_cabin": "ref_frames/fragtoons_Dg0PuBao4FV_*.png",
    "ref_courtyard": "ref_frames/fragtoons_Dgp3WcjuRX4_*.png",
    "ref_office": "ref_frames/proudly_jobless_DgBLQElotpo_*.png",
    "ref_classroom": "ref_frames/proudly_jobless_DgJUaPMIT9f_*.png",
    "cedar_pass": "prev_frames/Cedar_Pass_*.png",
    "vespro": "prev_frames/Vespro_*.png",
    "part12": "prod_frames/p12_*.png",
}


def main(extra=()):
    groups = dict(GROUPS)
    for spec in extra:
        name, pattern = spec.split("=", 1)
        groups[name] = pattern
    table = {}
    for name, pattern in groups.items():
        files = sorted(glob.glob(str(HERE / pattern) if not pattern.startswith("/") else pattern))
        if not files:
            continue
        rows = [measure(p) for p in files]
        keys = rows[0].keys()
        table[name] = {k: float(np.mean([r[k] for r in rows])) for k in keys}
        table[name]["n"] = len(rows)
    keys = ["n", "blur", "fine", "mid", "broad", "mid_over_broad", "fine_over_mid",
            "chroma_over_luma", "smooth_ramp", "L_mean", "L_std", "sat_mean", "L_p05", "L_p95"]
    print("source".ljust(15) + "".join(k[:9].rjust(10) for k in keys))
    for name, row in table.items():
        print(name.ljust(15) + "".join(f"{row[k]:10.4f}" if k != "n" else f"{row[k]:10d}" for k in keys))
    (HERE / "measure.json").write_text(json.dumps(table, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
