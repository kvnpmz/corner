"""Intelligence Gathering. Painted partners under a sloping roof."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from model import Mesh, A, ry, rz
from ensemble import men, tux
import business
import look
import play
import marv_pistol
import pink_coupe as car
from directions import when
import blocking as b
import loft
import paper
import street_life
import rue

palette=men
HERE=Path(__file__).parent
BLACK,WHITE="171822","eae5d7"



def fit(k, man):
    dye = dict(M=BLACK, G=WHITE, )[k]
    man.design.update(crown=None, tie=None, cuffs=None, ring=False,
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
    # The seat shares its trouser panels across frames. Cut a fresh set before fitting.
    batch.batches[k+"weave"]=[v.copy() for v in batch.batches[k+"weave"]]
    for section in batch.batches[k+"weave"]:
        points=(section[:,:3]-root)@rot
        t=np.clip((points[:,1]+.115)/.14,0,1)[:,None]
        points-=t*(points-[0.,0.,.055])*[.21,0.,.32]
        section[:,:3]=points@rot.T+root
    if k=="M":
        batch.batches["Mfront"]=[v.copy() for v in batch.batches["Mfront"]]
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


def pose(k,f):
    return b.pose(k,business.pose(k,f),f)


def prepare(f,batch_type=Mesh):
    layers=[]
    shot=play.cut[f]
    t=f-when("moment.bang")
    other=batch_type()
    if shot["set"]=="rue":
        g=f-shot["start"]
        for i,x,z,heading in [(2,3.1,17.4,180),(4,2.71,19.6,180),(6,-4.14,13.8,0),(1,2.86,47.8,180),(3,3.52,48.2,180),(5,-4.59,33.4,0)]:
            street_life.walker(other,i,g,[x,.01,z],heading,period=30+i)
        return [dict(mesh=other.pack(),uniforms=dict(cabin=0,artist=-1))]
    for k in shot["visible"]:
        p,m=play.person(k,f,batch_type)
        pack=m.pack()
        if shot["id"]=="wallet":
            # The camera takes the place of Gus's head looking down at his own hands.
            pack={key:values for key,values in pack.items() if key in ("Gfront","flesh","cloth")}
        for vertices in pack.values():
            tags=vertices[:,11]
            tags[(tags>=0)&(tags<10)] += 20
        layers.append(dict(mesh=pack, bind=play.cast[k].bind,
                uniforms=dict(cabin=2,artist="MG".index(k),anchor=tuple(p["S"]),
                              noggin=tuple(p["H"]),speech=float(p["talk"]))))
        if k=="G":
            loft.settled(other,p,t,pack)
            if "wallet" in p: paper.wallet(other,p)
        elif "pistol" in p:
            with other.at(*p["pistol"]):
                marv_pistol.draw(other,asset=marv_pistol.PROP)
                if 0<=t<5:
                    with other.at(marv_pistol.MUZZLE):
                        marv_pistol.draw(other,t,marv_pistol.FLASH)
        if "card" in p:
            paper.card(other,p)
    paper.file(other,f)
    if f>=when("moment.land") and "M" not in shot["visible"]:
        with other.at(b.LAND,b.FLAT):
            marv_pistol.draw(other,asset=marv_pistol.PROP)
    loft.debris(other,t)
    if other.batches:
        layers.append(dict(mesh=other.pack(),uniforms=dict(cabin=0,artist=-1)))
    return layers


def stage(width,samples):
    global scope,room,town
    src="\n".join(q.read_text() for q in [car.HERE/"coupe.glsl",car.HERE/"actors.glsl",HERE/"street.glsl",HERE/"loft.glsl"])
    scope=look.Look(width,samples=samples,samplers=car.SAMPLERS,episode=src,once=samples==4)
    car.upload(scope)
    men.upload(scope)
    marv_pistol.upload(scope)
    paper.textures(scope)
    rue.textures(scope)
    street_life.upload(scope)
    town=dict(draws=scope.upload(rue.set_mesh(drive=True).pack()),uniforms=dict(cabin=0,coupeTransmission=0.))
    room=dict(draws=scope.upload(loft.office().pack()),uniforms=dict(cabin=0,artist=-1))
    return scope


def draw(f,layers,*,readback=None):
    if play.cut[f]["set"]=="rue":
        delta=f-play.cut[f]["start"]
        z=b.travel(delta)
        auto=car.layers(car.Controls(travel=z),cast="M",pos=[0,0,z])
        common=dict(time=f/30.,exterior=1,distanceZ=float(z),brake=1.-b.e(delta,0,5),casesOn=0.)
        return scope.render([town,*auto,*layers],play.lenses[f],common,clear=(.86,.761,.686),readback=readback)
    return scope.render([room,*layers],play.lenses[f],dict(time=f/30.,exterior=0,blast=float(f-when("moment.bang")),
                        hole=tuple(b.HOLE)),clear=(.85,.917,1.),readback=readback)
