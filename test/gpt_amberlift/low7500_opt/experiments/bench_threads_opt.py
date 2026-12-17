import sys
import time
from pathlib import Path

ROOT = Path("/workspace/test/gpt_amberlift/low7500_opt")
sys.path.insert(0, str(ROOT / "src"))
import cv2 as cv
import numpy as np
import render


def main():
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1080
    model = sys.argv[2] if len(sys.argv) > 2 else "single"
    draw = render.build(w)
    if model == "crowd":
        base = render.scene.animate
        render.scene.snow = lambda *args: None

        def stage(mesh, t):
            a = base(mesh, t)
            for i in range(1, 12):
                actor = render.Mesh(compact=True)
                ti = (t + 0.47 * i) % 5
                with actor.at([(0.5 * (i % 4) - 0.75), 0.17 * (i // 4), -0.25 * (i // 4)]):
                    render.scene.character(actor, ti, render.scene.action(ti))
                for k, batch in actor.pack().items():
                    mesh.batches[k].append(batch)
            return a

        render.scene.animate = stage
        cam = (render.A([-0.5, 0.51, 2.87]), render.A([-0.10, 0.26, 0.12]), 52.0)
        render.camera = lambda t: cam
    for i in range(3):
        draw(i / 30.0)
    for th in [1, 2, 4, 6, 8, 12]:
        cv.setNumThreads(th)
        n = 5
        t0 = time.perf_counter()
        for i in range(n):
            img = draw((i + 1) / 30.0)
            out = cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA)
        dt = (time.perf_counter() - t0) / n * 1000
        print(f"threads set={th} actual={cv.getNumThreads()} time {dt:.2f} ms/frame", flush=True)


if __name__ == "__main__":
    main()
