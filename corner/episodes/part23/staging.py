"""Playback of the directed scene. All sets and surfaces in metres."""
from pathlib import Path
import numpy as np
import play,look,landing,furniture,tailor
import blocking as b
from ensemble import men
from model import Mesh,A,ry,rx,rz
palette=men
HERE=Path(__file__).parent
fit=tailor.jacket
def pose(k,f):
    return b.solve(k,play.row(k,f),b.action(f))
def person(k,p,m):
    data=m.pack()
    for v in data.values():
        tag=v[:,11]
        tag[(tag>=0)&(tag<10)]+=20
    return dict(mesh=data,bind=play.cast[k].bind,uniforms=dict(artist='MGR'.index(k),cabin=2,
        anchor=p['S'],speech=float(p['talk'])))
def prepare(f,batch_type):
    tick=b.action(f)
    layers=[]
    extra=batch_type()
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        layer=person(k,p,m)
        layer['feet']=[p['P']['foot.'+side] for side in 'LR']
        layers.append(layer)
        if k=='R':furniture.china(extra,tick)
    layers.append(dict(mesh=furniture.sofa(tick),uniforms=dict(cabin=0)))
    if tick<480:furniture.order(extra,tick)
    if extra.batches:layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    return layers
def stage(width,samples):
    global scope,setpiece
    src='\n'.join((HERE/path).read_text() for path in ('portrait.glsl','staging.glsl'))
    scope=look.Look(width,samples=samples,episode=src,samplers=men.SAMPLERS,once=samples==4)
    men.upload(scope)
    setpiece=dict(draws=scope.upload(landing.room()),uniforms=dict(cabin=0))
    # A surveillance print rendered from this resident at a neutral expression.
    k='R'
    row=b.acting(k,105,105)
    row[6:9]=[0,32,0]
    row[13:18]=0
    p=b.solve(k,row,105)
    m=Mesh()
    play.cast[k].build(m,p)
    from characters import resident
    resident.dress(m,play.cast[k],p)
    centre=p['H']+[0,-.072,0]
    im=scope.render([setpiece,person(k,p,m)],(centre+ry(32)@[0,0,.73],centre,48))
    h,w=im.shape[:2]
    still=im[(h-w)//2:(h+w)//2]
    scope.plain('suspect',still)
    return scope

def expose(f,layers,lens,readback=None):
    f=b.action(f)
    vals=dict(endA=b.rail(f,'M',1)[0],endB=b.rail(f,'G',1)[0])
    feet=[x for layer in layers for x in layer.get('feet',[])]
    for i,c in enumerate('ABCDEF'):vals['boot'+c]=feet[i] if i<len(feet) else (0,50,0)
    return scope.render([setpiece]+layers,lens,vals,readback=readback)
def draw(f,layers,*,readback=None):
    return expose(f,layers,play.lenses[f],readback)
