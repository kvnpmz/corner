"""Linear EXR -> graded 8-bit frame in the reference look.

usage: python post.py IN.exr OUT.png [key=value ...]
       python post.py --seq IN_DIR OUT_DIR [key=value ...]

Look decisions (from measurements of the primary references):
  * highlights roll off far below white: ref p99 luma 160-200 / 255
  * warm overall (Lab a,b ~ +14/+16 for the fragtoons nights); shadows lean
    warm red (Lab a +6..+10) and never reach black (p1 ~10-25 / 255);
    highlights stay orange (Lab a ~+21), never bleach to white
  * glow around practical lights (bloom), no harsh clipping
  * soft top-end detail (AI upscale / platform compression): high-frequency
    energy ratio ~0.015-0.025, while mid frequencies stay strong
  * contrast is a power S-curve in sRGB space (a linear-space contrast around
    mid grey crushed everything under ~0.03 linear to pure black)
"""
import os
import sys
import glob
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
import cv2  # noqa: E402
import numpy as np  # noqa: E402

P = dict(
    ev=-0.2,           # exposure stops
    bloom=0.10,        # bloom mix
    bloom_thr=1.2,     # linear threshold
    shoulder=0.52,     # display value where the shoulder saturates (refs p99 ~160-180)
    knee=0.32,         # start of highlight compression (display)
    hue_keep=0.75,     # 0 = per-channel curve, 1 = hue-preserving
    contrast=1.10,     # power S-curve in sRGB space around pivot
    pivot=0.40,
    lift=0.045,        # black lift (sRGB): refs never go below ~10/255
    lift_tint="1.22,1.0,0.82",    # refs: shadows lean warm red (Lab a +6..+10, b +3)
    gain_tint="1.12,0.98,0.78",   # refs: highlights orange-red (Lab a ~+21)
    sat=1.14,
    soft=0.35,         # gaussian sigma (px at 720 wide)
    sharp=0.45,        # unsharp amount (pre-VP9 hf ~0.019 -> ~0.015 after, refs 0.014-0.015)
    sharp_sigma=1.6,
    gamma=1.0,
    vignette=0.18,
    grain=0.0,
    out_w=720,         # final width: renders below 720 wide are upscaled (Lanczos) before the soft/sharp stage
)


def parse(kv):
    for s in kv:
        k, v = s.split("=", 1)
        P[k] = type(P[k])(v) if not isinstance(P[k], str) else v


def vec(s):
    return np.array([float(x) for x in s.split(",")], np.float32)


def _curve(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    y = (x * (a * x + b)) / (x * (c * x + d) + e)   # ACES fitted (0..1)
    # rescale the top so highlights roll into the shoulder ceiling
    k, s = P["knee"], P["shoulder"]
    over = np.maximum(y - k, 0)
    span = max(s - k, 1e-3)
    return np.where(y > k, k + span * (1 - np.exp(-over / span)), y)


def tonemap(x):
    """filmic: linear -> display with a smooth toe and a shoulder that tops out
    at P['shoulder'] instead of 1.0.  Per-channel curves bleach orange lights
    toward yellow-white; the refs keep fire / lamps orange, so part of the
    result is hue-preserving (curve applied to the max channel)."""
    x = np.maximum(x, 0)
    per = _curve(x)
    m = x.max(-1, keepdims=True)
    hp = x * (_curve(m) / np.maximum(m, 1e-6))
    k = P["hue_keep"]
    return per * (1 - k) + hp * k


def grade(lin):
    h, w = lin.shape[:2]
    lin = lin * (2.0 ** P["ev"])
    if P["bloom"] > 0:
        br = np.maximum(lin - P["bloom_thr"], 0)
        acc = np.zeros_like(br)
        for sig, wgt in ((3, 0.45), (10, 0.35), (28, 0.2)):
            s = sig * w / 720.0
            acc += wgt * cv2.GaussianBlur(br, (0, 0), s)
        lin = lin + P["bloom"] * acc * 4.0
    lum = (lin * np.array([0.0722, 0.7152, 0.2126], np.float32)).sum(-1, keepdims=True)  # BGR
    lin = lum + (lin - lum) * P["sat"]
    y = tonemap(lin)
    if P["gamma"] != 1.0:
        y = y ** (1.0 / P["gamma"])
    # vignette (display linear)
    if P["vignette"] > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 * 0.6 + ((yy - h / 2) / (h / 2)) ** 2 * 0.4)
        y = y * (1 - P["vignette"] * np.clip(r - 0.35, 0, 1) ** 1.5)[..., None]
    y = np.clip(y, 0, 1)
    # perceptual (sRGB-encoded) space from here on
    e = np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055)
    # contrast: power S-curve around a pivot (never pushes blacks below 0)
    pv, c = P["pivot"], P["contrast"]
    lo = pv * np.power(np.clip(e / pv, 0, None), c)
    hi = 1 - (1 - pv) * np.power(np.clip((1 - e) / (1 - pv), 0, None), c)
    e = np.where(e < pv, lo, hi)
    # split tone: gain tint weighted to the brights, tinted black lift
    lt = vec(P["lift_tint"])[::-1]  # given RGB, image is BGR
    gt = vec(P["gain_tint"])[::-1]
    le = (e * np.array([0.0722, 0.7152, 0.2126], np.float32)).sum(-1, keepdims=True)
    wb = np.clip((le - 0.30) / 0.55, 0, 1)
    wb = wb * wb * (3 - 2 * wb)
    e = e * (1 + (gt - 1) * wb)
    e = P["lift"] * lt + e * (1 - P["lift"])
    srgb = e
    out = np.clip(srgb, 0, 1).astype(np.float32)
    if P["out_w"] and w != P["out_w"]:
        nh = int(round(h * P["out_w"] / w))
        out = np.clip(cv2.resize(out, (P["out_w"], nh), interpolation=cv2.INTER_LANCZOS4), 0, 1)
        h, w = nh, P["out_w"]
    # AI-upscale softness: blur the top octave, then restore some mid contrast
    if P["soft"] > 0:
        out = cv2.GaussianBlur(out, (0, 0), P["soft"] * w / 720.0)
    if P["sharp"] > 0:
        bl = cv2.GaussianBlur(out, (0, 0), P["sharp_sigma"] * w / 720.0)
        out = out + P["sharp"] * (out - bl)
    if P["grain"] > 0:
        out = out + np.random.default_rng().normal(0, P["grain"], out.shape[:2])[..., None]
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)


def load(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise SystemExit(f"cannot read {path}")
    return im[..., :3].astype(np.float32)


def main():
    a = sys.argv[1:]
    if a[0] == "--seq":
        src, dst = a[1], a[2]
        parse(a[3:])
        os.makedirs(dst, exist_ok=True)
        for p in sorted(glob.glob(os.path.join(src, "*.exr"))):
            out = os.path.join(dst, os.path.basename(p).replace(".exr", ".png"))
            cv2.imwrite(out, grade(load(p)))
        return
    parse(a[2:])
    cv2.imwrite(a[1], grade(load(a[0])))


if __name__ == "__main__":
    main()
