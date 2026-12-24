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
import hall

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
    # Taper the tops of the trousers inside the ribbed hem.
    root,rot=p["P"]["root"],p["R"]["root"]
    for section in batch.batches[k+"weave"]:
        points=(section[:,:3]-root)@rot
        t=np.clip((points[:,1]+.115)/.14,0,1)[:,None]
        points-=t*(points-[0.,0.,.055])*[.21,0.,.32]
        section[:,:3]=points@rot.T+root
    if k=="M":
        # Draw the cuff in at the wrist where it meets the left hand.
        w=p["P"]["wrist.L"]
        axis=w-p["P"]["lowerarm01.L"]
        axis/=np.linalg.norm(axis)
        for section in batch.batches["Mfront"]:
            d=section[:,:3]-w
            along=(d@axis)[:,None]
            radial=d-along*axis
            weight=np.clip((along+.104)/.095,0,1)*np.clip((.091-np.linalg.norm(d,axis=1)[:,None])/.017,0,1)*np.clip((.026-along)/.014,0,1)
            section[:,:3]-=.35*weight*radial
        tux.earpiece(batch, p)
    if k == "G":
        with batch.at(p["H"],p["R"]["head"]):
            batch.ball([.086,-.016,-.002],[.012,.022,.014],"1a1926","metal",8,spec=42)
            batch.ball([.095,-.015,0],[.005,.011,.009],"9badae","metal",7,spec=44)
            batch.tube([[.086,-.023,-.006],[.088,-.045,-.017],[.076,-.073,-.048],
                        [.045,-.131,-.085]],.003,"1f212c","metal",6,spec=42)


def pose(k, f):
    return b.solve(k, play.row(k, f), f)


def glass(m):
    m.box([0,0,-.006], [.071,.150,.001], "3b7085", "metal", spec=-15)


def handset(m, at, R):
    with m.at(at, R):
        m.box([0,0,0], [.078,.164,.012], "151725", "metal", spec=-15)
        m.box([0,0,.0056], [.075,.161,.003], "5f5060", "grain", spec=-15)
        m.box([.039,-.019,0], [.002,.024,.006], "e7bd86", "metal", spec=-15)
        for y in [.046,.065]:
            m.ball([-.023,y,.008], [.009,.009,.003], "18121b", "metal", 9, spec=-15)
            m.ball([-.021,y+.001,.011], [.003,.003,.001], "7394b4", "metal", 7, spec=-15)
        glass(m)


def prepare(f, batch_type=Mesh):
    layers, shoes = [], []
    other = batch_type()
    shot = play.cut[f]
    for k in shot["visible"]:
        p, m = play.person(k, f, batch_type)
        for side in ("L","R"):
            shoes.append(tuple(p["P"]["foot."+side]+p["R"]["foot."+side]@[0,0,.065]))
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
        hall.handle(other, f)
    if other.batches:
        layers.append(dict(mesh=other.pack(), uniforms=dict(cabin=0, artist=-1)))
    if layers:
        shoes += [(8.,2.,0.)]*(4-len(shoes))
        layers[0]['uniforms'].update(dict(zip(['shoeA','shoeB','shoeC','shoeD'],shoes)))
    return layers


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
             for name,m in [("hall",hall.landing()),("street",hall.outside()),("room",plain)]}
    return scope


def draw(f, layers, *, readback=None):
    shot = play.cut[f]
    shoes={k:(8.,2.,0.) for k in ("shoeA","shoeB","shoeC","shoeD")}
    if layers:
        shoes.update({k:v for k,v in layers[0]["uniforms"].items() if k in shoes})
    return scope.render([fixed[shot["set"]],*layers],play.lenses[f],
                        dict(time=f/30.,**shoes),readback=readback)
