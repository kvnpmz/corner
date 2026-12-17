"""Build Marv textures for the reference look (outside Blender).

body:  MakeHuman photographic skin (same UV layout as Marv's atlas), warmed to a
       tan game-character tone; Marv's own painted scalp / brows / clothing
       regions are kept where they differ from his flat skin colour.
eye :  replace the SH2 red sclera with an off-white sclera and dark brown iris.
"""
import numpy as np
from PIL import Image, ImageFilter

SRC = "/workspace/test/opus55_style/work/marvtex"
MH = "/workspace/tools/makehuman-assets/x/skins/young_caucasian_male/young_lightskinned_male_diffuse.png"
OUT = "/workspace/test/opus55_style/work/marvtex"

body = np.asarray(Image.open(f"{SRC}/body_f2c.png").convert("RGB").resize((1024, 1024)), np.float32) / 255
mh = np.asarray(Image.open(MH).convert("RGB").resize((1024, 1024), Image.LANCZOS), np.float32) / 255

# Marv's flat skin colour = median of the atlas background
skin_ref = np.median(body.reshape(-1, 3), axis=0)
dist = np.linalg.norm(body - skin_ref, axis=2)
lum_b = body.mean(axis=2)
lum_s = skin_ref.mean()
# warm the MakeHuman skin toward a tan game-character tone (not orange)
tan = mh * np.array([0.90, 0.80, 0.72])
g = tan.mean(axis=2, keepdims=True)
tan = g + (tan - g) * 0.80
# gentle contrast so the painted features (lids, nostrils, lips) read at low res
m = tan.mean(axis=(0, 1), keepdims=True)
tan = np.clip(m + (tan - m) * 1.2, 0, 1)
# Marv's paint only darkens: brows, stubble shadow, scalp.  Multiply by his
# luminance ratio (never brighten) so the result stays warm.
ratio = np.clip(lum_b / max(lum_s, 1e-3), 0.0, 1.0)[..., None]
ratio_img = Image.fromarray((ratio[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
ratio = np.asarray(ratio_img, np.float32)[..., None] / 255
dark = tan * (0.35 + 0.65 * ratio)
# scalp / very dark paint -> dark brown hair colour
hair = np.array([0.075, 0.052, 0.038])
hairw = np.clip((0.35 - ratio) / 0.2, 0, 1)
out = dark * (1 - hairw) + hair * hairw
# Marv's non-skin coloured areas (jeans etc.) stay as painted
col = np.clip((dist - 0.22) / 0.1, 0, 1)[..., None] * (lum_b[..., None] < lum_s)
out = out * (1 - col) + body * col
Image.fromarray((out * 255).astype(np.uint8)).save(f"{OUT}/body_ref.png")

# eye: radial remap
eye = np.asarray(Image.open(f"{SRC}/f7g_tex_hero_2_eye.png").convert("RGB"), np.float32) / 255
H, W = eye.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
cx, cy = W / 2, H / 2
r = np.hypot(xx - cx, yy - cy) / (W / 2)
sclera = np.array([0.86, 0.82, 0.78])
iris = np.array([0.22, 0.14, 0.08])
pupil = np.array([0.02, 0.015, 0.01])
col = np.where(r[..., None] < 0.13, pupil,
               np.where(r[..., None] < 0.33, iris * (0.8 + 0.5 * (r[..., None] / 0.33)), sclera))
# soft limbal ring and slight shadow toward the edge of the eyeball
ring = np.exp(-((r - 0.33) / 0.03) ** 2)[..., None]
col = col * (1 - 0.6 * ring)
col = col * (1 - 0.25 * np.clip((r[..., None] - 0.6) / 0.4, 0, 1))
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/eye_ref.png")
print("ok", skin_ref)
