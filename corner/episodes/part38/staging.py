"""The Step Challenge. Live cast in the coupe with a moving street beyond."""
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from model import A, Mesh, X, Y, Z, col, align, norm, rx, ry, rz
from ensemble import men, hands, studio
import look, marv_pistol, play
import pink_coupe as car
from pink_coupe import fittings
import blocking as b
import course
from characters.team import TEAM, COLOURS
from directions import when

palette = men
SKY = (.34,.67,.94)


def pose(k,f):
    return b.solve(k,play.row(k,f),f)


def details(k,m,p):
    if k=="G":
        # A small, one-sided upper-lip curl after his eyes have come back up.
        amount=b.ease(p["frame"],when("line.pace.end")+27,when("line.pace.end")+35)
        if amount:
            head = m.batches["Ghead"][0].copy()
            x,y,z=head[:,8:11].T
            curl=np.exp(-((x+19)/17)**2-((y+61)/10)**2)*np.clip((z-64)/20,0,1)
            head[:,:3]+=np.outer(curl*amount,p["R"]["head"]@[0,.006,.002])
            m.batches["Ghead"][0]=head
    if k in "MG" and p["sit"]:
        fittings.belt(m,p,1 if k=="M" else -1)


def maps(scope):
    def typeface(size):
        return ImageFont.truetype("engine/fonts/Inter-Bold.ttf",size)
    for k,colour in zip(TEAM,COLOURS):
        image = Image.new("RGB",(296,252),"#"+colour)
        d = ImageDraw.Draw(image)
        d.rounded_rectangle((9,7,286,245),6,"#fff0c5")
        d.rectangle((9,7,286,63),"#de4227")
        d.text((148,34),"FUN RUN",anchor="mm",fill="#fff3cd",font=typeface(46))
        d.text((148,150),str([2,17,32,11,8][TEAM.index(k)]),anchor="mm",fill="#1c253f",font=typeface(183))
        scope.plain("bib"+k,image)
    for label,words in (("start","AGENCY FUN RUN"),("finish","FINISH")):
        image=Image.new("RGB",(1152,176),"#134956")
        d=ImageDraw.Draw(image)
        for i in range(4):
            for j in (0,1,24,25):
                x=4+j*44
                d.rectangle((x,i*44,x+43,i*44+43),fill="#fff6d9" if (i+j)%2 else "#ed4324")
        d.text((576,83),words,anchor="mm",fill="#fff0c9",font=typeface(147 if label=="finish" else 94))
        scope.plain(label,image)
    image=Image.new("RGB",(256,48),"#fa3824")
    d=ImageDraw.Draw(image)
    d.text((128,22),"FINISH",anchor="mm",fill="#fff6dd",font=typeface(43))
    for x in (0,220):
        for i in range(3):
            for j in range(2):
                if (i+j)%2:
                    d.rectangle((x+16*j,i*16,x+16*j+16,i*16+16),fill="#fff6dd")
    scope.plain("ribbon",image)
    image=Image.new("RGB",(286,242),"#0e232d")
    d=ImageDraw.Draw(image)
    d.text((143,54),"STEPS",anchor="mm",fill="#86fff5",font=typeface(46))
    d.text((143,130),"112,000",anchor="mm",fill="#ffffe0",font=typeface(70))
    d.rounded_rectangle((25,197,259,212),7,"#cafa29")
    scope.plain("display",image)


def watch_frame(p):
    wrist = p["P"]["wrist.R"]
    axis = norm(wrist-p["P"]["lowerarm01.R"])
    _,palm = hands.hand_axes(p,"R")
    return wrist-.032*axis,align(axis,-palm+.55*Y)


def watch(m,p):
    center,rotation=watch_frame(p)
    with m.at(center,rotation @ np.diag([.92,.91,1.])):
        for y,h,r,c in [(0,.056,.053,'173237'),(0,.05,.054,'dfff11'),(-.014,.005,.055,'158e86')]:
            m.tube([[0,y-h/2,0],[0,y+h/2,0]],r*1.10,c,'cloth',16,.47,34)
        m.box([0,0,.054],[.079,.069,.021],"182129","metal",spec=34)
        m.box([.042,0,.054],[.008,.018,.01],"ff7028","metal",spec=34)
        course.wall(m,0,0,.0652,.069,.059,'ffffff','display',31)


