import play as p
import numpy as np

p.setup(180, 0)
p.data()
for w in p.cast:
    lengths = []
    counts = []
    for f in [
        0,
        65,
        111,
        123,
        210,
        321,
        623,
        740,
        793,
        878,
        932,
        958,
        985,
        1015,
        1032,
        1045,
        1060,
        1111,
        1336,
        1534,
        1630,
        1710,
    ]:
        b = p.Batch()
        arms = p.person(b, w, f)
        counts.append(sum(i.size // 3 for _, indices, _ in b.parts.values() for i in indices))
        lengths.append((round(float(np.linalg.norm(arms[:, 2] - arms[:, 0], axis=1).max()), 3), f))
    print(w, min(counts), max(counts), sorted(lengths)[-3:])
for w in "GX":
    print(w, p.curves[w][-1], p.eye(p.curves[w][-1]))
for w in "MG":
    a = np.stack([p.step(w, f)[1] for f in range(230)])
    print(w, np.max(abs(np.diff(a, axis=0)), axis=(0, 1)))
