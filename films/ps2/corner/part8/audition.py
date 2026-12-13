from sound import *
from itertools import groupby

rows = []
for r in json.load(open("out/part8/audition.json")):
    x = wav(r["path"])
    y = x[: len(x) // 480 * 480].reshape(-1, 480)
    gaps = []
    for key, g in groupby(enumerate(abs(y).max(1) < 0.013 * abs(x).max()), lambda t: t[1]):
        i = [a for a, b in g]
        if key and len(i) > 7:
            gaps.append([i[0], i[-1] + 1])
    hz = []
    for j in range(0, len(x) - 1920, 480):
        v = x[j : j + 1920]
        if np.std(v) < np.std(x) * 0.44:
            continue
        a = sig.correlate(v, v, method="fft")[1919:]
        k = a[140:690].argmax() + 140
        if a[k] / a[0] > 0.29:
            hz.append(rate / k)
    pitch = np.round(np.percentile(hz or [0], [10, 50, 90])).astype(int).tolist()
    print(r["id"], r["take"], r["sha256"][:6], len(y), pitch, gaps, Path(r["path"]).name if gaps else "")
    rows.append(dict(**r, trimCentiseconds=len(y), pitch=pitch, rests=gaps))
dump("out/part8/analysis.json", rows)
