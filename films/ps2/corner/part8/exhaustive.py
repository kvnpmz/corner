"""Sweep the live wedding meshes. Log discontinuities in the hands for review."""

import play as p, preflight, numpy as np
from hypothesis import strategies as st

p.data()
p.cast = {w: p.Actor(w) for w in "MG"}
real = p.person
last = {}
moves = []


def record(b, w, f):
    a = real(b, w, f)
    if w in last:
        v = np.linalg.norm(a[:, :, :] - last[w], axis=2)
        if v[:, 2].max() > 0.069:
            moves.append((round(float(v[:, 2].max()), 4), w, f))
    last[w] = a
    return a


p.person = record
_, check = preflight.properties(p, st)["wardrobe.wedding"]
for f in range(p.N):
    try:
        check(f)
        preflight.blocking(p, f)
    except AssertionError as e:
        print("fail", f, str(e), flush=True)
        raise
print(p.N * 2, "suit checks passed")
print("wrist distances above 69 mm", sorted(moves, reverse=True))
