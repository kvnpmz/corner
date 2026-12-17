from stage import *


def sign(name, label, color, ink, sub=""):
    im = Image.new("RGB", (768, 256), color)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 756, 244), outline=ink, width=6)
    size = min(159, int(1010 / len(label)))
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", size)
    d.text((384, 102 if sub else 125), label, fill=ink, anchor="mm", font=font)
    if sub:
        d.text(
            (384, 201),
            sub,
            fill=ink,
            anchor="mm",
            font=ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 36),
        )
    a = A(im).astype(float) * np.random.default_rng(888).normal(0.98, 0.055, (256, 768, 1))
    register(name, Image.fromarray(np.clip(a, 0, 255).astype("uint8")))


def panel(b, P, W, H, R, t, c=(1, 1, 1), m=11):
    q = A([[[-W, H, 0], [W, H, 0]], [[-W, -H, 0], [W, -H, 0]]])
    b.grid(q @ R.T + P, c, t, m, flip=True)
