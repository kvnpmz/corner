"""Painted hedge card (the PS2 trick): one flat picture of a hedge with a ragged cut-out top,
instead of many lit 3D balls. Soft leaf-mass blotches in the ref's sampled greens, light
Kuwahara brush, then chunky texels. -> media/tex/hedge_card.png (RGBA, 16 m x 2 m card)."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, uniform_filter
W, H = 2048, 256
rng = np.random.default_rng(11)
def fbm(sig, amp=1.0):
    n = gaussian_filter(rng.normal(size=(H, W)), sig); return amp * n / n.std()

mass = fbm(8) * 0.5 + fbm(3.5) * 0.4 + fbm(1.5) * 0.2
scan = np.asarray(Image.open("/workspace/tools/textures-cc0/forest_leaves_03.jpg").convert("L").resize((W, H)), np.float32) / 255
scan = (scan - gaussian_filter(scan, 12)); scan /= scan.std() + 1e-6
y = np.linspace(0, 1, H)[:, None]
light = mass + 0.15 * scan - 0.6 * y

stops = np.array([-1.6, -0.6, 0.2, 0.9, 1.6])
cols = np.array([[0x24, 0x2a, 0x1a], [0x37, 0x40, 0x24], [0x4a, 0x58, 0x28], [0x66, 0x7a, 0x36], [0x8c, 0x9c, 0x4c]], np.float32) / 255
rgb = np.stack([np.interp(light, stops, cols[:, c]) for c in range(3)], -1)

top = 0.16 + 0.06 * gaussian_filter(rng.normal(size=W), 40) / 0.02 * 0.02 + 0.03 * gaussian_filter(rng.normal(size=W), 8) / gaussian_filter(rng.normal(size=W), 8).std()
alpha = (y > top[None, :] + 0.025 * fbm(5) * (y < 0.35)).astype(np.float32)

lum = rgb.mean(2); k = 5; m = uniform_filter(rgb, (k, k, 1)); mu = uniform_filter(lum, k); var = uniform_filter(lum * lum, k) - mu * mu
out = np.zeros_like(rgb); bv = np.full(lum.shape, 1e9)
for dy in (-2, 2):
    for dx in (-2, 2):
        v = np.roll(var, (dy, dx), (0, 1)); sel = v < bv; bv = np.where(sel, v, bv); out[sel] = np.roll(m, (dy, dx), (0, 1))[sel]
rgb = 0.7 * out + 0.3 * rgb
img = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype(np.uint8), "RGBA")
img.resize((W // 3, H // 3), Image.BOX).resize((W, H), Image.NEAREST).transpose(Image.FLIP_TOP_BOTTOM).save("media/tex/hedge_card.png")
print("ok")
