"""The landing. The only cutaway is the other end of the line."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import look
import marv_pistol
import pink_coupe as car
import play
from model import A, Mesh, col, rx, ry, rz
from ensemble import men, tux
import blocking as b

palette = men
HERE = Path(__file__).parent
BLACK, WHITE, PETROL = "171822", "eae5d7", "21434a"


def fit(k, man):
    dye = dict(M=BLACK, G=WHITE, B=PETROL)[k]
    man.design.update(crown=None, tie=None, cuffs=None,
                      band=dict(man.design["band"], colour=dye))
    # The two stage.py silkscreens, registered to the ensemble chest chart.
    im = Image.new("RGB", (870, 384), "#" + dye)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 118)
    d.multiline_text((435, 191), "NO PLANS\nTODAY", font=font, anchor="mm",
                     align="center", spacing=14, fill="#2c2230" if k=="G" else "#fff4dc")
    men.LIBRARY[k + "front"] = np.array(im, dtype="f") / 255.
    man.bind["cloth"] = "cloth"


def details(k, batch, p):
    if k == "M":
        tux.earpiece(batch, p)


def pose(k, f):
    return b.solve(k, play.row(k, f), f)


def handset(m, at, R):
    with m.at(at, R):
        m.box([0,0,0], [.078,.164,.012], "151725", "metal", spec=-15)
        m.box([0,0,.0056], [.075,.161,.003], "5f5060", "grain", spec=-15)
        m.box([.039,-.019,0], [.002,.024,.006], "e7bd86", "metal", spec=-15)
        for y in [.046,.065]:
            m.ball([-.023,y,.008], [.009,.009,.003], "18121b", "metal", 9, spec=-15)
            m.ball([-.021,y+.001,.011], [.003,.003,.001], "7394b4", "metal", 7, spec=-15)
        m.box([0,0,-.006], [.071,.150,.001], "3b7085", "metal", spec=-15)


def prepare(f, batch_type=Mesh):
    layers = []
    other = batch_type()
    shot = play.cut[f]
    for k in shot["visible"]:
        p, m = play.person(k, f, batch_type)
        pack = m.pack()
        for vertices in pack.values():
            tags = vertices[:,11]
            tags[(tags>=0)&(tags<10)] += 20
        layers.append(dict(mesh=pack, bind=play.cast[k].bind,
                     uniforms=dict(cabin=2, artist="MGB".index(k),
                                   anchor=tuple(p["S"]), speech=float(p["talk"]))))
        if "phone" in p:
            handset(other, *p["phone"])
        if "gun" in p:
            with other.at(*p["gun"]):
                marv_pistol.draw(other, asset=marv_pistol.PROP)
    if shot["set"]=="hall":
        handle(other, f)
    if other.batches:
        layers.append(dict(mesh=other.pack(), uniforms=dict(cabin=0, artist=-1)))
    return layers


def handle(m, f, start=1260):
    with m.at([1.066,1.04,.31], rx(-26*b.ease(f,start,start+21))):
        m.tube([[0,0,0],[-.067,0,0],[-.074,0,-.024],[-.074,0,-.155]],
               [.018,.016,.012,.016],"d9a75c","metal",10,.52,-12)


def landing():
    m = Mesh()
    m.box([0,1.65,-1.02],[7,3.3,.08],"a57452","plaster",1.5,-11)
    m.box([0,.52,-.95],[7,1.04,.07],"265357","panel",1,-11)
    m.box([0,1.055,-.93],[7,.042,.09],"723c28","elm",1,-11)
    m.box([1.13,1.25,0],[.08,2.5,1.15],"652e26","elm",1,-11)
    for y,h in [(.48,.72),(1.62,1.23)]:
        m.box([1.078,y,0],[.03,h,.72],"803a29","elm",1.6,-11)
    m.box([1.067,1.01,.31],[.021,.24,.067],"b47c40","metal",1,-12)
    m.box([0,-.04,0],[6,.08,4],"c3a779","plaster",1.7,-11)
    return m


def outside():
    m = Mesh()
    with m.at([0,0,-3.0],ry(180)):
        car.draw(m,cabin=False)
    m.box([0,-.04,0],[8,.08,9],"665c61","plaster",1.6,-11)
    m.box([0,4,-6],[20,8,.1],"ad775b","plaster",1,-11)
    return m


def stage(width, samples):
    global scope, fixed
    src = "\n".join(p.read_text() for p in [car.HERE/"coupe.glsl", car.HERE/"actors.glsl", HERE/"light.glsl"])
    scope = look.Look(width,samples=samples,episode=src,samplers=car.SAMPLERS,once=samples==4)
    car.upload(scope)
    men.upload(scope)
    marv_pistol.upload(scope)
    plain = Mesh()
    plain.box([0,1.5,-.76],[6,4,.1],"ac8665","plaster",2,-13)
    fixed = {name:dict(draws=scope.upload(m.pack()),uniforms=dict(cabin=0,artist=-1))
             for name,m in [("hall",landing()),("street",outside()),("room",plain)]}
    return scope


def draw(f, layers, *, readback=None):
    shot = play.cut[f]
    return scope.render([fixed[shot["set"]],*layers],play.lenses[f],
                        dict(time=f/30.),readback=readback)
