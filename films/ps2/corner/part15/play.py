"""Part 15, Open Channel. One render surface, three independently lit sets."""
import os
from pathlib import Path

import look
import model
import registry
import room, locations
from characters import formal
import roster
from characters import men
from model import Mesh

HERE = Path(__file__).resolve().parent
ENGINE = roster.ENGINE
for module in (look, model, registry):
    assert Path(module.__file__).resolve().parent == ENGINE, module
# The renderer passes the actual tag into its portrait / throat blend.
# Reuse the live function with the local face offset so both neck rings still match.
light=(ENGINE/"light.glsl").read_text()
face=light[light.index("vec3 face("):light.index("// An episode may paint")].strip()
EPISODE=face.replace("vec3 face(","vec3 portrait21(").replace("tag-1.","tag-21.")+"\n"+(HERE/"characters/episode.glsl").read_text()


def setup(width=720, samples=4):
    """Delivered width and multisampling of the light step. The frame is lit at the delivered size."""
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
            for k in "MG": formal.fit(cast[k])
            return True
    men.shared()

    def build(key):
        module = registry.lookup(key)
        man=module.cast(key,module.paint(key))
        return formal.fit(man) if key in "MG" else man

    with ThreadPoolExecutor(len(roster.order)) as pool:
        cast = dict(zip(roster.order, pool.map(build, roster.order), strict=True))
    men.maps.read.cache_clear()
    men.suit.brush.cache_clear()
    if signature:
        map_cache.save(signature, cast)
    return False


def open_stage(width, samples):
    """With four samples each pixel is shaded once and reads its painted maps at the four sample points."""
    global scope, fixed
    scope = look.Look(width, deliver=width, samples=samples, episode=EPISODE, samplers=men.SAMPLERS,
                      tiled=not os.getenv("CORNER_UNTILED"), once=samples == 4)
    men.upload(scope)
    fixed={k:scope.upload(locations.build(k)) for k in ("hall","bath","desk","room")}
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
    p = module.pose(row, frame)
    if key!="M": p=room.hooks(p)
    batch = batch_type()
    module.build(batch, cast[key], p)
    module.dress(batch, cast[key], p)
    return p, batch


def draw(rows, frame, camera, only=None, room_visible=True):
    layers, common, poses = prepare(rows, frame, only)
    if room_visible:
        layers.append(dict(draws=fixed[cut[frame]["set"]]))
    return scope.render(layers, camera, common), poses


def prepare(rows, frame, only=None, *, batch_type=Mesh):
    """Mesh work also runs in forked workers, before any graphics context exists."""
    from motion import pulse
    scene=cut[frame]["set"]
    poses, layers = [], []
    for key in cut[frame]["visible"] if only is None else only:
        p,batch=person(key,rows[key],frame,batch_type)
        poses.append(p)
        mesh=batch.pack()
        for name,vertices in mesh.items():
            tags=vertices[:,11]
            # Hand off standard material classes to the local lighting pass.
            tags[(tags>=0)&(tags<10)]+=20
        layers.append(dict(mesh=mesh,bind=cast[key].bind,uniforms=dict(anchor=p["S"],speech=p["talk"],artist="MGO".index(key))))
    m=Mesh()
    locations.motion(m,frame,scene)
    if m.batches: layers.append(dict(mesh=m.pack()))
    surge=max(pulse(frame,f,w) for f,w in [(151,8),(178,7),(342,8),(511,6),(523,8),(763,5),(1137,7),(1370,4)])
    common=dict(cabin=2,mode=0,time=frame/30,place={"hall":0,"bath":1,"desk":2,"room":2}[scene],surge=surge)
    return layers,common,poses
