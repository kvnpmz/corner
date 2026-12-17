from functools import lru_cache

import cv2 as cv

from model import Rng, ease, mix, np, sat, sin
from scene import action


@lru_cache(None)
def falloff(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (1 - 0.21 * ((x / w - 0.49) ** 2 + (y / h - 0.48) ** 2) ** 1.24 * 3.35).astype("f")[:, :, None]


def steam(a, t, proj, info):
    # Advect the two wisps from past rim positions, then diffuse them on a coarse grid.
    m = np.zeros((480, 270), np.float32)
    for j in range(2):
        path = []
        for u in np.arange(0.0, 1, 0.018):
            age = u * 0.76
            p = action(t - age)
            w = p["cup"] + p["cr"] @ [0.007 - 0.021 * j, 0.101, 0.0]
            now = info["cup"] + info["cr"] @ [0.007 - 0.021 * j, 0.101, 0.0]
            w = mix(w, now, 0.78)
            x = 0.008 * sin(t * 5 + u * 13 + j * 0.46) + 0.016 * sin(t * 4.2 - u * 10 + j * 0.51)
            w += [(x - 0.016 * u) * (0.4 + u), u * 0.232, 0.013 * sin(t * 4 + u * 18)]
            q = proj(w) * [270, 480]
            path.append(q)
            if len(path) > 1:
                alpha = (
                    (0.54 - j * 0.24)
                    * (1 - u**1.4)
                    * ease(u * 14)
                    * (0.85 + 0.14 * sin(27 * u + t * 7.0))
                )
                alpha *= 1 - 0.74 * info["up"] ** 4
                cv.line(m, tuple(np.int32(path[-2])), tuple(np.int32(q)), alpha, 2 + int(u * 4))
    m = cv.GaussianBlur(m, (0, 0), 1.38) + cv.GaussianBlur(m, (0, 0), 4.7) * 0.4
    return cv.resize(m, (a.shape[1], a.shape[0]))[:, :, None]


def grade(a, t, proj, info):
    h, w = a.shape[:2]
    a = mix(a, np.float32([1.0, 0.885, 0.737]), steam(a, t, proj, info))
    # Diffusion, shoulder rolloff, edge falloff.
    glow = cv.resize(np.maximum(0, a - 0.62), (180, 320), interpolation=cv.INTER_AREA)
    emission = cv.GaussianBlur(glow, (0, 0), 4.4) * 0.41 + cv.GaussianBlur(glow, (0, 0), 15) * 0.68
    a += cv.resize(emission, (w, h))
    a *= falloff(h, w)
    lum = cv.cvtColor(a, cv.COLOR_RGB2GRAY)
    a = 0.906 * a + 0.094 * lum[:, :, None]
    a = (a - 0.35) * 1.043 + 0.338 + np.float32([0.001, -0.002, 0.012])
    a = np.minimum(a, 0.83) + 0.181 * (1 - np.exp(-np.maximum(a - 0.83, 0.0) * 6.6))
    a = cv.GaussianBlur(a, (0, 0), 0.73 * w / 720)
    grain = Rng(900 + int(t * 12)).standard_normal((640, 360), dtype="f")
    a += cv.resize(grain, (w, h))[:, :, None] * 0.0048
    return np.uint8(sat(a) * 255 + 0.5)
