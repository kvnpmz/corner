"""Test adding a soft 540->720 upscale finish step on top of final frames."""
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import stage  # noqa: E402

draw = stage.build(1080)
raw = draw(0, post=False)
a = stage.finish_frame(raw, 0, 720)
cv.imwrite(str(ROOT / "study" / "finish_a.png"), a[:, :, ::-1])
f = a.astype(np.float32) / 255.0
small = cv.resize(f, (540, 960), interpolation=cv.INTER_AREA)
b = cv.resize(small, (720, 1280), interpolation=cv.INTER_LANCZOS4)
# mild re-sharpen + tiny grain after upscale
blur = cv.GaussianBlur(b, (0, 0), 1.2)
b = np.clip(b + 0.18 * (b - blur), 0, 1)
b = b * 255.0 + np.random.default_rng(7).standard_normal(b.shape[:2] + (1,)).astype(np.float32) * 1.3
cv.imwrite(str(ROOT / "study" / "finish_b.png"), np.uint8(np.clip(b, 0, 255))[:, :, ::-1])
print("saved finish_a/b")
