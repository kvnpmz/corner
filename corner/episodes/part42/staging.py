"""Live cast, dinner service and three floor plans on the same terrace."""
from pathlib import Path
import numpy as np
from model import Mesh, O, ry, rx, rz
from ensemble import hands, men as palette, studio
import pink_coupe
import play
import look
import business
import blocking as b
import supper
import guests

PROPS = {"near":supper.dish, "far":supper.dish}


def pose(k, f):
    cut = play.cut[f]
    if k in ("M","G") and cut["set"] == "floor":
        return b.dance(k, play.row(k, f), f)
    if k in ("M","G") and f < 84:
        return b.emerge(k,f)
    p = business.pose(k, f)
    if k == "D":
        return b.host(p, f, f >= b.when("shot.proud.start-20"))
    if k == "C":
        return b.wave(p,f)
    return p


def details(k, m, p):
    if k != "C":
        return
    # Exchange the stock court shoes for bare feet and add a pair of slingbacks.
    m.batches.pop("elm",None)
    for v in m.batches["cloth"]:
        if np.max(v[:,1])<.65:
            v[:,8:11] = [.69,.408,.31]
    for i, side in enumerate(("L","R")):
        with m.at(p["P"]["foot."+side],p["R"]["foot."+side]):
            m.ball([0,-.05,.057],[.052,.042,.12],"c67e5d","grain",10,.73,32)
            m.ball([0,-.02,.004],[.045,.053,.066],"ba7555","grain",8,.7,32)
            for j in range(5):
                m.ball([(.032-.016*j)*(2*i-1),-.071,.159-.006*j],[.012,.021,.029],"d38a68","grain",6,.7,32)
        with m.at(hands.grip(p,"L"),ry(-14) @ rz((i*2-1)*19) @ rx(83+5*np.sin(p["t"]*6+i)) @ rz(68-128*i)):
            m.tube([[-.041,0,0],[-.024,.006,-.06],[0,0,-.078],[.025,.007,-.061],[.042,0,0]],
                   .006,"f6c567","metal",6,spec=32)
            # Gold pumps caught by the straps. Show the curve of the shank in profile.
            m.tube([[0,0,-.014],[0,-.025,.008],[0,-.064,.077],[0,-.10,.132],[0,-.102,.192],[0,-.088,.233]],
                   [.036,.038,.024,.038,.04,.004],"ffbb50","metal",9,spec=32)
            m.tube([[0,-.042,-.014],[0,-.047,.031],[0,-.088,.092],[0,-.136,.14],[0,-.132,.198],[0,-.09,.235]],
                   [.017,.015,.009,.012,.01,.003],"381425","elm",6,spec=32)
            m.tube([[0,-.034,.003],[0,-.084,.014],[0,-.152,.013]],[.021,.009,.006],"241722","metal",7,spec=32)
            m.ball([0,-.145,.013],.008,"e6a151","metal",6,spec=32)


def prepare(f, batch_type=Mesh):
    layers, spots = [], []
    for k in play.cut[f]["visible"]:
        p, mesh = play.person(k, f, batch_type)
        layers.append(dict(mesh=mesh.pack(),bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist="MGDC".index(k),anchor=p["S"],speech=float(p["talk"]))))
        if f>=84:
            spots.extend(studio.under(p))
            spots.append(studio.shadow(p["P"]["root"]*[1,0,1],[.38,.31],.38))
    drive = f < 120
    layers.insert(0,dict(mesh=guests.dancers(f,drive),uniforms=dict(cabin=0)))
    for origin,_ in guests.company(drive):
        spots.append(studio.shadow(origin,[.57,.58],.57))
    if f < 120:
        pos, basis, controls = b.car(f)
        spots.append(studio.shadow(pos, [.99,2.34], .86))
    else:
        props = business.draw(batch_type(),f).pack()
        if props:
            layers.append(dict(mesh=props,uniforms=dict(cabin=0)))
    return [dict(uniforms=dict(cabin=0,**studio.shades(spots))), *layers]


def stage(width,samples):
    global scope, sets, table
    import villa
    src = "".join((pink_coupe.HERE/name).read_text() for name in ("coupe.glsl","actors.glsl"))
    src += studio.SHADOWS + Path(__file__).with_name("night.glsl").read_text()
    scope = look.Look(width,samples=samples,samplers=pink_coupe.SAMPLERS,episode=src,once=samples==4)
    pink_coupe.upload(scope)
    palette.upload(scope)
    sets = {drive:scope.upload(villa.make(drive).pack()) for drive in (False,True)}
    m = Mesh()
    supper.table(m)
    table = scope.upload(m.pack())
    return scope


def draw(f,layers,*,readback=None):
    shot = play.cut[f]
    drive = shot["set"]=="drive"
    set_layer = dict(layers[0],draws=sets[drive] + (table if shot["set"]=="ball" else []))
    scene = [set_layer,*layers[1:]]
    common = dict(time=f/30,coupeTransmission=0.)
    if drive:
        pos, basis, controls = b.car(f)
        scene += pink_coupe.layers(controls,pos=pos,rot=basis,cast="")
    return scope.render(scene,play.lenses[f],common,clear=(.056,.081,.178),readback=readback)
