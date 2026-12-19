"""Hard Boiled on the bus, at the curb and in the coupe. The compiled performance comes from play.

Each shot names its place in `set`: bus, curb or car. `prepare` builds the cast and everything
that moves on worker processes. `draw` adds the uploaded sets on the main process and renders,
through the windscreen in two passes where the shot looks in at the riders.
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from model import A, Mesh, ry

import coupe
import grove
import look
import marv_pistol
import play
from ensemble import men

import acting
import bus
import gun
import layout
import props
import story
import street

palette = men
HERE = Path(__file__).resolve().parent
WASH = 0.85
ARTIST = {"M": 0, "G": 1, "E": 2}
PLACE = {"car": 0, "bus": 1, "curb": 2}
GLASS = {"ride", "stung", "dash", "warn", "end"}  # shots that look in through the windscreen
INSIDE = {"crack"}  # shots from inside the cabin
OPEN_SKY = {"insert"}  # nothing but the pistol and the sky
SEES_DOOR = {"curb", "last", "throw", "burst", "hold", "pull"}  # shots that see into the bus
KEY_AZIMUTH = np.degrees(np.arctan2(-0.92, 0.44))  # where the series' key light sits in its own frame
IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
# Which way the key light reaches each place, as a compass angle about Y (0 from +Z, 90 from +X).
KEY_FROM = {"bus": 67.0, "curb": -16.0, "car": KEY_AZIMUTH}
NOSTRIL = A([0.0125, -0.0465, 0.089])  # the wing of the nose, head space
CHEEK = A([-0.044, -0.058, 0.052])  # where a mouthful sits, head space


def key_turn(azimuth):
    """Column-major mat3 that turns a world normal so the series key arrives from `azimuth`."""
    return tuple(ry(KEY_AZIMUTH - azimuth).T.ravel())


@lru_cache(None)
def plan():
    return story.plan(play.shots, play.beats, play.events)


def place_of(f):
    return play.cut[f]["set"]


def row(k, f):
    return dict(zip(play.columns, play.row(k, f)))


def fit(k, man):
    """Bare collars for Gus and the stranger, and two small moves of the face this story needs."""
    if k != "M":
        man.design.update(crown=None, tie=None)
    plain = man.expression

    def expression(a):
        p = plain(a)
        x, y, z = man.d["base"].T
        flare = a.get("nose", 0.0)
        if flare:
            for s in (-1, 1):
                d = np.stack([x - s * NOSTRIL[0], y - NOSTRIL[1], z - NOSTRIL[2]], 1)
                w = np.exp(-np.sum((d / [0.0075, 0.0065, 0.011]) ** 2, axis=1))
                p[:, 0] += s * 0.0034 * flare * w
                p[:, 1] += 0.0011 * flare * w
        chew = a.get("chew", 0.0)
        if chew or a.get("bulge", 0.0):
            # A mouthful held in the right cheek, pressed by each bite.
            d = np.stack([x - CHEEK[0], y - CHEEK[1], z - CHEEK[2]], 1)
            w = np.exp(-np.sum((d / [0.021, 0.02, 0.024]) ** 2, axis=1))
            push = a.get("bulge", 0.0) * (0.0062 - 0.0026 * chew)
            p[:, 0] -= push * w
            p[:, 2] += 0.45 * push * w
        return p

    man.expression = expression


def pose(k, f):
    k_plan = plan()
    c = row(k, f)
    others = {"E": row("E", f)} if k == "G" and place_of(f) == "bus" else {}
    in_pull = k in "MG" and k_plan.pull <= f < k_plan.car_start
    where = "car" if in_pull else place_of(f)
    steer = story.pull_out(k_plan, f)[2] if in_pull else story.steering(k_plan, f)
    p = acting.pose(k, c, f, where, others, steer)
    if k == "M" and k_plan.line["engage"]["start"] <= f < k_plan.line["engage"]["end"]:
        # Through his teeth.
        p = acting.repose(p, jaw=0.5 * p["talk"])
    if k == "E":
        p["bulge"] = float(c["bulge"]) if "bulge" in c else 0.0
    return p


def details(k, m, p):
    """Everything a figure carries: Marv's earpiece, the belts, the bag and the eggs in hand."""
    f = p["frame"]
    k_plan = plan()
    where = place_of(f)
    eggs = story.eggs(k_plan, f)
    if k == "M":
        props.earpiece(m, p)
    if k in "MG" and f >= k_plan.pull:
        props.belt(m, p, 1 if k == "M" else -1)
    if k == "E":
        base, turn = p["bag"]
        kinds = tuple(kind for spot, kind in eggs.values() if spot == "bag")
        props.bag(m, base, turn, len(kinds), kinds=kinds)
        for name in ("first", "last"):
            spot, kind = eggs[name]
            if spot == "stranger hand" and (name == "first") == (where == "bus"):
                fwd, palm = acting.hand_axes(p, "R")
                at = acting.grip(p, "R") + 0.011 * fwd + 0.004 * palm
                props.egg(m, at, fwd, kind)
                p["egg"] = at
    if k == "G":
        spot, kind = eggs["gift"]
        props.breast_pocket(m, p, spot == "gus pocket")
        if spot == "gus hand":
            fwd, palm = acting.hand_axes(p, "R")
            at = acting.grip(p, "R") + 0.010 * fwd + 0.004 * palm
            # The crack sits on the round end, on the side of it the dashboard insert looks at.
            props.egg(m, at, fwd, kind, roll=35.0, face=-0.73 * fwd + 0.69 * np.cross(fwd, palm) - 0.12 * palm)
            p["egg"] = at
        elif spot == "gus pocket":
            at = props.chest_point(p, 0.088, -0.132, -0.004)
            props.egg(m, at, p["C"] @ [0.05, 1.0, 0.12], kind)
            p["egg"] = at


