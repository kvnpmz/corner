"""Stage and draw the Part 15 look test: Marv and Gus at a table, in the V4 look.

`setup` paints and casts the registered men, builds the room and opens the engine's `look.Look`
with the episode's materials.  `draw` poses both men from their rows and returns one finished
frame.  The performance itself is in `acting.py`.
"""
import ctypes
import os
from pathlib import Path

import look
import model
import registry
import room
import roster
from characters import men
from model import Mesh

HERE = Path(__file__).resolve().parent
ENGINE = Path(os.environ["CORNER_ENGINE"]).resolve()
for module in (look, model, registry):
    assert Path(module.__file__).resolve().parent == ENGINE == HERE.parent / "engine", module
EPISODE = room.DEFINES + (HERE / "characters/episode.glsl").read_text()
GL_SAMPLE_SHADING = 0x8C36


def setup(width=720, samples=4):
    """Internal width, delivered width and multisampling of the light step."""
    make_cast()
    return open_stage(width, samples)


def make_cast(*, reuse_maps=False):
    """Prepare both men before the movie workers start. No GL calls here."""
    from concurrent.futures import ThreadPoolExecutor

    global cast
    signature = None
    if reuse_maps and not men.LIBRARY and not men.PLAIN and not os.getenv("CORNER_REPAINT"):
        from characters import map_cache

        signature = map_cache.signature(ENGINE, roster.order)
        materials = map_cache.load(signature)
        if materials is not None:
            cast = {k: registry.lookup(k).cast(k, materials[k]) for k in roster.order}
            return True
    men.shared()

    def build(key):
        module = registry.lookup(key)
        return module.cast(key, module.paint(key))

    with ThreadPoolExecutor(len(roster.order)) as pool:
        cast = dict(zip(roster.order, pool.map(build, roster.order), strict=True))
    men.maps.read.cache_clear()
    men.suit.brush.cache_clear()
    if signature:
        map_cache.save(signature, cast)
    return False


def open_stage(width, samples):
    global scope, fixed
    assert ENGINE == HERE.parent / "engine"
    scope = look.Look(width*3//2 if samples else width, deliver=width, samples=samples,
                      episode=EPISODE, samplers=men.SAMPLERS, tiled=not os.getenv("CORNER_UNTILED"))
    if samples:
        ctx = scope.ctx
        assert ctx.version_code >= 400 or "GL_ARB_sample_shading" in ctx.extensions
        gl = ctypes.CDLL("libGL.so.1")
        gl.glMinSampleShading.argtypes = (ctypes.c_float,)
        gl.glMinSampleShading.restype = None
        ctx.enable_direct(GL_SAMPLE_SHADING)
        gl.glMinSampleShading(1.0)
        assert ctx.error == "GL_NO_ERROR"
    men.upload(scope)
    still = Mesh()
    room.make(still)
    packed = still.pack()
    fixed = scope.upload(packed, compact=all((v[:, 11] == -10).all() for v in packed.values()))
    return scope


def data():
    import json
    import numpy as np
    from acting import camera
    from board import compose
    global B, N, shots, curves, cut, lenses, events
    events = json.loads((HERE / "performance.json").read_text())
    B = compose(events)
    shots, N = B["shots"], B["frames"]
    cut = [s for s in shots for _ in range(s["start"], s["end"])]
    lenses = [camera(f, shot) for f,shot in enumerate(cut)]
    curves = {k: np.array(v) for k,v in json.loads((HERE/"animation.json").read_text())["actors"].items()}


def rows(f):
    return {k: curves[k][f] for k in roster.order}


def render(f):
    from PIL import Image
    return Image.fromarray(draw(rows(f),f,lenses[f])[0])


def person(key, row, frame, batch_type=Mesh):
    """One man posed and drawn into his own batch."""
    module = registry.lookup(key)
    p = room.hooks(module.pose(row, frame))
    batch = batch_type()
    module.build(batch, cast[key], p)
    module.dress(batch, cast[key], p)
    return p, batch


def draw(rows, frame, camera, only=None, room_visible=True):
    layers, common, poses = prepare(rows, frame, only)
    if room_visible:
        layers.append(dict(draws=fixed))
    return scope.render(layers, camera, common), poses


def prepare(rows, frame, only=None, *, batch_type=Mesh):
    """CPU side of draw. Both men are always posed for the table shadows."""
    poses, layers = [], []
    for key in roster.order:
        p, batch = person(key, rows[key], frame, batch_type)
        poses.append(p)
        if only is None or key in only:
            layers.append(dict(mesh=batch.pack(), bind=cast[key].bind, uniforms=dict(anchor=p["S"], speech=p["talk"])))
    common = dict(cabin=2, mode=0, time=frame / 30, **room.uniforms(poses))
    return layers, common, poses
