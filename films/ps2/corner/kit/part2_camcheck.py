"""per-shot camera smoothness: max frame-to-frame speed ratio of travel and turn (raea flags > 2.0x)."""
import json, math, os
K = json.load(open(os.path.join(os.path.dirname(__file__), "..", "part2", "blocking.json")))
def ang(a, b):
    d = [y - x for x, y in zip(a["cam"], a["tgt"])]; e = [y - x for x, y in zip(b["cam"], b["tgt"])]
    n = math.hypot(*d) * math.hypot(*e); return math.acos(max(-1, min(1, sum(x * y for x, y in zip(d, e)) / n)))
bad = 0
for sh in K["shots"]:
    fs = K["frame"][sh["from"]:sh["from"] + sh["dur"]]
    v = [math.dist(fs[i]["cam"], fs[i - 1]["cam"]) for i in range(1, len(fs))]
    w = [ang(fs[i], fs[i - 1]) for i in range(1, len(fs))]
    r = lambda x, fl: max((max(x[i], x[i - 1]) / max(fl, min(x[i], x[i - 1])) if max(x[i], x[i - 1]) > fl else 1.0) for i in range(1, len(x)))
    rv, rw = r(v, 1e-5), r(w, 1e-5)
    bad += rv > 2 or rw > 2
    print("%s travel %.2fx turn %.2fx %s" % (sh["id"], rv, rw, "" if rv <= 2 and rw <= 2 else "<-- over 2x"))
print("shots over 2x:", bad)
