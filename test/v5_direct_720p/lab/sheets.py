"""Review images from the raw frames both versions handed to the encoder.

For the worst-matching frame of every shot: the two whole frames, then the two patches with the
largest local difference enlarged four times without smoothing, V4 beside V5 beside the
difference times six.  One more sheet shows chosen features of a close-up: crown, eyes,
lettering and plaid.  Needs results/quality.json.  Writes review/*.png.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

LAB = Path(__file__).resolve().parents[1]
W, H, N = 720, 1280, 300
ROOT = LAB / "v5/out/part15/verification/v5"
FONT = LAB / "v5/media/cast_part15/DejaVuSans.ttf"
PATCH, ZOOM, GAIN = 120, 4, 6
FEATURES = (150, [(275, 15), (225, 385), (245, 900), (430, 690)])


def frames(run):
    return np.memmap(ROOT / run / "frames.rgb", np.uint8, "r").reshape(N, H, W, 3)


def label(draw, xy, text, size=22):
    font = ImageFont.truetype(str(FONT), size)
    x, y = xy
    draw.rectangle([x - 4, y - 3, x + draw.textlength(text, font=font) + 4, y + size + 5], fill=(0, 0, 0))
    draw.text(xy, text, fill=(255, 255, 255), font=font)


def patches(a, b, count=2):
    """Top-left corners of the patches with the most squared difference, kept apart."""
    sq = ((b.astype(np.float32) - a.astype(np.float32)) ** 2).sum(axis=2)
    local = ndimage.uniform_filter(sq, PATCH, mode="constant")
    found = []
    for _ in range(count):
        y, x = np.unravel_index(np.argmax(local), local.shape)
        top = int(np.clip(y - PATCH // 2, 0, H - PATCH))
        left = int(np.clip(x - PATCH // 2, 0, W - PATCH))
        found.append((left, top))
        local[max(0, y - PATCH): y + PATCH, max(0, x - PATCH): x + PATCH] = -1
    return found


def big(pixels):
    return Image.fromarray(pixels).resize((PATCH * ZOOM, PATCH * ZOOM), Image.NEAREST)


def sheet(f, shot, a, b, score, dest, spots=None):
    spots = spots or patches(a, b)
    side = PATCH * ZOOM
    size = (W // 2 + 20 + 3 * (side + 10), 40 + max(2 * (H // 2) + 10, len(spots) * (side + 30)))
    canvas = Image.new("RGB", size, (24, 24, 24))
    draw = ImageDraw.Draw(canvas)
    label(draw, (10, 6), f"frame {f}  shot {shot}  PSNR {score:.1f} dB before the encoder", 20)
    for k, (pixels, name) in enumerate(((a, "V4  1080 x 1920 lit, reduced"), (b, "V5  720 x 1280 lit"))):
        half = Image.fromarray(pixels).resize((W // 2, H // 2), Image.LANCZOS)
        mark = ImageDraw.Draw(half)
        for left, top in spots:
            mark.rectangle([left // 2, top // 2, (left + PATCH) // 2, (top + PATCH) // 2], outline=(255, 255, 0), width=2)
        canvas.paste(half, (0, 40 + k * (H // 2 + 10)))
        label(draw, (8, 46 + k * (H // 2 + 10)), name, 18)
    for row, (left, top) in enumerate(spots):
        pa, pb = a[top: top + PATCH, left: left + PATCH], b[top: top + PATCH, left: left + PATCH]
        diff = np.clip(np.abs(pb.astype(np.int16) - pa.astype(np.int16)) * GAIN, 0, 255).astype(np.uint8)
        for col, (pixels, name) in enumerate(((pa, "V4"), (pb, "V5"), (diff, f"difference x{GAIN}"))):
            x, y = W // 2 + 20 + col * (side + 10), 40 + row * (side + 30)
            canvas.paste(big(pixels), (x, y))
            label(draw, (x + 6, y + 6), f"{name}  x{ZOOM}  at {left},{top}", 18)
    canvas.save(dest)


def main():
    v4, v5 = frames("a_v4size_r2"), frames("a_fast_r2")
    quality = json.loads((LAB / "results/quality.json").read_text())
    out = LAB / "review"
    out.mkdir(exist_ok=True)
    chosen = {s: v["worst_frame"] for s, v in quality["summary"]["by_shot"].items()}
    for shot, f in chosen.items():
        score = quality["frames"][f]["psnr"]
        dest = out / f"compare_{f:03d}_{shot}.png"
        sheet(f, shot, np.asarray(v4[f]), np.asarray(v5[f]), score, dest)
        print("wrote", dest)
    f, spots = FEATURES
    dest = out / f"features_{f:03d}.png"
    sheet(f, quality["frames"][f]["shot"], np.asarray(v4[f]), np.asarray(v5[f]), quality["frames"][f]["psnr"], dest, spots)
    print("wrote", dest)


if __name__ == "__main__":
    sys.exit(main())
