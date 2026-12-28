"""Fifth Street. Faces, tray return, register and the coupe in one space."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from ensemble import men as palette, studio
import look, play, business, street, marv_pistol, pink_coupe as coupe
from model import A, Mesh, ry, rx, rz
from motion import ease

def paper_maps(scope):
    for banknote in [True,False]:
        w,h=(416,188) if banknote else (392,545)
        im=Image.new('RGB',(w,h),'#d0daa1' if banknote else '#ffecca')
        d=ImageDraw.Draw(im)
        def text(x,y,s,size,color,serif=False):
            face='library/cast/DejaVuSerif-Bold.ttf' if serif else 'engine/fonts/Inter-Bold.ttf'
            d.text((x,y),s,font=ImageFont.truetype(face,size),fill='#'+color,anchor='mm')
        if banknote:
            for p in (5,14,19):d.rectangle((p,p,w-p,h-p),outline='#385438',width=3)
            d.ellipse((102,25,314,163),fill='#526844')
            text(208,91,'50',127,'faf1bf',True)
            for x in [61,354]:
                text(x,62,'50',50,'30533c',True)
                text(x,126,'$',48,'5a7e48',True)
        else:
            d.rectangle((12,12,380,529),outline='#996748',width=3)
            d.rectangle((13,13,379,90),fill='#154545')
            text(196,50,'SIGN IN',57,'fff3cf')
            for j in range(8):
                y=118+51*j
                d.line([14,y+26,378,y+26],fill='#998c6e',width=2)
                text(58,y,str(31+j),30,'753c2e')
                text(204,y,'Marv',37,'2a3a54',True)
                d.line([307,y,320,y+12,349,y-15],fill='#165159',width=5)
            d.line([105,92,105,528],fill='#9d795b',width=3)
        scope.map('bill' if banknote else 'register',np.array(im)/255)

def cash(m,f):
    for j in range(3):
        with m.at([0,-.003*j,.0008*j],rz(3*j)):
            m.box([0,.034,0],[.17,.076,.001],'a1ab73','grain',5,32)
            street.wall(m,0,.034,.0006,.17,.075,'ffffff','bill',33)
def sheet(m,f):
    if f>=1320:return
    m.box([0,.094,0],[.207,.249,.004],'c29c6d','grain',4,32)
    street.wall(m,0,.094,.0022,.204,.247,'ffffff','register',33)
    with m.at([0,0,-.0022],ry(180)):
        street.wall(m,0,.094,0,.204,.247,'ffffff','register',33)

def tray(m,f):
    m.box([0,.013,0],[.377,.01,.225],'efe9cf','plaster',3,32)
    for s in (-1,1):
        m.box([.185*s,.019,0],[.009,.026,.225],'93b7b0','metal',2,32)
        m.box([0,.019,.109*s],[.37,.026,.009],'93b7b0','metal',2,32)
def pistol(m,f):
    marv_pistol.draw(m,asset=marv_pistol.PROP)
def doorframe(m,f):
    m.box([0,0,0],[.03,.072,.027],'db807b','metal',2,40,rot=rx(17))
PROPS=dict(doorframe=doorframe,cash=cash,tray=tray,sheet=sheet,pistol=pistol)

def car(f):
    travel=max(0,(f-1596)/30)**2*2.59
    from blocking import doorangle
    angle=doorangle(f)
    return coupe.Controls(door_left=angle,travel=travel),A([-.34+travel,0,3.53]),ry(90)

def pose(k,f):
    if f>=1580:
        from pink_coupe.fittings import ride
        controls,pos,rot=car(f)
        return ride(f,driver=k=='G',controls=controls,pos=pos,rot=rot,channels=dict(smile=-.48 if k=='M' else -.1))
    return business.pose(k,f)

def details(k,m,p):
    if k!='M' or p.get('sit'):return
    with m.at(p['P']['root'],p['R']['root']):
        with m.at([-.207,-.046,.226]):
            m.tube([[0,-.105,0],[0,-.076,0],[0,.046,0],[0,.077,0]],[.035,.043,.058,.058],'492724','grain',9,.51,32)
            m.box([0,.021,-.114],[.056,.116,.15],'3e2222','grain',4,32)
            m.box([-.001,.065,.018],[.106,.043,.127],'6a3826','grain',4,32)
            m.ball([-.055,.065,.028],.008,'d5a461','metal',6)
def stage(width,samples):
    global scope,road,parked
    src=''.join((coupe.HERE/f).read_text() for f in ('coupe.glsl','actors.glsl'))+studio.SHADOWS+Path(__file__).with_name('street.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    street.paint_signs(scope)
    paper_maps(scope)
    road=dict(draws=scope.upload(street.avenue()),uniforms={'cabin':0})
    controls,pos,rot=car(0)
    parked=coupe.layers(controls,cast='',pos=pos,rot=rot,omit=('glass_L','glass_R'))[0]
    parked['draws']=scope.upload(parked.pop('mesh'))
    return scope

def prepare(f,batch_type=Mesh):
    layers=[];spots=[]
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        spots.extend(studio.under(p))
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,uniforms=dict(cabin=2,artist='MGR'.index(k),anchor=p['S'],speech=float(p['talk']))))
    names=[k for k in PROPS if (k!='sheet' or 'G' in play.cut[f]['visible'])]
    props=business.draw(batch_type(),f,names).pack()
    if props:layers.append(dict(mesh=props,uniforms=dict(cabin=0)))
    return [studio.shades(spots),*layers]

def draw(f,layers,*,readback=None):
    controls,pos,rot=car(f)
    scene=[road,*layers[1:]]
    common=dict(time=f/30,distanceRun=controls.travel,**layers[0])
    lens=play.lenses[f]
    if f>=1436:
        return coupe.through_glass(scope,lens,controls,cast='',pos=pos,rot=rot,omit=('glass_L','glass_R'),scene=scene,common=common,readback=readback)
    return scope.render(scene+[parked],lens,common,clear=(.52,.699,.92),readback=readback)