def holster(m,p):
    with m.at(p["origin"]+[-.214,0,.14]):
        # A saddle-leather pocket with a rolled mouth and brass snap.
        m.box([.045,.016,-.035],[.062,.096,.112],"48271d","elm")
        m.lathe([0,0,0],[(-.208,0),(-.207,.038,.046),(-.148,.045,.061),
            (.014,.052,.087),(.042,.052,.09),(.042,.042,.08),(.012,.042,.079)],
            "814126","elm",16,.5,34,power=.61)
        m.lathe([0,.023,0],[(0,.053,.09),(.013,.054,.092)],"bb7342","grain",16,.5,34,power=.61)
        m.ball([-.034,-.013,-.071],[.009,.01,.007],"ebbb66","metal",8,.7,44)


def prepare(f,batch_type=Mesh):
    layers,spots = [],[]
    m = batch_type()
    for k in play.cut[f]["visible"]:
        p,mesh=play.person(k,f,batch_type)
        uniforms=dict(cabin=2, artist=("MG"+TEAM).index(k), anchor=p["S"],speech=float(p["talk"]))
        if k in TEAM:
            uniforms.update(jersey=col(COLOURS[TEAM.index(k)]))
            spots.extend(studio.under(p))
            spots.append(studio.shadow(p["origin"]*[1,0,1],[.32,.53],.38))
        packed=mesh.pack()
        for vertices in packed.values():
            tags=vertices[:,11]
            tags[(tags>=0)&(tags<10)] += 20
        layers.append(dict(mesh=packed,bind=play.cast[k].bind,uniforms=uniforms))
        if k=="M":
            watch(m,p)
            if play.cut[f]["id"]=="stow":
                holster(m,p)
            if "gun" in p:
                with m.at(*p["gun"]):
                    marv_pistol.draw(m,asset=marv_pistol.PROP)
                    if 0<=f-b.BANG<5:
                        with m.at(marv_pistol.MUZZLE):
                            marv_pistol.draw(m,f-b.BANG,marv_pistol.FLASH)
    course.race(m,f)
    if b.ON<=f<when("moment.stop"):
        m.box([0,.746,.417],[.125,.039,.003],"ffe368","flat",spec=31)
        for x in range(-5,6):
            m.box([x*.01,.752,.414],[.002,.008,.002],"462723","flat",spec=31)
        m.box([.017,.745,.413],[.003,.032,.002],"c33121","flat",spec=31)
    if m.batches:
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    return [dict(uniforms=dict(cabin=0,**studio.shades(spots))),*layers]


def stage(width,samples):
    global scope, coupe
    src = "".join((car.HERE/name).read_text() for name in ("coupe.glsl","actors.glsl"))
    src += studio.SHADOWS + Path(__file__).with_name("sun.glsl").read_text()
    scope = look.Look(width,samples=samples,episode=src,samplers=car.SAMPLERS+("bib",),once=samples==4)
    car.upload(scope)
    men.upload(scope)
    marv_pistol.upload(scope)
    course.textures(scope)
    maps(scope)
    coupe = scope.upload(car.make(glass=False).pack())
    return scope


def draw(f,layers,*,readback=None):
    name=play.cut[f]["id"]
    camera=play.lenses[f]
    world=dict(layers[0],mesh=course.street(f,name))
    scene=[world,*layers[1:]]
    common=dict(time=f/30,travel=b.road(f),coupeTransmission=0.)
    if name=="starter":
        return scope.render(scene+car.layers(b.controls(f),cast="",glass=False),camera,common,clear=SKY,readback=readback)
    if name in ("slam","tape","stow","lead"):
        return car.through_glass(scope,camera,b.controls(f),cast="",scene=scene,
                                 transmission=.88,common=common,readback=readback)
    scene.append(dict(draws=coupe,uniforms=dict(cabin=0)))
    return scope.render(scene,camera,common,clear=SKY,readback=readback)
