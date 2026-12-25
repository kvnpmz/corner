"""Preserve the syllables either side of two long silences in Gus's reads."""
import numpy as np


def repair(key, name, raw):
    assert name == "oneBeat"
    left, right = {"threat": (40, 80), "embassy": (40, 52)}[key]
    i, j = left * 1600, right * 1600
    assert np.max(np.abs(raw[i:j])) < .014 * np.max(np.abs(raw))
    fade = np.linspace(0., 1., 240)
    return np.r_[raw[:i-240], raw[i-240:i]*(1.-fade)+raw[j-240:j]*fade, raw[j:]]
