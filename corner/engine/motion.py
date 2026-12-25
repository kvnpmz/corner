"""Timing helpers for one value or a row of them. f is the frame being drawn."""

import numpy as np


def ease(f, a=0, b=1):
    """Smooth 0 to 1 between frames or named times a and b. ease(u) takes a fraction, held outside 0..1."""
    if isinstance(a, str) or isinstance(b, str):
        from directions import when
        a, b = when(a), when(b)
    t = min(1, max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def pulse(f, t, width=9):
    """A soft bump of 1 on frame t that falls to 0.37 at width frames either side."""
    return np.exp(-(((f - t) / width) ** 2))


def keys(f, ls):
    """Values on frame f from rows of (frame, value, ...), eased between rows and held outside them."""
    for a, z in zip(ls, ls[1:]):
        if f < z[0]:
            e = ease(f, a[0], z[0])
            return (1 - e) * np.array(a[1:]) + e * np.array(z[1:])
    return np.array(ls[-1][1:], float)


def mix(a, b, v):
    """Blend from a at v = 0 to b at v = 1."""
    return np.asarray(a) * (1 - v) + np.asarray(b) * v


def anchored(events):
    """A function that turns a line's ID and an offset into a frame, so gestures move with the voice."""
    times = {p["id"]: p["start"] for p in events}

    def mark(name, offset=0):
        return times[name] + offset

    return mark
