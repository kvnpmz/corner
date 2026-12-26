"""The Deluxe. Workers pose the men and the wash, stage and draw own the graphics."""
from pathlib import Path
import numpy as np
import business
import blocking as b
import look
import paper
import pink_coupe as coupe
import play
import street_life
import washbay
from directions import when
from ensemble import men
from model import A, Mesh
from pink_coupe import fittings

palette = men
HERE = Path(__file__).parent
INSIDE = {"cabin": 2}
SKY = (.80, .83, .88)
FACING = np.column_stack(([-1., 0, 0], [0, 1., 0], [0, 0, -1.]))       # things on the dash look back at the men


def pose(k, f):
    p = business.pose(k, f)
    if k == "T":
        return b.terry(p, f)
    p = fittings.in_car(p, driver=k == "M")
    return b.marv(p, f) if k == "M" else b.yelling(b.gus(p, f), f)


def details(k, m, p):
    if k in "MG":
        fittings.belt(m, p, 1 if k == "M" else -1)


def retag(pack, k):
    """Cast materials move to the coupe's own range, the printed shirts to the film's."""
    for v in pack.values():
        tag = v[:, 11]
        tag[(tag >= 0) & (tag < 10)] += 20
        tag[tag == -901] = -21
        tag[tag == -902] = -22
    return pack


def without_head(pack, p, eye):
    """The lens takes the place of his own eyes looking down at his hands."""
    out = {}
    for name, v in pack.items():
        c = v[:, :3].reshape(-1, 3, 3).mean(1)
        keep = (np.linalg.norm(c - p["H"], axis=1) > .20) & (np.linalg.norm(c - eye, axis=1) > .17)
        if keep.any():
            out[name] = v.reshape(-1, 3, 12)[keep].reshape(-1, 12)
    return out


def people(f, batch_type):
    layers, poses = [], {}
    for k in play.cut[f]["visible"]:
        p, m = play.person(k, f, batch_type)
        poses[k] = p
        pack = retag(m.pack(), k)
        if play.cut[f].get("set") == "own eyes":
            pack = without_head(pack, p, A(play.lenses[f][0]))
        layers.append(dict(mesh=pack, bind=play.cast[k].bind,
                           uniforms=dict(cabin=3 if k == "T" else 2, artist="MGT".index(k), anchor=tuple(p["S"]),
                                         speech=float(p["talk"]))))
    return layers, poses


def prepare(f, batch_type=Mesh):
    layers, poses = people(f, batch_type)
    other = batch_type()
    now = b.weather(f)
    if f < when("shot.day.start") + 40:
        washbay.gantry(other, now["z"], now["turn"], now["lamp"], now["run"], f)
    at, R, tail = b.page(f)[:3]
    with other.at(at, R):
        paper.sheet(other, curl=.35, tail=tail, sway=.05 * f)
    with other.at(b.VENT):
        paper.card(other)
    loud = f >= when("moment.knob") + 5
    with other.at(A([0, .746, .4172])):
        w, h = .062, .0195
        other.quad([[w, -h, 0], [-w, -h, 0], [-w, h, 0], [w, h, 0]], "ffffff", "dial1" if loud else "dial0", spec=35)
    layers.append(dict(mesh=other.pack(), uniforms=dict(cabin=0, artist=-1)))
    return layers


def source():
    return "\n".join(p.read_text() for p in (coupe.HERE / "coupe.glsl", coupe.HERE / "actors.glsl", HERE / "wash.glsl"))


def stage(width, samples):
    global scope, bay, body, shell
    scope = look.Look(width, samples=samples, episode=source(), samplers=coupe.SAMPLERS, once=samples == 4)
    coupe.upload(scope)
    men.upload(scope)
    street_life.upload(scope)
    paper.textures(scope)
    washbay.textures(scope)
    bay = dict(draws=scope.upload(washbay.bay()), bind=dict(key="foam"), uniforms=dict(cabin=0, artist=-1))
    tex = scope.ctx.texture((scope.w, scope.h), 4, dtype="f2")
    scope.atlas["through"] = tex
    scope.interior = scope.ctx.framebuffer([tex])

    def car(glass):
        a = coupe.layers(cast="", glass=glass)[0]
        a["bind"] = dict(key="foam", coupeView="through")
        a["draws"] = scope.upload(a.pop("mesh"))
        return a
    body, shell = car(False), car(True)
    return scope


def draw(f, layers, *, readback=None):
    now = b.weather(f)
    loud = f >= when("moment.knob") + 5
    common = dict(time=f / 30, radio=(.62, .26, .46) if loud else (.42, .25, .12), **{k: v for k, v in now.items() if k not in ("z", "turn", "run", "lamp")})
    lens = play.lenses[f]
    scene = [bay, *layers]
    scope.render(scene + [body], lens, common, clear=SKY)
    scope.ctx.copy_framebuffer(scope.interior, scope.out)
    return scope.render(scene + [shell], lens, common, clear=SKY, readback=readback)
