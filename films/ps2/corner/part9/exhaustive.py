"""Run contact, plant, and wardrobe checks over the whole performance."""

import play as p, preflight as pf, numpy as np, json

p.setup(180, 0)
p.data()
for w in p.cast:
    pf.cast_eyes(w)
worst = {w: (0, 0) for w in "MGD"}
last = {}
for f in range(p.N):
    pf.blocking(p, f)
    for w in "MGD":
        if w in "MG" or "D" in p.cut[f]["visible"]:
            pf.costume(p, w, f)
            arms = p.arms(p.Batch(), w, f, p.curves[w][f], p.rows_at(f))
            if w in last and last[w][0] == f - 1:
                worst[w] = max(worst[w], (float(np.linalg.norm(arms[:, 2] - last[w][1], axis=1).max()), f))
            last[w] = f, arms[:, 2]
    if f % 200 == 0:
        print(f, flush=True)
print("Largest wrist displacement and frame", worst)
assert max(d for d, f in worst.values()) < 0.07, worst
print("PASS", p.N, "frames")
