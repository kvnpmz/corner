"""The ready-made stage: sets, light, people, props, the pink coupe and their soft shadows, drawn from one call."""

import sys
from pathlib import Path

import numpy as np

import business
from ensemble import men
from model import Mesh

PEOPLE = Path("library/vehicles/pink_coupe/v1/actors.glsl")
STAGE = Path(__file__).with_name("studio.glsl")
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
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) { return stagePaint(id,c,n,v,loc); }
"""

LIGHTS = {
    # cool falls on every surface and warm on those that face the sun. haze is a colour and how much of it hides what is far
    # away, starting and ending at the two distances in metres of far. sky is the empty background and car tints the coupe.
    # With street=1 the houses opposite shade the lower walls.
    "day": dict(cool=(.58, .60, .69), warm=(.70, .52, .32), sun=(-.6, .68, .42), haze=(.82, .70, .60, .5), far=(6, 55),
                sky=(.55, .71, .87), car=(1, 1, 1), street=0),
    "street": dict(cool=(.58, .60, .69), warm=(.70, .52, .32), sun=(-.6, .68, .42), haze=(.82, .70, .60, .5), far=(6, 55),
                   sky=(.55, .71, .87), car=(1, 1, 1), street=1),
    "evening": dict(cool=(.40, .39, .62), warm=(.69, .44, .37), sun=(.92, .38, -.55), haze=(.70, .40, .41, .6), far=(4, 50),
                    sky=(.80, .47, .42), car=(1.04, .93, .98), street=0),
    "night": dict(cool=(.30, .32, .57), warm=(.45, .36, .25), sun=(-.5, 1, .32), haze=(.06, .083, .18, .6), far=(5, 40),
                  sky=(.06, .083, .18), car=(.87, .75, 1.02), street=0),
    "inside": dict(cool=(.63, .565, .595), warm=(.47, .42, .34), sun=(-.6, .8, .38), haze=(0, 0, 0, 0), far=(1, 2),
                   sky=(.21, .24, .35), car=(1, 1, 1), street=0),
}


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


def lit(light):
    """Uniforms for one light: a name from LIGHTS, or a dictionary like those in it."""
    if isinstance(light, str):
        if light not in LIGHTS:
            raise ValueError(f"choose a light from {', '.join(LIGHTS)}, not {light}")
        light = LIGHTS[light]
    sun = np.asarray(light["sun"], float)
    return dict(stageCool=light["cool"], stageWarm=light["warm"], stageSun=tuple(sun/np.linalg.norm(sun)), stageCar=light["car"],
                stageHaze=light["haze"], stageAir=(*light["far"], light["street"])), tuple(light["sky"])


def plain(mesh, number):
    """Pack a mesh and give every surface without a material number this one."""
    packed = dict(mesh.pack() if hasattr(mesh, "pack") else mesh)
    for name, vertices in packed.items():
        bare = vertices[:, 11] == 0
        if bare.any():
            packed[name] = vertices = vertices.copy()
            vertices[bare, 11] = number
    return packed


class Garage:
    """The coupe on the graphics card. It is built again only when it moves, steers or opens."""

    def __init__(self, scope):
        import pink_coupe
        self.coupe, self.scope, self.key, self.draws = pink_coupe, scope, None, []
        view = scope.ctx.texture((scope.w, scope.h), 4, dtype="f2")
        scope.atlas["coupe_interior"] = view
        self.inside = scope.ctx.framebuffer([view])
        width, height = (scope.small or scope.final)[0].size
        self.unread = scope.ctx.buffer(reserve=4*width*height)
        self.panes = {name for name in pink_coupe.RIG["parts"] if name.startswith("glass_")}

    def park(self, controls=None, pos=(0, 0, 0), rot=None, omit=(), glass=.84, shadow=.74):
        """The layer of the body, the layer of the windows or None, and the uniforms of the shadow."""
        controls = controls or self.coupe.Controls()
        rot = np.eye(3) if rot is None else np.asarray(rot, float)
        self.pos = pos = np.asarray(pos, float)
        key = controls, pos.tobytes(), rot.tobytes(), frozenset(omit), bool(glass)
        if key != self.key:
            for draws in self.draws:
                self.scope.release(draws)
            others = set(self.coupe.RIG["parts"]) - self.panes
            self.draws = [self.scope.upload(self.coupe.layers(controls, cast="", pos=pos, rot=rot, omit=hidden.union(omit))[0]["mesh"])
                          for hidden in ([self.panes, others] if glass else [self.panes])]
            self.key = key
        turn = np.arctan2(rot[0, 2], rot[2, 2])
        return (dict(draws=self.draws[0], uniforms=dict(cabin=0, coupeTransmission=0.)),
                dict(draws=self.draws[1], uniforms=dict(cabin=0, coupeTransmission=float(glass)), bind=dict(coupeView="coupe_interior")) if glass else None,
                dict(carAt=(*pos, shadow), carTurn=(np.sin(turn), np.cos(turn))))

    def in_sight(self, camera):
        """Whether any of the coupe can be in the picture. With everything open it reaches 2.6 metres from its middle."""
        eye, aim, lens = np.asarray(camera[0], float), np.asarray(camera[1], float), camera[2]
        ahead, way = (aim - eye)/np.linalg.norm(aim - eye), self.pos + [0, .6, 0] - eye
        corner = np.arctan(1.15*np.tan(np.radians(lens/2)))      # from the middle of an upright picture to its corner
        along = way @ ahead
        return np.linalg.norm(way - along*ahead)*np.cos(corner) - along*np.sin(corner) < 2.6

    def look_in(self, layers, *view):
        """Draw what is behind the windows for them to show. Nobody waits for this picture or reads it."""
        self.scope.render(layers, *view, readback=self.unread)
        self.scope.ctx.copy_framebuffer(self.inside, self.scope.out)


def scene(sets, *, light="day", shadows=True, car=None, moving=None, extra=None, paint=None, values=None, maps=None, upload=()):
    """stage, prepare, draw for staging.py, from what the film brings. Leave out what it doesn't need.

    sets     a function that builds the set, or one for each "set" of the shots: {"bank": bank, "street": street}
    light    day, street, evening, night or inside, a changed copy of one from LIGHTS, or one for each set: {"bank": "inside"}
    car      the pink coupe: True at the origin, dict(pos=(0, 0, 3), rot=ry(90)) elsewhere, with controls=pink_coupe.Controls(...),
             omit=("glass_L",) for an open window, glass=False for no windows and shadow=0 for none. Also one for each set,
             or a function of the frame that gives any of these, or None while there is no car
    moving   moving(mesh, f) draws what else moves, besides the people and PROPS
    extra    extra(f) gives soft shadows for props and furniture. People have theirs unless shadows=False
    paint    a .glsl file beside staging.py with an episode() of the film's own. It hands what it doesn't paint to stagePaint
    values   values(f) gives the uniforms of that paint
    maps     maps() returns pictures by name, such as signs from lettering, to use as materials
    upload   functions that load other pictures, such as [street_life.upload]
    """
    import look
    import play

    sets = sets if isinstance(sets, dict) else {None: sets}
    if car:
        import pink_coupe  # noqa: F401  (from here on the film needs the coupe in assets.json)
    if isinstance(light, dict) and "cool" not in light:
        if light.keys() - sets.keys():
            raise ValueError(f"there is a light but no set for {', '.join(map(str, light.keys() - sets.keys()))}")
        lights = {name: lit(light.get(name, "day")) for name in sets}
    else:
        lights = dict.fromkeys(sets, lit(light))
    if isinstance(car, dict) and car and car.keys() <= sets.keys():
        places = car
        car = lambda f: places.get(play.cut[f]["set"])      # noqa: E731
    scope = garage = None
    fixed = {}

    def stage(width, samples):
        nonlocal scope, garage
        if lost := {shot["set"] for shot in play.shots} - sets.keys() if None not in sets else ():
            raise ValueError(f"shots play in {', '.join(sorted(name or 'no set' for name in lost))}, but scene() has only {', '.join(sets)}")
        coupe, pistol = sys.modules.get("pink_coupe"), sys.modules.get("marv_pistol")
        source = ["#define COUPE\n", (coupe.HERE/"coupe.glsl").read_text()] if coupe else []
        source += [PEOPLE.read_text(), SHADOWS, STAGE.read_text()]
        source += [PAINT if paint is None else paint if "episode(" in str(paint) else (play.HERE/paint).read_text()]
        scope = play.scope = look.Look(width, samples=samples, samplers=coupe.SAMPLERS if coupe else men.SAMPLERS,
                                       episode="".join(source), once=samples == 4)
        for asset in filter(None, (coupe, men, pistol)):
            asset.upload(scope)
        for load in upload:
            load(scope)
        if maps:
            scope.maps(maps())
        garage = Garage(scope) if car else None
        fixed.update((name, scope.upload(plain(build(), 30))) for name, build in sets.items())
        return scope

    def prepare(f, batch_type=Mesh):
        layers, spots = [], list(extra(f) or ()) if extra else []
        others = [k for k in play.cast if k not in ("M", "G")]
        for k in play.cut[f]["visible"]:
            p, mesh = play.person(k, f, batch_type)
            layers.append(dict(mesh=mesh.pack(), bind=play.cast[k].bind,
                               uniforms=dict(cabin=2, artist=["M", "G", *others].index(k), anchor=p["S"], speech=float(p["talk"]))))
            if shadows:
                spots.extend(under(p))
        props = business.draw(batch_type(), f)
        if moving:
            moving(props, f)
        props = plain(props, 31)
        if props:
            layers.append(dict(mesh=props, uniforms=dict(cabin=0)))
        return [dict(uniforms=dict(cabin=0, **shades(spots))), *layers]

    def draw(f, layers, *, readback=None):
        place = None if None in sets else play.cut[f]["set"]
        common, sky = lights[place]
        common = dict(common, time=f/30, carAt=(0, 0, 0, 0), carTurn=(0, 1), **(values(f) or {} if values else {}))
        view = play.lenses[f], common, sky
        layers = [dict(layers[0], draws=fixed[place]), *layers[1:]]
        parked = car(f) if callable(car) else car
        if parked:
            body, windows, shade = garage.park(**({} if parked is True else parked))
            common.update(shade)
            layers.append(body)
            if windows and garage.in_sight(play.lenses[f]):
                garage.look_in(layers, *view)
                layers.append(windows)
        return scope.render(layers, *view, readback=readback)

    return stage, prepare, draw
