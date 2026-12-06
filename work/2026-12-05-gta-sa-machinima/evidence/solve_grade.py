"""solve_grade.py - grade helpers shared by the evidence scripts.

The film's grade is #FFB877 soft-lighted over the frame at 12 % (src/grade.py).  This file
inverts it: for a hex you want in the FINISHED frame, pre_hex() gives the value the engine
must render, so unlit surfaces (sky cards) and albedo solves both work in pre-grade space.
"""
import numpy as np

TINT = np.array([255.0, 184.0, 119.0]) / 255.0  # #FFB877
A = 0.12


def softlight(v, g):
    d = np.where(v < 0.25, ((16 * v - 12) * v + 4) * v, np.sqrt(np.clip(v, 0, None)))
    return np.where(g <= 0.5, v - (1 - 2 * g) * v * (1 - v), v + (2 * g - 1) * (d - v))


def pre_channel(target, tint):
    lo, hi = 0.0, 1.0
    for _ in range(64):
        mid = (lo + hi) / 2
        v = (1 - A) * mid + A * softlight(np.array(mid), np.array(tint))
        if v < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def pre_hex(hex_str):
    h = hex_str.lstrip("#")
    tgt = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    out = [pre_channel(tgt[i], TINT[i]) for i in range(3)]
    return "#%02X%02X%02X" % tuple(round(v * 255) for v in out)


def srgb_to_lin(c):
    c = np.asarray(c, float)
    if c.max() > 1.0:
        c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


if __name__ == "__main__":
    for t in ("#46423C", "#9C8B74", "#DFC29B", "#DCD3C1", "#3F5675", "#9C6642"):
        print(t, "->", pre_hex(t))
