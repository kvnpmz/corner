import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def sable():
    # Plan view, front at bottom. Bundles of curved drybrush marks
    rng = np.random.default_rng(157)
    im = Image.new("RGB", (1024, 1024), (52, 34, 28))
    draw = ImageDraw.Draw(im, "RGBA")
    t = np.linspace(0, 1, 23)[:, None]
    for step in range(3):
        for _ in range([440, 700, 1020][step]):
            x, y = rng.uniform(20, 1004, 2)
            a = (
                -1.05
                + 0.37 * np.sin(0.012 * x + 0.009 * y)
                - 0.86 * np.tanh((x - 524) / 140)
                + rng.normal(0, 0.12)
            )
            if y < 430:
                a = -1.74 + 0.37 * np.sin(x * 0.014) - 0.85 * np.tanh((x - 500) / 230) + rng.normal(0, 0.13)
            D = np.array([np.cos(a), np.sin(a)])
            N = np.array([-D[1], D[0]])
            L = rng.uniform(68, 204) * [1.1, 0.88, 0.48][step]
            W = L * rng.uniform(0.065, 0.192) * [1, 0.37, 0.13][step]
            Q = [x, y] + (t - 0.42) * L * D + np.sin(np.pi * t) * L * rng.uniform(-0.18, 0.13) * N
            C = (97, 68, 51) if rng.uniform() < 0.48 else (21, 13, 14)
            for offset, scale, op in [(0, 1, 82), (0.96, 0.13, 58), (-0.6, 0.07, 65)]:
                P = Q + (offset * W) * N
                delta = N * W * scale * np.sin(t * np.pi) ** 0.82 * (1.3 - t * 0.6)
                draw.polygon([tuple(z) for z in np.vstack([P - delta, (P + delta)[::-1]])], fill=(*C, op))
    return im.filter(ImageFilter.GaussianBlur(0.84))
