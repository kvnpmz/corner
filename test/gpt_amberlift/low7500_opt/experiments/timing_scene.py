import sys
import time

import numpy as np

src = sys.argv[1]
sys.path.insert(0, src)
import scene
from model import Mesh


def timed(fn, n=30):
    for i in range(5):
        fn(i / 30.0)
    t0 = time.perf_counter()
    for i in range(n):
        fn(i / 30.0)
    return (time.perf_counter() - t0) / n * 1000


def main():
    print("animate total", timed(lambda t: scene.animate(Mesh(), t)))
    print("snow", timed(lambda t: scene.snow(Mesh(), t)))
    print("action", timed(lambda t: scene.action(t)))
    a = scene.action(1.234)
    def charf(t):
        m = Mesh(compact=True)
        scene.character(m, t, a)
        m.pack()
        return m
    print("character+pack", timed(charf))
    def mugf(t):
        m = Mesh()
        with m.at(a["cup"], a["cr"]):
            scene.mug(m, a["tilt"], 0.5)
        return m
    print("mug", timed(mugf))


if __name__ == "__main__":
    main()
