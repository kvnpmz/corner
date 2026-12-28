"""Set up one painted set, the cast and cue props. Optional soft shadows on horizontal surfaces tagged spec=30."""

from pathlib import Path

import numpy as np

import business
from ensemble import men
from model import Mesh

PEOPLE = Path("library/vehicles/pink_coupe/v1/actors.glsl")
LIMIT = 32
SHADOWS = """
uniform int shadeCount;
uniform vec4 shadeAt[32], shadeShape[32];
float contactShade(vec3 p) {
    float light=1.;
    for (int i=0; i<shadeCount; ++i) {
        vec3 d=p-shadeAt[i].xyz;
        vec4 shape=shadeShape[i];
        vec2 q=mat2(shape.w,shape.z,-shape.z,shape.w)*d.xz;
        float height=smoothstep(-.18,0.,d.y)*(1.-smoothstep(.005,.04,d.y));
        light*=1.-shadeAt[i].w*height*zone(q,vec2(0.),shape.xy);
    }
    return max(.18,light);
}
"""
PAINT = """
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id>=10 && id<30) return seated(id,c,n,v,loc);
    if (id==30 && n.y>.8) c*=contactShade(pos);
    return 0;
}
"""


def shadow(at, radii, strength=.55, turn=0):
    """Soft shadow beneath a world point, radii in metres along X and Z, heading in degrees."""
    x, y, z = at
    w, d = radii
    if not (np.isfinite([x, y, z, w, d, strength, turn]).all() and min(w, d) > 0 and 0 <= strength <= 1):
        raise ValueError("give a shadow two positive radii and strength from 0 to 1")
    a = np.radians(turn)
    return (x, y, z, strength), (w, d, np.sin(a), np.cos(a))


def under(pose):
    """Follow the soles and a seated actor's weight. A lifted foot casts a fainter shadow."""
    for side in ("foot.L", "foot.R"):
        turn = pose["R"][side]
        at = pose["P"][side] + turn @ [0., -.092, .065]
        yield shadow(at, (.096, .17), .64, np.degrees(np.arctan2(turn[0, 2], turn[2, 2])))
    if pose.get("sit", 0) > 0:
        yield shadow(pose["P"]["root"] - [0, .118, 0], (.28, .24), .58*pose["sit"])


def shades(spots):
    """Uniforms for SHADOWS in a custom episode shader. Call contactShade(pos) on the receiving surface."""
    rows = list(spots)
    if len(rows) > LIMIT:
        raise ValueError(f"choose at most {LIMIT} contact shadows per picture")
    pad = [(0., 0., 0., 0.)] * (LIMIT - len(rows))
    return dict(shadeCount=len(rows), shadeAt=[a for a, _ in rows] + pad, shadeShape=[s for _, s in rows] + pad)


def scene(build, *, shadows=False, extra=None, maps=None):
    """stage, prepare, draw for staging.py. build() makes the set mesh, extra(frame) gives prop or furniture shadows.

    maps() returns pictures by name, such as signs from lettering, for the set and the props to use as materials.
    """
    import look
    import play

    scope = walls = None

    def stage(width, samples):
        nonlocal scope, walls
        scope = look.Look(width, samples=samples, samplers=men.SAMPLERS,
                          episode=PEOPLE.read_text() + SHADOWS + PAINT, once=samples == 4)
        men.upload(scope)
        if maps:
            scope.maps(maps())
        walls = scope.upload(build().pack())
        return scope

    def prepare(f, batch_type=Mesh):
        layers, spots = [], []
        for k in play.cut[f]["visible"]:
            p, mesh = play.person(k, f, batch_type)
            artist = {"M": 0, "G": 1}.get(k, 2)
            layers.append(dict(mesh=mesh.pack(), bind=play.cast[k].bind,
                               uniforms=dict(cabin=2, artist=artist, anchor=p["S"], speech=float(p["talk"]))))
            if shadows:
                spots.extend(under(p))
        if extra:
            spots.extend(extra(f))
        props = business.draw(batch_type(), f).pack()
        if props:
            layers.append(dict(mesh=props, uniforms=dict(cabin=0)))
        return [dict(uniforms=dict(cabin=0, **shades(spots))), *layers]

    def draw(f, layers, *, readback=None):
        room = dict(layers[0], draws=walls)
        return scope.render([room, *layers[1:]], play.lenses[f], dict(time=f/30), readback=readback)

    return stage, prepare, draw
