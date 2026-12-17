"""Marv's shirt neckline, fixed in 3D (cloth_f3 -> cloth_ref, body_ref -> body_ref_shirt).

The shirt mesh ends in a zig-zag polygon edge around the neck, so a painted
neckline cannot hide it.  probe/neckline_field.py fits a smooth neckline height
z_n(theta) just above the shirt's highest edge vertices and exports, for body
and shirt triangles near the neck, the field  z - z_n.  Here both atlases are
painted from that field:

  body  : field < 0 -> shirt fabric, a lighter crew-neck rib just under the
          line, a soft contact shadow on the skin just above it
  shirt : everything near the top is fabric, with the same rib at the same 3D
          height, so the jagged mesh edge sits on matching colour
  skin  : the shirt's painted skin (upper arms) is replaced by the body's
          photographic skin (same UV layout) so it matches the arms
"""
import numpy as np
from PIL import Image

D = "/workspace/test/opus55_style/work/marvtex"
c = np.asarray(Image.open(f"{D}/cloth_f3.png").convert("RGB"), np.float32) / 255
b = np.asarray(Image.open(f"{D}/body_ref.png").convert("RGB"), np.float32) / 255
nf = np.load(f"{D}/neck_field.npz")
H, W = c.shape[:2]
lum = c.mean(2)
dark = lum < 0.30
warm = (c[..., 0] - c[..., 2]) > 0.08

RIB = 0.0075      # m, knit band height
SHADOW = 0.004    # m, contact shadow on the skin above the collar


def raster(tri_uv, tri_f):
    """Barycentric rasterisation of a per-corner scalar into the atlas."""
    F = np.full((H, W), np.nan, np.float32)
    for uv, f in zip(tri_uv, tri_f):
        px = uv[:, 0] * W - 0.5
        py = (1.0 - uv[:, 1]) * H - 0.5
        x0, x1 = int(np.floor(px.min())) - 1, int(np.ceil(px.max())) + 1
        y0, y1 = int(np.floor(py.min())) - 1, int(np.ceil(py.max())) + 1
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        (ax, bx, cx), (ay, by, cy) = px, py
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        l3 = 1.0 - l1 - l2
        eps = 0.6 / max(abs(den) ** 0.5, 1.0)     # grow ~half a texel: no cracks
        inside = (l1 >= -eps) & (l2 >= -eps) & (l3 >= -eps)
        val = l1 * f[0] + l2 * f[1] + l3 * f[2]
        sub = F[y0:y1 + 1, x0:x1 + 1]
        sub[inside] = val[inside]
    return F


Fb = raster(nf["body_uv"], nf["body_f"])
Fs = raster(nf["shirt_uv"], nf["shirt_f"])

# fabric everywhere: shirt texels as painted, anything else filled from the
# nearest shirt texel below it in the same column (shirt = dark and neutral;
# the jeans are dark too but blue, and must not leak in)
shirt_px = dark & (np.abs(c[..., 0] - c[..., 2]) < 0.04)
fabric = c.copy()
med = np.median(c[shirt_px], 0)
for x in range(W):
    col = shirt_px[:, x]
    ys = np.nonzero(~col)[0]
    for y in ys:
        below = np.nonzero(col[y:min(H, y + 160)])[0]
        fabric[y, x] = c[y + below[0], x] if len(below) else med
# worn-cotton mottling (two scales) so the black tee carries some texture at
# 384 px, like the refs' clothing; applied to every shirt texel below
import cv2  # noqa: E402
rng = np.random.default_rng(7)
n1 = cv2.GaussianBlur(rng.normal(size=(H, W)).astype(np.float32), (0, 0), 7)
n2 = cv2.GaussianBlur(rng.normal(size=(H, W)).astype(np.float32), (0, 0), 1.6)
mott = 1 + 0.10 * n1 / n1.std() + 0.05 * n2 / n2.std()
fabric = np.clip(fabric * mott[..., None], 0, 1)
rib = np.clip(fabric * 1.10 + 0.022, 0, 1)
# knit: faint vertical stripes (reads as texture at 384 px)
stripe = ((np.arange(W) // 3) % 2)[None, :, None] * 0.018
rib = np.clip(rib - stripe, 0, 1)

# ---------------------------------------------------------------- shirt atlas
cloth = c.copy()
skin = warm & ~np.isfinite(Fs)          # painted skin (upper arms): photographic skin
cloth[skin] = b[skin]
cloth[shirt_px] = fabric[shirt_px]
m = np.isfinite(Fs)
cloth[m] = fabric[m]
r = m & (Fs > -RIB)
cloth[r] = rib[r]
cloth[m & (Fs > -RIB - 0.0015) & (Fs <= -RIB)] *= 0.82     # seam line under the rib

# ---------------------------------------------------------------- body atlas
body = b.copy()
old = dark.copy()
old[:, 680:] = False                     # head island (hair) is not shirt
old[520:, :] = False                     # jeans already on the body
o = old & ~np.isfinite(Fb)
body[o] = fabric[o]
mb = np.isfinite(Fb)
sh = mb & (Fb < 0)
body[sh] = fabric[sh]
r = mb & (Fb < 0) & (Fb > -RIB)
body[r] = rib[r]
body[mb & (Fb > -RIB - 0.0015) & (Fb <= -RIB)] *= 0.82
s = mb & (Fb >= 0) & (Fb < SHADOW)
body[s] *= (0.72 + 0.28 * (Fb[s] / SHADOW))[:, None]

# ---------------------------------------------------------------- sleeves
# same idea for the sleeve openings: the shirt's zig-zag hem is snapped onto a
# plane (marv_fix.snap_shirt_sleeves); field = distance up the arm from it
if "body_sl_uv" in nf.files:
    Fbs = raster(nf["body_sl_uv"], nf["body_sl_f"])
    Fss = raster(nf["shirt_sl_uv"], nf["shirt_sl_f"])
    HEM = 0.011                                    # stitched hem line, 1.1 cm up
    ms = np.isfinite(Fss)
    cloth[ms] = fabric[ms]
    cloth[ms & (np.abs(Fss - HEM) < 0.0012)] *= 0.78
    fold = ms & (Fss < 0.0035)                     # folded edge catches a little light
    cloth[fold] = np.clip(cloth[fold] * 1.08 + 0.012, 0, 1)
    mbs = np.isfinite(Fbs)
    up = mbs & (Fbs >= 0)
    body[up] = fabric[up]
    sh = mbs & (Fbs < 0) & (Fbs > -0.005)
    body[sh] = b[sh] * (0.70 + 0.30 * (-Fbs[sh] / 0.005))[:, None]
    lo = mbs & (Fbs <= -0.005)
    body[lo] = b[lo]
    print("sleeve texels: body", int(mbs.sum()), "shirt", int(ms.sum()))

Image.fromarray((np.clip(cloth, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{D}/cloth_ref.png")
Image.fromarray((np.clip(body, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{D}/body_ref_shirt.png")
prev = np.concatenate([cloth[0:300, 150:850], body[0:300, 150:850]], 0)
Image.fromarray((prev * 255).astype(np.uint8)).save(f"{D}/cloth_neck_fix.png")
print("field texels: body", int(mb.sum()), "shirt", int(m.sum()))
