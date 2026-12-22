from pathlib import Path
import numpy as np
import play, look, blocking as b
from model import A,Mesh,ry,rz,rx
from ensemble import tux, men
palette=men
HERE=Path(__file__).parent

def pose(k,f):
    return b.solve(k,play.row(k,f),f)
def details(k,m,p):
    if k=='M':tux.earpiece(m,p)
    if k in 'MG':
        from model import norm
        from ensemble.hands import hand_axes
        for side in ('L','R'):
            w=p['P']['wrist.'+side]
            axis=norm(w-p['P']['lowerarm01.'+side])
            forward=hand_axes(p,side)[0]
            m.tube([w-.012*axis,w+.014*axis,w+.018*axis+.012*forward],[.027,.025,.019],play.cast[k].design['hand'],'flesh',7,.84,25)

def stage(width,samples):
    global scope,house
    shader=Path(b.inputs()[0]).read_text()+'\n'+(HERE/'club.glsl').read_text()
    scope=look.Look(width,samples=samples,episode=shader,samplers=men.SAMPLERS,once=samples==4)
    men.upload(scope)
    import velvet
    house=dict(draws=scope.upload(velvet.room().pack()),uniforms=dict(cabin=0))
    return scope

def prepare(f,batch_type=Mesh):
    import velvet
    layers=[]
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        pack=m.pack()
        for v in pack.values():
            tag=v[:,11]
            tag[(tag>=0)&(tag<10)]+=20
        layers.append(dict(mesh=pack,bind=play.cast[k].bind,uniforms=dict(cabin=2,artist='MGID'.index(k),anchor=p['S'],speech=float(p['talk']))))
    extra=batch_type()
    velvet.props(extra,f)
    layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    return layers

def take(f,layers,lens,neutral=0,readback=None):
    return scope.render([house]+layers,lens,dict(time=f/30,neutral=float(neutral),glassBase=b.glass(f)[0],dancer=play.row('D',f)[:3]),readback=readback)
def draw(f,layers,*,readback=None):
    return take(f,layers,play.lenses[f],readback=readback)

def fit(k,man):
    if k=='G':man.design.update(tie=None,crown=None)
