"""Painted city and foreground cast in the Corner renderer."""
from pathlib import Path
from ensemble import men as palette, studio
from model import Mesh,A,ry,rx,rz
import numpy as np
import look,play,marv_pistol,pink_coupe as coupe
import town
import blocking as b
from blocking import pose

def stage(width,samples):
    global scope,sets
    src=coupe.shader().split('int episode(')[0]+studio.SHADOWS+Path(__file__).with_name('roof.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    town.textures(scope)
    sets={}
    for name,build in [('roof',town.rooftop),('street',town.street),('tower',town.tower)]:
        m=build()
        if name!='street':
            town.box(m,[0,0,0],[108,99,108],'9ed0dc','plaster',35,scale=.025)
        sets[name]=scope.upload(m.pack())
    return scope

def prepare(f,batch_type=Mesh):
    s=play.cut[f]
    m=batch_type()
    layers=[]
    shades=[]
    for k in s['visible']:
        p,mesh=play.person(k,f,batch_type)
        layers.append(dict(mesh=mesh.pack(),bind=play.cast[k].bind,
            uniforms=dict(cabin=2,artist='MG'.index(k),anchor=p['S'],speech=float(p['talk']))))
        shades.extend(studio.under(p))
        for name in ['lowerarm01.L','lowerarm01.R','spine01','root','lowerleg01.L','lowerleg01.R']:
            x,y,z=p['P'][name]
            shades.append(studio.shadow([x,0,z],(.21,.32),.58*np.exp(-max(0,y-.086)*5)))
    if s['set']=='tower':town.dial(m,f)
    if s['set']=='roof':
        town.door(m,f)
        if f<36:
            rng=np.random.default_rng(8)
            for i in range(37):
                u=max(0,(f-i%9)/30)
                x,v,z,w,h,q=rng.uniform([-.31,-.711,-.25,.72,.51,.009],[.3,.73,-.065,2.85,1.62,.026])
                zz=z+u*w
                y=.009+u*h-4.91*u*u
                if zz<0:y=max(.009,y)
                town.box(m,[x+u*v,y,zz],[q,q*.59,q*1.3],'936349' if i%2 else 'd5bb94','plaster',31,rx(320*u)@rz(170*u))
        if 1442<=f<1494:
            with m.at(*b.gun(f)):
                marv_pistol.draw(m,asset=marv_pistol.PROP)
                if b.BANG<=f<b.BANG+5:
                    with m.at(marv_pistol.MUZZLE):marv_pistol.draw(m,f-b.BANG,marv_pistol.FLASH)
        if f>=1631:town.radio(m,f)
    packed=m.pack()
    if packed:layers.append(dict(mesh=packed,uniforms=dict(cabin=0)))
    return [dict(uniforms=dict(cabin=0,coupeTransmission=0.,**studio.shades(shades))),*layers]

def draw(f,layers,*,readback=None):
    room=dict(layers[0],draws=sets[play.cut[f]['set']])
    return scope.render([room,*layers[1:]],play.lenses[f],dict(time=f/30,flare={b.BANG:.83,b.BANG+1:.35,b.BANG+2:.09}.get(f,0.)),readback=readback,clear=(.47,.69,.82))