def retag(packed):
    for v in packed.values():
        tag = v[:, 11]
        tag[(tag >= 0) & (tag < 10)] += 20
    return packed


def person(k, f, batch_type, turn):
    p, b = play.person(k, f, batch_type)
    return p, dict(mesh=retag(b.pack()), bind=play.cast[k].bind,
                   uniforms=dict(artist=ARTIST[k], cabin=2, speech=float(p["talk"]), anchor=tuple(p["S"]),
                                 castTurn=turn))


def release_point(k_plan):
    return hand_egg("E", k_plan.release - 1)


@lru_cache(None)
def hand_egg(k, f):
    p = pose(k, f)
    fwd, palm = acting.hand_axes(p, "R")
    return acting.grip(p, "R") + 0.011 * fwd + 0.004 * palm


def shoulder_spots(p):
    """Three places on the stranger's near shoulder where crumbs come to rest."""
    P, C = p["P"], p["C"]
    top = P["upperarm01.L"]
    return [top + C @ d for d in ([.026, .061, .016], [-.018, .071, .014], [.005, .060, .037])]


CRUMB_FALL = 34


def crumb_lands(k_plan, i):
    """The frame crumb i comes to rest: the first three on his shoulder during the hold."""
    return k_plan.shot["hold"]["start"] + 22 + 9 * i


def effects(f, m):
    """The egg in the air, the burst and the crumbs."""
    k_plan = plan()
    if place_of(f) != "curb":
        return
    top = gun.apex()
    spot, kind = story.eggs(k_plan, f)["last"]
    if spot == "air":
        t = (f - k_plan.release + 1) / (k_plan.flash - k_plan.release + 1)
        props.egg(m, props.flight(release_point(k_plan), top, t), [0.3, 1.0, 0.2], kind, roll=47.0 * (f - k_plan.release))
    age = f - k_plan.flash
    props.burst(m, top, age)
    if age >= 0 and "E" in play.cut[f]["visible"]:
        lands = shoulder_spots(pose("E", f))
        rng = np.random.default_rng(1814)
        for i in range(7):
            start = top + rng.normal(0, 0.05, 3)
            on_shoulder = i < 3
            land = lands[i] if on_shoulder else A([top[0] + rng.uniform(-0.3, 0.3), 0.004, top[2] + rng.uniform(-0.3, 0.3)])
            fall = CRUMB_FALL if on_shoulder else CRUMB_FALL + 12
            since = f - (crumb_lands(k_plan, i) - fall)
            if since < 0:
                continue
            props.crumb(m, props.crumb_path(start, land, since, fall), (.012 if on_shoulder else .006) - .001 * (i % 3), yolk=i == 4)


