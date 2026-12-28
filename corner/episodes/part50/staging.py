"""Lookout Point, through the series lens."""
from pathlib import Path
import numpy as np
import business
from ensemble import men as palette, studio, hands
from model import Mesh, ry
from motion import ease
import look, play, pink_coupe, marv_pistol
from directions import when
import point
import blocking as b
import business_set as art

PROPS = dict(his=art.flute, hers=art.flute, single=art.rose,
             gun=art.gun, brut=art.wine, radio=art.radio)


def pose(k,f):
    p=business.pose(k,f)
    if k=='G' and f>=when("shot.message.start"):
        grip=business.crew().arm(k,"R",f)
        grip=dict(grip,oppose=-32*(1-b.tx(f)))
        p=hands.repose(p,{"R":grip})
    return p


def stage(width, samples):
    global scope, land, leaves
    src = pink_coupe.shader().split("int episode(")[0] + studio.SHADOWS
    src += Path(__file__).with_name("sunset.glsl").read_text()
    scope = look.Look(width, samples=samples, samplers=pink_coupe.SAMPLERS,
                      episode=src, once=samples==4)
    pink_coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    land = scope.upload(point.lookout())
    leaves = point.hedges()
    return scope


def prepare(f, batch_type=Mesh):
    layers, shades = [], []
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        shades.extend(studio.under(p))
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist="MG".index(k),anchor=p["S"],speech=float(p["talk"]))))
    spots=business.places(play,f)
    for name in ('his','hers','brut'):
        if name in spots:
            shades.append(studio.shadow(spots[name],(.067,.058),.69))
    props=business.draw(batch_type(),f)
    t=b.pop(f)
    if 0<t<19:
        with props.at(*b.flyer(f)):
            art.cork(props)
        for j in range(22):
            u=t/30
            tip=b.bottle(f)[2]
            p=tip+[u*(.87+.91*np.sin(j*317)), u*(1.3+1.76*np.cos(j)-4.91*u), u*np.cos(5*j)]
            props.ball(p,.005+(j%5)*.0012,'fff3c4','grain',5,spec=34)
    layers.append(dict(mesh=props.pack(),uniforms=dict(cabin=0)))
    return [dict(uniforms=dict(cabin=0,**studio.shades(shades))),*layers]


def hedge(f):
    t=b.pop(f)
    if t<11 or t>54:
        return leaves
    out={}
    for key,v in leaves.items():
        w=v.copy()
        x=w[:,0]
        delay=1.85*np.sin(x*8)
        def down(t):
            a=np.clip(t,0,1)
            return a*a*(3-2*a)
        fold=down((t-14+delay)/6)-down((t-29+delay)/22)
        w[:,1]*=1.-.507*fold
        w[:,2]-=.148*fold
        out[key]=w
    return out


def draw(f,layers,*,readback=None):
    static=dict(layers[0],draws=land)
    shrubs=dict(mesh=hedge(f),uniforms=dict(cabin=0))
    return scope.render([static,shrubs,*layers[1:]],play.lenses[f],
                        dict(time=f/30,flash={0:1.,1:.21}.get(b.pop(f),0.),coupeTransmission=0.),
                        readback=readback)
