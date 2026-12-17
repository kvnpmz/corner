import cProfile
import pstats
import sys
from pathlib import Path

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
import scene
from model import Mesh


def run():
    t = 1.234
    a = scene.action(t)
    for i in range(100):
        m = Mesh(compact=True)
        scene.character(m, t, a)
        m.pack()


pr = cProfile.Profile()
pr.enable()
run()
pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats(35)
