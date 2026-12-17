"""Image-look fingerprint for comparing renders against references.

For each video (or image folder) samples N frames and reports:
  luma percentiles (p1, p5, p50, p95, p99) in 0-255 BT.709 luma
  mean saturation (HSV S, weighted by luma so black areas don't dominate)
  warmth: mean Lab b* and a* over the frame
  shadow / highlight hue: mean a*, b* of the darkest and brightest 15%
  sharpness: mean gradient magnitude and the fraction of energy above
             half-Nyquist (high-frequency ratio) on luma
  blockiness: ratio of horizontal-difference energy at block-aligned
              offsets vs. others is meaningless for texture-space texels, so
              instead we report 'flatrun': fraction of pixels whose 3x3
              neighbourhood is nearly constant (texel plateaus) while the
              frame still has strong edges.
usage: python look_stats.py LABEL PATH [N]
"""
import sys
import glob
import json
import os
import cv2
import numpy as np


def frames_from(path, n):
    if os.path.isdir(path):
        files = sorted(glob.glob(os.path.join(path, "*.png")) + glob.glob(os.path.join(path, "*.jpg")))
        idx = np.linspace(0, len(files) - 1, min(n, len(files))).astype(int)
        return [cv2.imread(files[i]) for i in idx]
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    out = []
    for i in np.linspace(0, total - 2, n).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, f = cap.read()
        if ok:
            out.append(f)
    return out


def stats(img):
    img = cv2.resize(img, (720, 1280), interpolation=cv2.INTER_AREA)
    f = img.astype(np.float32) / 255.0
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    s = hsv[..., 1] / 255.0
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A, B = lab[..., 0] * 100 / 255, lab[..., 1] - 128, lab[..., 2] - 128
    yq = np.quantile(y, [0.15, 0.85])
    dark = y <= yq[0]
    bright = y >= yq[1]
    gx = cv2.Sobel(y, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(y, cv2.CV_32F, 0, 1, ksize=3)
    gm = np.sqrt(gx * gx + gy * gy)
    F = np.abs(np.fft.rfft2(y - y.mean())) ** 2
    h, w = F.shape
    fy = np.abs(np.fft.fftfreq(y.shape[0]))[:, None]
    fx = np.fft.rfftfreq(y.shape[1])[None, :]
    rad = np.sqrt(fx ** 2 + fy ** 2)
    hf = F[rad > 0.25].sum() / max(F[rad > 0.02].sum(), 1e-9)
    mf = F[(rad > 0.08) & (rad <= 0.25)].sum() / max(F[rad > 0.02].sum(), 1e-9)
    # plateau fraction: local 3x3 range tiny
    y8 = (y * 255).astype(np.uint8)
    mx = cv2.dilate(y8, np.ones((3, 3), np.uint8))
    mn = cv2.erode(y8, np.ones((3, 3), np.uint8))
    flat = float(np.mean((mx.astype(int) - mn.astype(int)) <= 2))
    return dict(
        p1=float(np.quantile(y, 0.01) * 255), p5=float(np.quantile(y, 0.05) * 255),
        p50=float(np.quantile(y, 0.5) * 255), p95=float(np.quantile(y, 0.95) * 255),
        p99=float(np.quantile(y, 0.99) * 255),
        sat=float(np.mean(s)), sat_mid=float(np.mean(s[(y > 0.15) & (y < 0.85)])),
        a=float(A.mean()), b=float(B.mean()),
        dark_a=float(A[dark].mean()), dark_b=float(B[dark].mean()),
        bright_a=float(A[bright].mean()), bright_b=float(B[bright].mean()),
        grad=float(gm.mean()), hf=float(hf), mf=float(mf), flat=flat,
    )


def main():
    label, path = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    fr = frames_from(path, n)
    rows = [stats(f) for f in fr]
    keys = rows[0].keys()
    agg = {k: round(float(np.mean([r[k] for r in rows])), 4) for k in keys}
    print(json.dumps({"label": label, **agg}))


if __name__ == "__main__":
    main()
