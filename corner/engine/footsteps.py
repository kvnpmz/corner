"""Footfalls from ensemble walk channels and dry mono soles at 48 kHz."""

import numpy as np
from scipy import signal

RATE = 48000


def contacts(walks, *, start=0):
    """Sorted (fractional frame, actor, side) from {actor: walk values}.

    A positive value lifts L, a negative one lifts R. Count arrival
    at zero once, even on a long hold or a change of signed zero.
    """
    cues = []
    for actor, values in walks.items():
        walk = np.asarray(values, dtype=float)
        if walk.ndim != 1 or not np.isfinite(walk).all():
            raise ValueError(f"invalid walk values for {actor}")
        a, b = walk[:-1], walk[1:]
        land = ((a > 0) & (b <= 0)) | ((a < 0) & (b >= 0))
        for i in np.flatnonzero(land):
            fraction = a[i] / (a[i] - b[i])
            cues.append((start + int(i) + float(fraction), actor, "L" if a[i] > 0 else "R"))
    return sorted(cues)


def shoe(rng, actor, *, frequency=None):
    """One mono step. Supply the body frequency in Hz for a new actor."""
    stretch = rng.uniform(0.86, 1.16)
    t = np.arange(round(RATE * stretch * rng.uniform(0.18, 0.255))) / (RATE * stretch)

    def band(lo, hi):
        sos = signal.butter(2, [lo, hi], btype="bandpass", fs=RATE, output="sos")
        y = signal.sosfilt(sos, rng.standard_normal(t.size))
        return y / np.std(y)

    if frequency is None:
        frequency = {"M": 190, "G": 233, "F": 304, "C": 292}[actor]
    body = frequency * rng.uniform(0.86, 1.14)
    r = rng.uniform(0.003, 0.008)
    pressure = (1 - np.exp(-t / r)) ** 1.6 * np.exp(-t / rng.uniform(0.031, 0.052))
    bottom = band(body * 0.50, body * 1.52)
    upper = band(325, rng.uniform(690, 1100))
    # A little sand moves with the leather. Its loudness is independent of weight.
    grain = band(rng.uniform(610, 1040), rng.uniform(1750, 3900))
    knots = np.linspace(0, t[-1], int(rng.integers(17, 44)))
    grit = np.interp(t, knots, rng.beta(1.7, 2.5, len(knots)))
    drag = np.exp(-0.5 * ((t - rng.uniform(0.025, 0.093)) / rng.uniform(0.019, 0.053)) ** 2)
    amount = rng.uniform(0.045, 0.20) * (1.45 if actor in ("F", "C") else 0.85)
    sole = pressure * (bottom + upper * rng.uniform(0.15, 0.45)) + amount * grain * grit * drag
    sole *= np.clip(np.minimum(t / 0.005, (t[-1] - t) / 0.03), 0, 1)
    return np.tanh(sole * 0.82)
