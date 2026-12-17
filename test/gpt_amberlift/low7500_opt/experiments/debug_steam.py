import sys
import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
import cv2 as cv
from scene import action
from model import ease, mix, sin

D = np.load("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
t = float(D["t"])
m = D["m"]
info = dict(cup=D["cup"], cr=D["cr"], up=float(D["up"]))


def project(m, p):
    a = p @ m[:, :3].T + m[:, 3]
    return a[..., :2] / a[..., 3:] * [0.5, -0.5] + 0.5


proj = lambda p: project(m, np.asarray(p))

from bench_grade_opt import action_vectors, steam_vec, US, AGE

ts = t - AGE
cup_prev, cr_prev, up_prev, _, _ = action_vectors(ts)

for j in range(2):
    qs = []
    alphas = []
    for u in np.arange(0.0, 1, 0.018):
        age = u * 0.76
        p = action(t - age)
        w = p["cup"] + p["cr"] @ [0.007 - 0.021 * j, 0.101, 0.0]
        now = info["cup"] + info["cr"] @ [0.007 - 0.021 * j, 0.101, 0.0]
        w = mix(w, now, 0.78)
        x = 0.008 * sin(t * 5 + u * 13 + j * 0.46) + 0.016 * sin(t * 4.2 - u * 10 + j * 0.51)
        w += [(x - 0.016 * u) * (0.4 + u), u * 0.232, 0.013 * sin(t * 4 + u * 18)]
        q = proj(w) * [270, 480]
        qs.append(q)
        alpha = (0.54 - j * 0.24) * (1 - u**1.4) * ease(u * 14) * (0.85 + 0.14 * sin(27 * u + t * 7.0))
        alpha *= 1 - 0.74 * info["up"] ** 4
        alphas.append(alpha)
    qs = np.array(qs)
    alphas = np.array(alphas)
    # vector
    off = np.array([0.007 - 0.021 * j, 0.101, 0.0])
    w = cup_prev + cr_prev @ off
    nowv = info["cup"] + info["cr"] @ off
    w = mix(w, nowv, 0.78)
    x = 0.008 * np.sin(t * 5 + US * 13 + j * 0.46) + 0.016 * np.sin(t * 4.2 - US * 10 + j * 0.51)
    w += np.stack([(x - 0.016 * US) * (0.4 + US), US * 0.232, 0.013 * np.sin(t * 4 + US * 18)], axis=1)
    qv = proj(w) * [270, 480]
    alphav = (0.54 - j * 0.24) * (1 - US**1.4) * ease(US * 14) * (0.85 + 0.14 * np.sin(27 * US + t * 7.0))
    alphav *= 1 - 0.74 * info["up"] ** 4
    print("j", j, "len", len(qs), len(qv), "q diff", np.abs(qs - qv).max(), "alpha diff", np.abs(alphas - alphav).max())
    idx = np.argmax(np.abs(qs - qv).max(1))
    print(" worst idx", idx, qs[idx], qv[idx], alphas[idx], alphav[idx])
    print(" int diff count", np.count_nonzero(np.int32(qs) != np.int32(qv)))
