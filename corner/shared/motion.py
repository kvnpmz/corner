import numpy as np


def ease(f, a, b):
    t = min(1, max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def pulse(f, t, width=9):
    return np.exp(-(((f - t) / width) ** 2))


def keys(f, ls):
    for a, z in zip(ls, ls[1:]):
        if f < z[0]:
            e = ease(f, a[0], z[0])
            return (1 - e) * np.array(a[1:]) + e * np.array(z[1:])
    return np.array(ls[-1][1:], float)


def mix(a, b, v):
    return np.asarray(a) * (1 - v) + np.asarray(b) * v


def anchored(events):
    times = {p["id"]: p["start"] for p in events}

    def mark(name, offset=0):
        return times[name] + offset

    return mark
