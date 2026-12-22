"""The bedroom, the hall and one locked kitchen lane."""
from pathlib import Path
import numpy as np
from model import Mesh,A
from ensemble import tux, men
import look, play
import house,blocking as b,tabby

palette=men
HERE=Path(__file__).parent
SETS=('bed','quilt','hall','kitchen')

def pose(k,f):
    if k=='G':
        from ensemble import gus
        return gus.pose(play.row(k,f),f)
    return b.solve(play.row(k,f),f,play.cut[f]['set'])

def details(k,batch,p):
    if k=='M':
        tux.earpiece(batch,p)
        root=p['H']+p['R']['head']@[-.049,-.145,-.097]
        batch.tube([root,p['S']+p['C']@[-.055,.013,.029]],.0032,"302c35","metal",5,spec=42)

def prepare(f,batch_type):
    shot=play.cut[f]
    layers=[]
    for k in shot['visible']:
        p,m=play.person(k,f,batch_type)
        data=m.pack()
        for v in data.values():
            tag=v[:,11]
            tag[(tag>=0)&(tag<10)]+=20
        layers.append(dict(mesh=data,bind=play.cast[k].bind,uniforms=dict(cabin=2,anchor=p['S'],speech=float(p['talk']))))
    extra=batch_type()
    c=p['c']
    if shot['set']=='bed':house.cover(extra,c)
    if shot['set']=='hall':house.torch(extra,p)
    if shot['set']=='kitchen':house.supper(extra,c)
    if extra.batches:layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    t=int(round(c['clock']))
    if shot['id']=='lane' and t>=0:
        animal=batch_type()
        tabby.cat(animal,t,tabby.s(t,171,177))
        pack=animal.pack()
        for v in pack.values():v[:,11]=-25
        layers.append(dict(mesh=pack,uniforms=dict(cabin=0)))
    return layers

def stage(width,samples):
    global scope,sets
    shader=Path(b.inputs()[0]).read_text()+'\n'+(HERE/'window.glsl').read_text()
    scope=look.Look(width,samples=samples,episode=shader,samplers=men.SAMPLERS,once=samples==4)
    men.upload(scope)
    sets={name:dict(draws=scope.upload(house.room(name)),uniforms=dict(cabin=0)) for name in SETS}
    return scope

def lights(f):
    name=play.cut[f]['set']
    c=dict(zip(play.columns,play.row('M',f)))
    t=int(round(c['clock']))
    if name=='kitchen' and t>=0:
        hip,shoulder,_,feet=tabby.track(t)
        body=(hip+shoulder)/2
        a,bk=feet[0];d,h=feet[1]
    else:hip=body=a=bk=d=h=A([-10.,1.,0.])
    shoes=b.shoes(c)
    return dict(shoeL=shoes["L"],shoeR=shoes["R"],place=1+SETS.index(name),cheek=(.004,.09,.001),belly=body,haunch=hip,pawA=a,pawB=bk,pawC=d,pawD=h,
                beam=b.GRILLE+[0,.36*(1-c['aim']),-.28*(1-c['aim'])],shine=float(1-c['crouch']))

def draw(f,layers,*,readback=None):
    return scope.render([sets[play.cut[f]['set']]]+layers,play.lenses[f],lights(f),readback=readback)
