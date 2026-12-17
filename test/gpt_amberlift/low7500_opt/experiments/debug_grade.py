import sys
import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/experiments")
import cv2 as cv
import fx as of
from model import Rng, mix, sat
from bench_grade_opt import (
    action_vectors, steam_vec, falloff, grade_opt, _MAT, _COEF, _OFF,
    a0, t0, proj, info,
)

h, w = a0.shape[:2]
# original sequence
a = a0.copy()
steam = of.steam(a, t0, proj, info)
m1 = mix(a, np.float32([1.0, 0.885, 0.737]), steam)
glow = cv.resize(np.maximum(0, m1 - 0.62), (180, 320), interpolation=cv.INTER_AREA)
emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
a2 = m1 + cv.resize(emission, (w, h))
a2 *= of.falloff(h, w)
lum = cv.cvtColor(a2, cv.COLOR_RGB2GRAY)
lin = 0.906 * a2 + 0.094 * lum[:, :, None]
lin = (lin - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
tone = np.minimum(lin, 0.83) + 0.181 * (1 - np.exp(-np.maximum(lin - 0.83, 0.0) * 6.6))
blur = cv.GaussianBlur(tone, (0, 0), 0.73 * w / 720)
grain = Rng(900 + int(t0 * 12)).standard_normal((640, 360), dtype="f")
aft = blur + cv.resize(grain, (w, h))[:, :, None] * 0.0048
ref = np.uint8(sat(aft) * 255 + 0.5)

# opt sequence
b = a0.copy()
stv = steam_vec(b, t0, proj, info)
print("steam diff (expected due to X1 bug)", np.abs(stv - steam).max())
# apply fixed steam for stage comparison temporarily
nz = np.nonzero(stv[..., 0])
y0, y1 = nz[0].min(), nz[0].max() + 1
x0, x1 = nz[1].min(), nz[1].max() + 1
sub = b[y0:y1, x0:x1]
s = stv[y0:y1, x0:x1]
col = np.float32([1.0, 0.885, 0.737])
sub[...] = sub * (1 - s) + col * s
print("mix diff", np.abs(b - m1).max(), np.count_nonzero(b != m1))
glow2 = cv.resize(np.maximum(0, b - 0.62), (180, 320), interpolation=cv.INTER_AREA)
print("glow diff", np.abs(glow2 - glow).max())
emission2 = cv.GaussianBlur(glow2, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow2, (0, 0), 15) * 0.68
print("emission diff", np.abs(emission2 - emission).max())
b += cv.resize(emission2, (w, h))
print("glowadd diff", np.abs(b - (m1 + cv.resize(emission, (w, h)))).max())
b *= falloff(h, w)
print("falloff diff", np.abs(b - a2).max())
print("coef", _COEF, "off", _OFF)
print("mat", _MAT)
c = cv.transform(b, _MAT)
lc = cv.transform(a2, _MAT)
print("transform vs orig lin diff", np.abs(lc - lin).max(), np.count_nonzero(np.abs(lc - lin) > 1e-4))
# check per-pixel linear formula
exp = (0.906 * a2 + 0.094 * cv.cvtColor(a2, cv.COLOR_RGB2GRAY)[:, :, None] - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
print("transform vs exp diff", np.abs(lc - exp).max())
mask = c > 0.83
v = c[mask]
c[mask] = 0.83 + 0.181 * (1 - np.exp(-(v - 0.83) * 6.6))
# compare against tone computed from lc
tone_from_lc = np.minimum(lc, 0.83) + 0.181 * (1 - np.exp(-np.maximum(lc - 0.83, 0.0) * 6.6))
print("tone diff vs lc formula", np.abs(c - tone_from_lc).max(), "vs orig", np.abs(c - tone).max())
bl = cv.GaussianBlur(c, (0, 0), 0.73 * w / 720)
print("blur diff", np.abs(bl - blur).max())
g3 = np.repeat((cv.resize(grain, (w, h)) * np.float32(0.0048))[:, :, None], 3, axis=2)
bf = bl + g3
print("grain diff", np.abs(bf - aft).max(), np.count_nonzero(bf != aft))
print("astype path diff", np.abs(np.uint8(np.clip(bf, 0, 1) * 255 + 0.5).astype(int) - ref.astype(int)).max())
c2 = bl.copy()
np.clip(c2, 0, 1, out=c2)
c2 *= 255.0
c2 += 0.5
q = c2.astype(np.uint8)
print("quant diff", np.abs(q.astype(int) - ref.astype(int)).max(), np.count_nonzero(q != ref))
out = grade_opt(a0.copy(), t0, proj, info)
d = np.abs(out.astype(int) - ref.astype(int))
print("grade_opt diff", d.max(), np.count_nonzero(d))
ys, xs = np.nonzero(d.max(2) > 5)
print("bad pixels", len(ys), ys[:5], xs[:5])
