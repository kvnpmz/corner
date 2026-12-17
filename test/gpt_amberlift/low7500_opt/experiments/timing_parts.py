import sys
import time

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500_opt/src")
import scene
from model import A, Mesh
from fast import emit, emit_rings_dynamic


def bench(label, fn, n=200):
    for _ in range(10):
        fn()
    t0 = time.perf_counter()
    for _ in range(n):
        fn()
    print(f"{label:24s} {(time.perf_counter()-t0)/n*1000*1000:8.1f} us")


t = 1.234
a = scene.action(t)
m = Mesh(compact=True)
R = a["r"]
tt = a["center"]
bench("_head_v", lambda: scene._head_v(m, R, tt, a["blink"], 0.2, 0.05))
for k in m.batches:
    m.batches[k].clear()
wrist = a["cup"] + a["cr"] @ [-0.123, 0.053, -0.032]
bench("arm1", lambda: scene.arm(m, [-0.184, 0.296 + a["lift"], 0.034 + a["lean"]], wrist, A([-0.63, -1.0, 0.38])))
m.batches["canvas"].clear()
m.batches["rib"].clear()
# cuff alone via arm? time _cuff_emit need e/hand; approximate call with wrist/shoulder e not needed? use dummy
bench("emit coat", lambda: emit(m, scene._COAT_T, R, tt))
bench("emit all templates", lambda: (
    emit(m, scene._EYE_T, R, tt),
    emit(m, scene._HAT_T, R, tt),
    emit(m, scene._COAT_T, R, tt),
    emit(m, scene._HOLD_T, R, tt),
    emit(m, scene._LOOSE_T, R, tt),
))
# character whole
def char():
    mm = Mesh(compact=True)
    scene.character(mm, t, a)
    return mm


bench("character", char)
