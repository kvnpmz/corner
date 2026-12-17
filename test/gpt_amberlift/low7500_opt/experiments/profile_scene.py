import sys
import time
from pathlib import Path

import numpy as np

ORIG = Path("/workspace/test/gpt_amberlift/low7500")
sys.path.insert(0, str(ORIG / "src"))
import scene
from model import A, Mesh


def timed(fn, n=30):
    # warmup
    for i in range(5):
        fn(i / 30.0)
    t0 = time.perf_counter()
    for i in range(n):
        fn(i / 30.0)
    return (time.perf_counter() - t0) / n * 1000


def main():
    t = 1.234
    # whole animate
    def whole(t):
        m = Mesh()
        scene.animate(m, t)
        return m
    print("animate total", timed(whole))
    # snow
    def snow(t):
        m = Mesh()
        scene.snow(m, t)
        return m
    print("snow", timed(snow))
    def act(t):
        return scene.action(t)
    print("action", timed(act))
    a = scene.action(t)

    def mugf(t):
        m = Mesh()
        with m.at(a["cup"], a["cr"]):
            scene.mug(m, a["tilt"], 0.5)
        return m
    print("mug", timed(mugf))
    def charf(t):
        m = Mesh(compact=True)
        scene.character(m, t, a)
        return m
    print("character", timed(charf))
    def facef(t):
        m = Mesh(compact=True)
        scene.face(m, 0.2, 0.15, 3.0, 0.05)
        return m
    print("face", timed(facef))
    def coatf(t):
        m = Mesh(compact=True)
        scene.coat(m)
        return m
    print("coat", timed(coatf))
    def holdf(t):
        m = Mesh(compact=True)
        scene.hold(m)
        return m
    print("hold", timed(holdf))
    def loosef(t):
        m = Mesh(compact=True)
        scene.loose(m)
        return m
    print("loose", timed(loosef))
    def armsf(t):
        m = Mesh(compact=True)
        cup = a["cup"]
        cr = a["cr"]
        wrist = cup + cr @ [-0.123, 0.053, -0.032]
        scene.arm(m, [-0.184, 0.296 + a["lift"], 0.034 + a["lean"]], wrist, A([-0.63, -1.0, 0.38]))
        scene.arm(m, [0.181, 0.296 + a["lift"], 0.028 + a["lean"]], A([0.243, 0.049, 0.397]), A([0.6, -1.0, 0.34]))
        return m
    print("arms", timed(armsf))
    m = Mesh()
    scene.animate(m, t)
    for k, v in m.pack().items():
        print(f"batch {k:8s} verts {len(v):8d} tris {len(v)//3:8d} MB {v.nbytes/1e6:.2f}")


if __name__ == "__main__":
    main()
