import sys
import time
from pathlib import Path

ORIG = Path("/workspace/test/gpt_amberlift/low7500")
sys.path.insert(0, str(ORIG / "src"))
import cv2 as cv
import numpy as np
import render


def main():
    draw = render.build(1080)
    # warmup
    for i in range(3):
        draw(i / 30.0)
    for th in [1, 2, 4, 6, 8, 12, 0]:
        cv.setNumThreads(th)
        n = 8
        t0 = time.perf_counter()
        for i in range(n):
            img = draw((i + 1) / 30.0)
            cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA)
        dt = (time.perf_counter() - t0) / n * 1000
        print(f"threads set={th} actual={cv.getNumThreads()} time {dt:.2f} ms/frame", flush=True)
    cv.setNumThreads(1)


if __name__ == "__main__":
    main()
