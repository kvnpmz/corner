"""Test 1: can an image-space finish alone move the earlier renders to the references?

The finish copies what the references share at the pixel level: lower effective
resolution, softened fine detail, gentle highlight bloom, the references' lower
contrast and a mild codec pass. If the outputs still read as CG, the remaining
gap lives in the assets and lighting, not in the final image treatment.
"""
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "test1_post_only"
OUT.mkdir(exist_ok=True)


def finish(img):
    a = img.astype(np.float32) / 255
    h, w = a.shape[:2]
    # Effective resolution of the references is roughly 0.55 of the frame.
    small = cv.resize(a, (int(w * 0.55), int(h * 0.55)), interpolation=cv.INTER_AREA)
    a = cv.resize(small, (w, h), interpolation=cv.INTER_CUBIC)
    # Bloom on highlights.
    glow = cv.GaussianBlur(np.maximum(a - 0.6, 0), (0, 0), 12)
    a = a + glow * 0.5
    # Contrast down towards the references (L std 15 vs 17.5).
    m = a.mean(axis=(0, 1), keepdims=True)
    a = m + (a - m) * 0.88
    return np.uint8(np.clip(a, 0, 1) * 255 + 0.5)


def main():
    srcs = [
        HERE / "prev_frames/Vespro_005.png",
        HERE / "prev_frames/Vespro_008.png",
        HERE / "prev_frames/Cedar_Pass_005.png",
    ]
    for p in srcs:
        img = cv.imread(str(p))
        out = finish(img)
        tmp = OUT / (p.stem + "_finish.png")
        cv.imwrite(str(tmp), out)
        # Codec pass similar to the Instagram VP9 delivery.
        webm = OUT / (p.stem + ".webm")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:v", "libvpx-vp9", "-b:v", "900k",
                        str(webm)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(webm), str(OUT / (p.stem + "_finish_codec.png"))],
                       check=True)
        webm.unlink()
        side = np.hstack([img, cv.imread(str(OUT / (p.stem + "_finish_codec.png")))])
        cv.imwrite(str(OUT / (p.stem + "_side.png")), side)


if __name__ == "__main__":
    main()
