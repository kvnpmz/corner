import sys; sys.path.insert(0, '/workspace/test/inkwell/src')
import numpy as np, collections
import mh, character as C
v, vt, fv, ft = C.shaped()
cands = collections.defaultdict(set)
for f, t in zip(fv, ft):
    for a, b in zip(f, t): cands[a].add(b)
lo = mh.Proxy(C.LOWPOLY)
errs = []; ys = []
for f, t in zip(lo.fv, lo.ft):
    for a, b in zip(f, t):
        target = lo.vt[b]
        pred = np.zeros(2)
        for k in range(3):
            ref = lo.idx[a, k]; w = lo.w[a, k]
            if w == 0: continue
            cs = np.array([vt[c] for c in cands[ref]]) if cands[ref] else np.array([[np.nan, np.nan]])
            best = cs[np.argmin(np.abs(cs - target).sum(1))]
            pred += w * best
        errs.append(np.abs(pred - target).max()); ys.append(v[lo.idx[a, 0], 1])
errs = np.array(errs); ys = np.array(ys)
print('all corners: median %.4f p95 %.4f p99 %.4f max %.4f' % (np.median(errs), np.percentile(errs, 95), np.percentile(errs, 99), errs.max()))
head = ys > np.percentile(v[:, 1], 88)
print('head corners: n %d median %.4f p95 %.4f max %.4f' % (head.sum(), np.median(errs[head]), np.percentile(errs[head], 95), errs[head].max()))
