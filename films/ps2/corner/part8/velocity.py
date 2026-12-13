from play import *
import sys

setup(180, 0)
data()
for k in sys.argv[1:]:
    s = next(s for s in shots if s["id"] == k)
    prev = None
    stats = []
    for f in range(s["start"], s["end"]):
        a = np.asarray(render(f), float)
        if prev is not None:
            stats.append((round(np.abs(a - prev).mean().item(), 2), f))
        prev = a
    print(k, min(stats), sorted(stats)[-4:], flush=True)
