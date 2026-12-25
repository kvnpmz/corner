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

def leaf(m,f):
    scenery.board(m,[-.094,0,0],[.188,.006,.184],'471f24')
    m.box([-.094,.004,.0],[.178,.005,.172],'eeddaa','paper',3,31)
    for i in range(3):
        m.box([-.11,.007,-.011+i*.024],[.114-i*.016,.001,.003],'54392b','elm',2,31)
    m.box([-.094,-.004,0],[.024,.001,.128],'b18b57','elm',2,32)

def button(m,f):
    m.tube([[0,-.004,0],[0,.018,0]],.012,'efe4af','metal',8,.6,32)

PROPS={'program':bulletin,'button':button,'leaf':leaf}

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
          for k,scene in zip(('altar','van','pew','street'),(scenery.altar,scenery.van,scenery.pew,scenery.street))}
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
        scenery.lectern(m)
        business.draw(m,f,['leaf','button'])
        layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    if shot['set']=='pew':
        m=batch_type()
        scenery.glances(m,shot['id'],f)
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
                        dict(lit=float(f<when('moment.click')),van=int(place=='van')),clear=(.51,.69,.85),readback=readback)