def prepare(f, batch_type):
    """CPU only: the visible cast with what they carry, then everything else that moves."""
    k_plan = plan()
    shot = play.cut[f]
    where = shot["set"]
    turn = key_turn(KEY_FROM[where])
    layers = []
    for k in shot["visible"]:
        _, layer = person(k, f, batch_type, turn)
        layers.append(layer)
    m = batch_type()
    if where == "bus":
        bus.straps(m, lambda i: story.strap(k_plan, f, i))
        bus.leaves(m, story.door(k_plan, f))
        bus.leaves(m, 0.0, bus.FRONT_DOOR)
        ride = layout.BUS_ROAD + [0.0, 0.006 * np.sin(0.37 * f), 0.0]
        moving = street.scene(float(k_plan.bus_distance[f]), ride, reach=2)
    elif where == "curb":
        if shot["id"] == "pull":
            # Real seated riders behind the painted glass, including belt and wheel solves.
            at, heading, _, _ = story.pull_out(k_plan, f)
            rot = ry(heading)
            for k in "MG":
                p, layer = person(k, f, batch_type, turn)
                layer["mesh"] = {name: coupe._place(v, at, rot) for name, v in layer["mesh"].items()}
                layer["uniforms"]["anchor"] = tuple(at + rot @ p["S"])
                layers.append(layer)
        effects(f, m)
        moving = None
        if shot["id"] in OPEN_SKY:
            local = f - k_plan.pistol
            take = batch_type()
            with take.at(*gun.place(local)):
                marv_pistol.draw(take, local)
            layers.append(dict(mesh=retag(take.pack()), uniforms=dict(cabin=0, artist=0, castTurn=turn)))
    else:
        props.wipers(m, False)
        moving = street.scene(story.car_distance(k_plan, f), reach=3)
    extra = m.pack()
    if extra:
        layers.append(dict(mesh=extra, uniforms=dict(cabin=0)))
    if moving:
        layers.append(dict(mesh=moving, uniforms=dict(cabin=0)))
    return layers


def shifted(packed, by):
    out = {}
    for name, v in packed.items():
        v = v.copy()
        v[:, :3] += by
        out[name] = v
    return out


def stage(width, samples):
    global scope, fixed
    src = "\n".join((HERE / f).read_text() for f in ("media/coupe.glsl", "media/actors.glsl", "afternoon.glsl"))
    # The opaque-only early stencil path cannot write coverage for alpha-tested leaves.
    scope = look.Look(width, samples=samples, episode=src, samplers=coupe.SAMPLERS, once=False)
    if scope.first:
        scope.first.release()
        scope.first = None
    coupe.upload(scope)
    men.upload(scope)
    grove.upload(scope)
    marv_pistol.upload(scope)
    scope.plain("route", bus.sign_texture())
    fixed = {}
    m = Mesh()
    m.lathe([0, 0, 0], [(100 * np.sin(a), 100 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 19)], "ffffff", "plaster",
            sides=32, spec=-19, tile=(12, 6))
    fixed["sky"] = scope.upload(m.pack())
    fixed["cabin"] = scope.upload(bus.interior())
    # The curb: the street where the bus stopped, the bay, the pole, the bus and its open doors.
    fixed["street"] = scope.upload(street.scene(layout.CURB_SHIFT, layout.CURB_ROAD, reach=3))
    z0, z1 = bus.REAR - 1.2, layout.COUPE_AT[2] + 2.33 + 1.6
    fixed["stop"] = scope.upload(shifted(street.stop(z0, z1, tuple(layout.POLE + [0, layout.KERB, 0])), layout.CURB_ROAD))
    m = Mesh()
    with m.at(layout.BUS_AT):
        bus.leaves(m, 1.0, bus.DOOR, bus.BODY, -bus.SKIN + 0.02)
        bus.leaves(m, 1.0, bus.FRONT_DOOR, bus.BODY, -bus.SKIN + 0.02)
    fixed["bus"] = scope.upload(shifted(bus.exterior(), layout.BUS_AT)) + scope.upload(m.pack())
    fixed["bus inside"] = scope.upload(shifted(bus.interior(), layout.BUS_AT))
    parked = coupe.layers(coupe.Controls(), cast="", pos=layout.COUPE_AT)[0]["mesh"]
    m = Mesh()
    with m.at(layout.COUPE_AT):
        props.wipers(m, True, 0.0)
    fixed["coupe"] = scope.upload(parked) + scope.upload(m.pack())
    return scope


