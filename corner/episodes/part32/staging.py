"""A Few Words. Three angles of the same church and the receiver across the street."""
from pathlib import Path
import numpy as np
import look, play, business
from ensemble import men
from model import Mesh, rx, ry, rz
from directions import when
import scenery, street_life

palette=men

def bulletin(m,f):
    m.box([0,.127,0],[.235,.254,.007],'f9e6be','grain',4,31)
    m.quad([[x,.13+y,.004] for x,y in [(-.065,-.091),(.065,-.091),(.065,.091),(-.065,.091)]],'ffffff','photo',spec=41)
    for y in [.02,.238]:
        scenery.gold(m,[0,y,.004],[.207,.006,.003])

PROPS={'program':bulletin}

def actor(k,f,batch_type=Mesh):
    p,m=play.person(k,f,batch_type)
    return dict(mesh=m.pack(),bind=play.cast[k].bind,uniforms=dict(cabin=2,artist='MGABPW'.index(k),anchor=p['S'],speech=float(p['talk'])))

def stage(width,samples):
    global scope, sets
    source=Path('library/vehicles/pink_coupe/v1/actors.glsl').read_text()+Path(__file__).with_name('chapel.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=men.SAMPLERS,episode=source,once=samples==4)
    men.upload(scope)
    street_life.upload(scope)
    # The likeness on the easel is a sitting with this film's Marv.
    image=scope.render([actor('M',0)],([-.06,1.32,1.7],[0,1.218,.09],23),dict(van=0,lit=0.),clear=(.45,.36,.27))
    h,w=image.shape[:2]
    scope.plain("photo",image[int(.063*h):int(.858*h)])
    sets={k:dict(draws=scope.upload(scene().pack()),uniforms=dict(cabin=0))
          for k,scene in zip(('altar','van','pew'),(scenery.altar,scenery.van,scenery.pew))}
    for name in ('broadcast','parking','poet'):
        m=Mesh()
        scenery.congregation(m,name)
        sets[name]=dict(draws=scope.upload(m.pack()),uniforms=dict(cabin=0))
    return scope

def prepare(f,batch_type=Mesh):
    shot=play.cut[f]
    layers=[]
    if shot['set']=='altar':
        m=batch_type()
        scenery.lectern(m,f,when('moment.snap'),when('moment.click'))
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    if shot['id']=='broadcast':
        m=business.draw(batch_type(),f,['program'])
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    for k in shot['visible']:
        layers.append(actor(k,f,batch_type))
    return layers

def draw(f,layers,*,readback=None):
    place=play.cut[f]['set']
    crowd=[sets[play.cut[f]['id']]] if place=='pew' else []
    return scope.render([sets[place],*crowd,*layers],play.lenses[f],
                        dict(lit=float(f<when('moment.click')),van=int(place=='van')),readback=readback)
