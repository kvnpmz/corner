"""Compiled playback. Episode staging owns setup and drawing. Never re-time here."""
from pathlib import Path

import numpy as np
from PIL import Image
import castmaps
import directed
from model import Mesh
import registry
import roster

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1] / "engine"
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


def make_cast(*, reuse_maps=False):
    import staging
    global cast
    cast, reused = castmaps.build(roster.order, getattr(staging, "palette", None), reuse_maps=reuse_maps)
    if hasattr(staging, "fit"):
        for key, man in cast.items():
            staging.fit(key, man)
    return reused


def person(k, f, batch_type=Mesh):
    import staging
    p, batch = pose(k, f), batch_type()
    module = registry.lookup(k)
    module.build(batch, cast[k], p)
    module.dress(batch, cast[k], p)
    if hasattr(staging, "details"):
        staging.details(k, batch, p)
    return p, batch


def prepare(f, batch_type=Mesh):
    """CPU only. Custom blocking may return extra layers and per-frame uniforms."""
    import staging
    if hasattr(staging, "prepare"):
        return staging.prepare(f, batch_type)
    layers = []
    for k in cut[f]["visible"]:
        _, batch = person(k, f, batch_type)
        layers.append(dict(mesh=batch.pack(), bind=getattr(cast[k], "bind", {})))
    return layers


def setup(width=720, samples=4):
    import staging
    make_cast()
    return staging.stage(width, samples)


def render(f):
    import staging
    return Image.fromarray(staging.draw(f, prepare(f), readback=None))


def __getattr__(name):
    if name.startswith("__"):
        raise AttributeError(name)
    import staging
    return getattr(staging, name)
