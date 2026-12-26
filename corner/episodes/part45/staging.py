"""Daylight exterior, from the poster to the dirt bank."""
from math import sin, cos, pi
from pathlib import Path
import numpy as np
from ensemble import men as palette, studio, hands
from model import Mesh, rx, ry, rz
from motion import ease, keys
import look, play, business, marv_pistol, pink_coupe as coupe
import blocking as b
import paper, grounds


def pose(k, f):
    p = business.pose(k, f)
    if k=="M":
        t = f-b.reports()[-1]
        if 36<t<53:
            # Lift fingers clear of the padded surface before turning to Gus.
            arm = business.crew().arm(k,"L",f)
            start = business.crew().arm(k,"L",f-t+36)["wrist"]
            end = business.crew().arm(k,"L",f-t+53)["wrist"]
            wrist = keys(t, [(36,*start), (40,.279,1.194,-.058),
                             (45,.176,1.111,-.132), (53,*end)])
            hands.repose(p,{"L":dict(arm,wrist=wrist)})
    return p


def details(k, m, p):
    # Fitted to the head frame. Clear lenses catch the sky only at the edges.
    with m.at(p["H"], p["R"]["head"]):
        band = "21262d"
        shell = "f4ac2d" if k=="G" else "d04d30"
        path = [[.119*cos(a),.176*sin(a)-.013,-.012] for a in np.linspace(0,pi,15)]
        m.tube(path,[.009]*3+[.018]*9+[.009]*3,band,"rib",7)
        m.tube([[x,y+.014,z] for x,y,z in path[3:-3]],.007,"52575e","metal",6)
        m.tube([[-.017,.016,.102],[0,.02,.106],[.017,.016,.102]],.0037,band,"metal",6)
        for s in (-1,1):
            with m.at([.119*s,-.013,-.012],rz(s*5)):
                m.ball([-.019*s,0,0],[.029,.076,.061],band,"rib",12)
                m.ball([s*.008,0,0],[.036,.071,.057],shell,"metal",12)
                m.ball([s*.029,0,0],[.019,.047,.04],"372e2c","metal")
                m.ball([s*.041,0,0],[.009,.021,.021],shell,"metal")
                m.box([s*.05,.002,0],[.002,.006,.027],"fff1c0")
            brow = [[s*x,y,z] for x,y,z in [(.012,.016,.103),(.038,.02,.099),
                    (.068,.019,.086),(.083,.014,.064),(.089,.009,.007)]]
            m.tube(brow,.0044,band,"metal",6)
            rim = [[s*x,y,z] for x,y,z in [(.011,.016,.103),(.011,-.009,.106),
                   (.019,-.022,.103),(.041,-.025,.097),(.065,-.021,.086),
                   (.079,-.009,.07),(.083,.014,.064)]]
            m.tube(rim,.00195,"829da4","metal",6)
            m.tube([[s*.069,.012,.085],[s*.061,-.003,.091]],.00125,"bfebec","flat",4,spec=35)
            m.tube([[s*.071,.006,.083],[s*.068,0,.086]],.0007,"ffffff","flat",4,spec=35)
            m.box([s*.082,.015,.067],[.006,.006,.019],shell,"metal")


def pistol(m,f):
    marv_pistol.draw(m,asset=marv_pistol.PROP)
    for hit in b.reports():
        if 0<=f-hit<5:
            with m.at(marv_pistol.MUZZLE,np.eye(3)*1.85):
                marv_pistol.draw(m,f-hit,asset=marv_pistol.FLASH)


def sheet(m,f):
    grounds.sign(m,"reverse",[0,0,-.0006],.306,.421)
    grounds.sign(m,"wanted",[0,0,.0002],.306,.421)


PROPS = {"sidearm":pistol,"poster":sheet}


def target(m,f):
    a,z,miss = b.reports()
    times = [f-a-1,f-z-1]
    flap = sum(13*ease(t,0,2)*(1-ease(t,2,10)) for t in times)
    with m.at(b.BULL+[0,.75,0],ry(-90) @ rx(flap)):
        grounds.sign(m,"rings",[0,-.75,0],1.2,1.5)
        for x in (-.42,.42):
            m.box([x,-.017,0],[.091,.107,.038],"344040","metal")
            m.box([x,-.021,.02],[.059,.054,.018],"aabbb5","metal")
        for t,x,y in zip(times,[-.061,.055],[.028,-.032]):
            if t>=0:
                with m.at([x,y-.75,.005],rz(x*319)):
                    m.ball([0,0,0],[.054,.046,.003],"ffe2a2","grain",8)
                    m.ball([0,0,.002],[.046,.04,.003],"211b20","grain",8)
    t = f-miss-1
    if 0<=t<33:
        # A fan of loose earth and grit to the right. The paper never kicks.
        origin = b.landing(miss) + np.array([1.35,0,.31])
        rng = np.random.default_rng(45)
        for j in range(45):
            dx,dy,dz = rng.uniform([-.7,.06,-.51],[-.1,1.26,.52])
            age = t/(19+j%7)
            size = (.028+.014*(j%3)) if j<19 else (.16+.042*(j%4))
            delta = [dx*age,dy*age-(1.75 if j<19 else .24)*age**2,dz*age]
            fade = (1-ease(age,.43,1.27))*ease(age,-.04,.18)
            if fade>0:
                radius=size*fade
                c=(["805338","6d432f","ffd181"] if j<19 else ["de9f62","edbd83","fcce89"])[j%3]
                m.ball(origin+delta,[radius*.78,radius,radius*1.11],c,"plaster",6,.33,36)


def stage(width,samples):
    global scope, ground, car
    source = ((coupe.HERE/"coupe.glsl").read_text()+studio.PEOPLE.read_text()
              +studio.SHADOWS+Path(__file__).with_name("sun.glsl").read_text())
    scope = look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=source,once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    paper.upload(scope)
    ground = scope.upload(grounds.outdoors().pack())
    car = coupe.layers(cast="",pos=[-3.34,0,.04],omit=("glass_L","glass_R"))[0]
    car["draws"]=scope.upload(car.pop("mesh"))
    return scope


def prepare(f,batch_type=Mesh):
    names = [prop for prop, actor in (("poster","G"),("sidearm","M")) if actor in play.cut[f]["visible"]]
    items = business.draw(batch_type(),f,names)
    target(items,f)
    spots=[studio.shadow([.55,0,0],(.32,1.01),.57)]
    gun,_ = b.prop("sidearm",f)
    if gun[1]<1.12:
        spots.append(studio.shadow([.49,1.036,0],(.129,.093),.68))
    layers=[dict(mesh=items.pack(),uniforms=dict(cabin=0))]
    for k in play.cut[f]["visible"]:
        p,mesh=play.person(k,f,batch_type)
        spots.extend(studio.under(p))
        layers.append(dict(mesh=mesh.pack(),bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist="MG".index(k),anchor=p["S"],speech=float(p["talk"]))))
    return [dict(uniforms=dict(cabin=0,**studio.shades(spots))),*layers]


def draw(f,layers,*,readback=None):
    lens=play.lenses[f]
    layout=[dict(layers[0],draws=ground)]
    if lens[1][0]<lens[0][0]+.1:
        layout.append(car)
    light = float(f in b.reports())
    return scope.render([*layout,*layers[1:]],lens,dict(time=f/30,flash=light),
                        clear=(.54,.763,.878),readback=readback)