def common(f):
    k_plan = plan()
    where = place_of(f)
    values = dict(washScale=WASH, time=f / 30, cabin=0, mode=0, place=PLACE[where], castTurn=key_turn(KEY_FROM[where]),
                  carTurn=IDENTITY, lamp=0.0, shadeFlicker=1.0, slabTurn=0.0, coupeTransmission=0.0,
                  blob0=(9.0, 9.0, 0.1, 0.0), blob1=(9.0, 9.0, 0.1, 0.0), blob2=(9.0, 9.0, 0.1, 0.0),
                  blob3=(9.0, 9.0, 0.1, 0.0), slab0=(50.0, 50.0, 1.0, 1.0), slab1=(60.0, 60.0, 1.0, 1.0))
    if where == "bus":
        values.update(travel=float(k_plan.bus_distance[f]), sunDir=tuple(layout.BUS_SUN))
    elif where == "curb":
        values.update(travel=0.0, sunDir=tuple(layout.CURB_SUN), lamp=story.hazard(f))
        for i, k in enumerate("MGE"):
            c = row(k, f)
            values[f"blob{i}"] = (float(c["x"]), float(c["z"]), 0.34, 0.58 if c["y"] < 1.05 else 0.25)
        values["blob3"] = (float(layout.POLE[0]), float(layout.POLE[2]), 0.14, 0.5)
        values["slab0"] = (float(layout.BUS_AT[0]), (bus.REAR + bus.NOSE) / 2, (bus.NOSE - bus.REAR) / 2, bus.SKIN)
        at = story.pull_out(k_plan, f)[0] if play.cut[f]["id"] == "pull" else layout.COUPE_AT
        values["slab1"] = (float(at[0]), float(at[2]), 2.2, 1.0)
    else:
        values.update(travel=float(story.car_distance(k_plan, f)), sunDir=(-0.6, 0.24, -0.7))
    return values


def through_glass(lens, controls, scene, values, readback):
    """Two passes for dialogue through the windscreen, as coupe.through_glass, with the readback."""
    if not hasattr(scope, "_coupe_frame"):
        tex = scope.ctx.texture((scope.w, scope.h), 4, dtype="f2")
        scope._coupe_frame = scope.ctx.framebuffer([tex])
        scope.atlas["coupe_interior"] = tex
    first = coupe.layers(controls, cast="", glass=False)
    scope.render(scene + first, lens, values)
    scope.ctx.copy_framebuffer(scope._coupe_frame, scope.out)
    shell = coupe.layers(controls, cast="")[0]
    shell["uniforms"]["coupeTransmission"] = 0.945
    shell["bind"] = {"coupeView": "coupe_interior"}
    return scope.render(scene + [shell], lens, values, readback=readback)


def draw(f, layers, *, readback=None):
    k_plan = plan()
    shot = play.cut[f]
    key, where = shot["id"], shot["set"]
    lens = play.lenses[f]
    values = common(f)
    plain = dict(cabin=0)
    sky = dict(draws=fixed["sky"], uniforms=plain)
    if where == "bus":
        scene = layers + [dict(draws=fixed["cabin"], uniforms=plain), sky]
        return scope.render(scene, lens, values, readback=readback)
    if where == "curb":
        if key in OPEN_SKY:
            return scope.render(layers + [sky], lens, values, readback=readback)
        scene = layers + [dict(draws=fixed["street"] + fixed["stop"] + fixed["bus"], uniforms=plain)]
        if key in SEES_DOOR:
            scene.append(dict(draws=fixed["bus inside"], uniforms=plain))
        if key == "pull":
            at, heading, steer, along = story.pull_out(k_plan, f)
            controls = coupe.Controls(travel=along, front_steer=steer)
            moving = coupe.layers(controls, cast="", pos=at, rot=ry(heading))
            m = Mesh()
            with m.at(at, ry(heading)):
                props.wipers(m, False)
            scene += moving + [dict(mesh=m.pack(), uniforms=plain)]
            values["carTurn"] = tuple(ry(-heading).T.ravel())
        else:
            scene.append(dict(draws=fixed["coupe"], uniforms=dict(cabin=0, coupeTransmission=0.0)))
        return scope.render(scene + [sky], lens, values, readback=readback)
    controls = coupe.Controls(travel=values["travel"], front_steer=story.steering(k_plan, f))
    scene = layers + [sky]
    if key in GLASS:
        return through_glass(lens, controls, scene, values, readback)
    car = coupe.layers(controls, cast="", glass=key not in INSIDE)
    return scope.render(layers + car + [sky], lens, values, readback=readback)
