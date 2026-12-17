"""Small hand-made textures, authored at PS2-like resolution (they will be
sampled with nearest filtering, so every texel stays visible on screen)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/workspace/test/opus55_style/work/tex_lo"
rng = np.random.default_rng(7)


def font(size, bold=True):
    for p in ["/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


# menu board: drawn big then box-downscaled to 96x64 (chalky, pixelated text)
W, H = 960, 640
im = Image.new("RGB", (W, H), (22, 26, 24))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, W - 1, H - 1), outline=(120, 80, 40), width=26)
d.text((W // 2, 80), "DINER", font=font(96), fill=(236, 196, 92), anchor="mm")
rows = [("COFFEE", ".99"), ("PIE", "2.50"), ("BURGER", "3.75"), ("FRIES", "1.25"), ("SHAKE", "1.90")]
for i, (a, b) in enumerate(rows):
    y = 190 + i * 84
    d.text((90, y), a, font=font(64), fill=(232, 228, 214), anchor="lm")
    d.text((W - 90, y), b, font=font(64), fill=(232, 228, 214), anchor="rm")
arr = np.asarray(im, np.float32)
arr += rng.normal(0, 9, arr.shape)  # chalk dust
im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((96, 64), Image.BOX)
im.save(f"{OUT}/menu_board_96x64.png")

# framed print: a sunset over the sea, painted at 48x64
W, H = 480, 640
y = np.linspace(0, 1, H)[:, None]
sky = np.stack([0.98 - 0.35 * y, 0.62 - 0.45 * y, 0.38 - 0.10 * y], -1) * np.ones((1, W, 1))
sea_top = 0.62
sea = np.array([0.16, 0.22, 0.32])
img = np.where(y[..., None] > sea_top, sea + 0.06 * rng.normal(size=(H, W, 1)), sky)
yy, xx = np.mgrid[0:H, 0:W]
sun = ((xx - W * 0.55) ** 2 + (yy - H * 0.55) ** 2) < (W * 0.12) ** 2
img[sun & (yy < H * sea_top)] = [1.0, 0.85, 0.55]
img[(yy > H * sea_top) & (np.abs(xx - W * 0.55) < W * 0.08 * (1 + rng.random((H, W)) * 0.6))] *= 1.8
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((48, 64), Image.BOX)
im.save(f"{OUT}/print_sunset_48x64.png")

# mug: off-white glaze with a green diner band, 64x32 around the circumference
W, H = 64, 32
arr = np.ones((H, W, 3)) * np.array([0.90, 0.87, 0.80])
arr[9:12] = [0.16, 0.42, 0.30]
arr[14:15] = [0.16, 0.42, 0.30]
arr *= 1 + 0.03 * rng.normal(size=(H, W, 1))
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/mug_band_64x32.png")

# pie: crust + cherry filling, 32x32
W, H = 32, 32
arr = np.ones((H, W, 3)) * np.array([0.78, 0.55, 0.30])
arr *= 1 + 0.12 * rng.normal(size=(H, W, 1))
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/pie_crust_32.png")
arr = np.ones((H, W, 3)) * np.array([0.55, 0.06, 0.08])
arr *= 1 + 0.25 * rng.normal(size=(H, W, 1))
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/pie_fill_32.png")

# jukebox song card: cream card with red/black title rows, 48x32
W, H = 480, 320
im = Image.new("RGB", (W, H), (236, 222, 186))
d = ImageDraw.Draw(im)
for c in range(2):
    for r in range(5):
        x0, y0 = 20 + c * 230, 20 + r * 58
        d.rectangle((x0, y0, x0 + 210, y0 + 46), outline=(150, 30, 30), width=6)
        d.text((x0 + 105, y0 + 23), ["MOON", "BLUE", "LATE", "RAIN", "HOME", "SODA", "NEON", "ROSE", "HALL", "DUSK"][c * 5 + r],
               font=font(30), fill=(30, 24, 20), anchor="mm")
im.resize((48, 32), Image.BOX).save(f"{OUT}/jukebox_card_48x32.png")

# far building windows: 8x12 grid of lit / dark panes, 64x96
W, H = 64, 96
arr = np.zeros((H, W, 3)) + np.array([0.06, 0.045, 0.04])
for r in range(24):
    for c in range(16):
        lit = rng.random() < 0.22
        col = np.array([1.0, 0.72, 0.40]) * (0.6 + 0.4 * rng.random()) if lit else np.array([0.05, 0.06, 0.08])
        if lit and rng.random() < 0.25:
            col = np.array([0.55, 0.70, 1.0]) * 0.7
        arr[r * 4 + 1:r * 4 + 3, c * 4 + 1:c * 4 + 3] = col
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/windows_64x96.png")
# cherry pie lattice top (32x32) and side (32x16: crust / filling / crust)
W, H = 32, 32
arr = np.ones((H, W, 3)) * np.array([0.40, 0.035, 0.05])          # dark cherry
arr *= 1 + 0.25 * rng.normal(size=(H, W, 1))
for k in range(0, 32, 8):                                           # golden-brown lattice
    arr[:, k:k + 4] = np.array([0.70, 0.44, 0.20]) * (1 + 0.1 * rng.normal(size=(H, 4, 1)))
    arr[:, k] *= 0.78                                               # baked strip edges
    arr[:, k + 3] *= 0.85
    arr[k:k + 4, :] = np.array([0.74, 0.47, 0.22]) * (1 + 0.1 * rng.normal(size=(4, W, 1)))
    arr[k, :] *= 0.80
    arr[k + 3, :] *= 0.86
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/pie_top_32.png")
W, H = 32, 16
arr = np.ones((H, W, 3)) * np.array([0.70, 0.45, 0.22])
arr[4:12] = np.array([0.38, 0.03, 0.05])
arr *= 1 + 0.15 * rng.normal(size=(H, W, 1))
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/pie_side_32x16.png")
# diner plate: off-white, green rim ring 2-3 texels wide (a 1-texel ring at 32 px
# read as a zig-zag), faint grey well edge, 64x64
W = 64
yy, xx = np.mgrid[0:W, 0:W]
r = np.hypot(xx - W / 2 + 0.5, yy - W / 2 + 0.5) / (W / 2)
arr = np.ones((W, W, 3)) * np.array([0.74, 0.71, 0.64])
arr[(r > 0.62) & (r < 0.67)] *= 0.90
arr[(r > 0.76) & (r < 0.84)] = [0.20, 0.42, 0.32]
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/plate_64.png")
print("ok")
