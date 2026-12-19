"""Compiled playback. Episode staging owns setup and drawing. Never re-time here."""
from pathlib import Path

import numpy as np
import directed
import registry
import roster

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "engine"
assert Path(directed.__file__).resolve().parent == ENGINE


def data():
    global B, N, shots, cut, lenses, curves, columns, events, beats, silent
    scene = directed.load()
    B, events, beats = scene["shots"], scene["performance"], scene["beats"]
    N, shots = B["frames"], B["shots"]
    cut = [s for s in shots for _ in range(s["duration"])]
    lenses = [(np.array(r[1:4]), np.array(r[4:7]), r[7]) for r in scene["cameras"]["frames"]]
    animation = scene["animation"]
    columns, silent = animation["columns"], animation["silent"]
    curves = {k: np.array(v) for k, v in animation["actors"].items()}


def row(k, f):
    values = curves[k][f].copy()
    if silent[k][f]:
        values[columns.index("jaw")] = silent[k][f]
    return values


def rows(f):
    return {k: row(k, f) for k in curves}


def pose(k, f):
    import staging
    if hasattr(staging, "pose"):
        return staging.pose(k, f)
    return registry.lookup(k).pose(row(k, f), f)


def setup(width=720, samples=4):
    import staging
    return staging.setup(width, samples)


def render(f):
    import staging
    return staging.render(f)


def __getattr__(name):
    if name.startswith("__"):
        raise AttributeError(name)
    import staging
    return getattr(staging, name)
