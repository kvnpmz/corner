import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
import cv2 as cv
from model import A, Rng, ease, mix, np, sat, sin
import fx

D = np.load("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
a0 = D["a"]
t = float(D["t"])
m = D["m"]
info = dict(cup=D["cup"], cr=D["cr"], up=float(D["up"]))


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


proj = lambda p: project(m, A(p))


def step(label, fn, n=6):
    fn()
    t0 = time.perf_counter()
    for _ in range(n):
        out = fn()
    dt = (time.perf_counter() - t0) / n * 1000
    print(f"{label:34s} {dt:8.2f} ms")
    return out


def main():
    ref = fx.grade(a0.copy(), t, proj, info)
    steam = fx.steam(a0, t, proj, info)
    col = np.float32([1.0, 0.885, 0.737])
    a_mix = mix(a0, col, steam)
    print("glow source >0.62 frac", (a_mix > 0.62).mean(), ">0.62 count", (a_mix > 0.62).sum())

    print("\n--- steam ---")
    step("orig steam", lambda: fx.steam(a0, t, proj, info))

    print("\n--- mix ---")
    step("orig mix", lambda: mix(a0, col, steam))

    def mix_masked():
        b = a0.copy()
        mask = steam[..., 0] > 0
        sv = steam[mask]
        b[mask] = b[mask] * (1 - sv) + col * sv
        return b
    out = step("mix masked", mix_masked)
    print("  diff", np.abs(out - a_mix).max(), np.count_nonzero(out != a_mix))

    print("\n--- glow ---")
    glow_ref = cv.resize(np.maximum(0, a_mix - 0.62), (180, 320), interpolation=cv.INTER_AREA)
    step("orig glow", lambda: cv.resize(np.maximum(0, a_mix - 0.62), (180, 320), interpolation=cv.INTER_AREA))

    def glow_masked():
        mask = a_mix > 0.62
        tmp = np.zeros_like(a_mix)
        tmp[mask] = a_mix[mask] - 0.62
        return cv.resize(tmp, (180, 320), interpolation=cv.INTER_AREA)
    out = step("glow masked", glow_masked)
    print("  diff", np.abs(out - glow_ref).max())
    glow = glow_ref
    emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
    step("glow blur", lambda: cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68)
    a_glowadd = a_mix + cv.resize(emission, (1080, 1920))
    step("glow add orig", lambda: a_mix + cv.resize(emission, (1080, 1920)))

    def glow_add_inplace():
        b = a_mix.copy()
        b += cv.resize(emission, (1080, 1920))
        return b
    out = step("glow add inplace", glow_add_inplace)
    print("  diff", np.abs(out - a_glowadd).max())

    print("\n--- falloff ---")
    F = fx.falloff(1920, 1080)
    a_fall = a_glowadd * F
    def fall_inplace():
        b = a_glowadd.copy()
        b *= F
        return b
    out = step("falloff inplace", fall_inplace)
    print("  diff", np.abs(out - a_fall).max(), np.count_nonzero(out != a_fall))

    print("\n--- lum + linear ---")
    lum = cv.cvtColor(a_fall, cv.COLOR_RGB2GRAY)
    lin = (0.906 * a_fall + 0.094 * lum[:, :, None] - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
    step("orig lum", lambda: cv.cvtColor(a_fall, cv.COLOR_RGB2GRAY))

    def lin_fused_inplace():
        b = a_fall.copy()
        b *= np.float32(0.906 * 1.043)
        l2 = lum.astype(np.float32, copy=True)
        l2 *= np.float32(0.094 * 1.043)
        b += l2[:, :, None]
        b += np.float32([0.338 - 0.35 * 1.043 + 0.001, 0.338 - 0.35 * 1.043 - 0.002, 0.338 - 0.35 * 1.043 + 0.012])
        return b
    out = step("lin fused inplace", lin_fused_inplace)
    print("  diff", np.abs(out - lin).max(), "uint8diff", np.count_nonzero(np.uint8(np.clip(out,0,1)*255+0.5) != np.uint8(np.clip(lin,0,1)*255+0.5)))

    print("\n--- tone ---")
    tone_ref = np.minimum(lin, 0.83) + 0.181 * (1 - np.exp(-np.maximum(lin - 0.83, 0.0) * 6.6))
    step("orig tone", lambda: np.minimum(lin, 0.83) + 0.181 * (1 - np.exp(-np.maximum(lin - 0.83, 0.0) * 6.6)))
    def tone_masked():
        b = lin.copy()
        mask = b > 0.83
        v = b[mask]
        b[mask] = 0.83 + 0.181 * (1 - np.exp(-(v - 0.83) * 6.6))
        return b
    out = step("tone masked", tone_masked)
    print("  diff", np.abs(out - tone_ref).max(), "count", np.count_nonzero(out != tone_ref), "maskfrac", (lin > 0.83).mean())

    print("\n--- blur ---")
    blur_ref = cv.GaussianBlur(tone_ref, (0, 0), 0.73 * 1080 / 720)
    step("orig blur", lambda: cv.GaussianBlur(tone_ref, (0, 0), 0.73 * 1080 / 720))

    print("\n--- grain ---")
    def grain_orig():
        grain = Rng(900 + int(t * 12)).standard_normal((640, 360), dtype="f")
        b = blur_ref.copy()
        b += cv.resize(grain, (1080, 1920))[:, :, None] * 0.0048
        return b
    step("grain orig", grain_orig)
    step("grain rng", lambda: Rng(900 + int(t * 12)).standard_normal((640, 360), dtype="f"))
    g = Rng(900 + int(t * 12)).standard_normal((640, 360), dtype="f")
    step("grain resize", lambda: cv.resize(g, (1080, 1920)))
    gr = cv.resize(g, (1080, 1920))
    grs = gr * np.float32(0.0048)
    out_ref = blur_ref + gr[:, :, None] * 0.0048
    def grain_add_broadcast():
        b = blur_ref.copy()
        b += grs[:, :, None]
        return b
    out = step("grain add scaled", grain_add_broadcast)
    print("  diff", np.abs(out - out_ref).max(), np.count_nonzero(out != out_ref))
    def grain_add_cv():
        b = blur_ref.copy()
        for c in range(3):
            b[:, :, c] += grs
        return b
    out = step("grain add per channel", grain_add_cv)
    print("  diff", np.abs(out - out_ref).max())

    print("\n--- quantize ---")
    refq = np.uint8(sat(out_ref) * 255 + 0.5)
    step("quant orig", lambda: np.uint8(sat(out_ref) * 255 + 0.5))
    def quant_inplace():
        b = out_ref.copy()
        np.clip(b, 0, 1, out=b)
        b *= 255.0
        b += 0.5
        return b.astype(np.uint8)
    out = step("quant inplace", quant_inplace)
    print("  diff", np.abs(out.astype(int) - refq.astype(int)).max(), np.count_nonzero(out != refq))
    def quant_cv():
        b = out_ref.copy()
        cv.min(b, 1.0, dst=b)
        cv.max(b, 0.0, dst=b)
        b *= 255.0
        cv.add(b, 0.5, dst=b)
        return b.astype(np.uint8)
    out = step("quant cv", quant_cv)
    print("  diff", np.abs(out.astype(int) - refq.astype(int)).max(), np.count_nonzero(out != refq))
    def quant_convert():
        b = out_ref.copy()
        np.clip(b, 0, 1, out=b)
        return cv.convertScaleAbs(b, alpha=255.0, beta=0.5)
    out = step("quant convertScaleAbs", quant_convert)
    print("  diff", np.abs(out.astype(int) - refq.astype(int)).max(), np.count_nonzero(out != refq))

    print("\n--- final resize ---")
    img = ref
    step("resize 720x1280 uint8", lambda: cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA))


if __name__ == "__main__":
    main()
