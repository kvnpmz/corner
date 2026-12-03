import wave, sys, numpy as np
def runs_zero(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.int32)
    z = (a == 0)
    # run lengths
    d = np.diff(np.concatenate(([0], z.view(np.int8), [0])))
    starts = np.where(d == 1)[0]; ends = np.where(d == -1)[0]
    lens = (ends - starts) / float(sr)
    return sr, len(a)/float(sr), lens.max() if len(lens) else 0.0, float(z.mean()), lens
for p in sys.argv[1:]:
    sr, dur, mx, frac, lens = runs_zero(p)
    big = np.sort(lens)[-5:][::-1]
    print("%-28s sr=%d dur=%.3f maxzero=%.3fs zerofrac=%.2f%% top5=%s" % (p.split('/')[-1], sr, dur, mx, 100*frac, np.round(big,3)))
