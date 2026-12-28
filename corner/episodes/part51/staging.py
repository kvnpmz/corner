"""Two o'clock in Marv's office. One return wall, one closed door."""
from pathlib import Path
import numpy as np
from model import A, Mesh, ry,rx,rz
from ensemble import men, studio
import fittings
import business,look,play,street,marv_pistol,pink_coupe as coupe
from motion import ease,mix
from directions import when
from blocking import BANG, DOWN, TOP, SIREN

palette=men

def box(m,p,sz,c,tex='elm',spec=33,turn=None):
    m.box(p,sz,c,tex,2.6,spec,rot=turn)

def office():
    m=Mesh()
    box(m,[0,-.04,.5],[8,.08,8],'83573d',spec=30)
    box(m,[0,2.96,.5],[8,.1,8],'c5b599','plaster',32)
    for origin,angle,width in [([.8,0,.56],-90,4.17),([-.97,0,-1.48],0,3.56)]:
        with m.at(origin,ry(angle)):
            box(m,[0,1.48,-.045],[width,3.02,.09],'679499','plaster',32)
            for y,size,c in [(.405,.81,'45403b'),(.11,.15,'49332b'),(.808,.087,'996340'),(.86,.016,'d39956'),(2.83,.16,'704734'),(2.73,.032,'9f714e')]:
                box(m,[0,y,.016],[width,size,.056 if size<.7 else .024],c)
            for z in np.arange(-width*.5,width*.5,.363):
                box(m,[z,.455,.03],[.041,.63,.05],'69412f')
    # Conduit stops at the cast metal bracket.
    for z in [.52,.55]:
        m.tube([[.746,2.84,z],[.746,2.28,z]],.011,'403638','metal',7,.35,33)
    box(m,[.765,2.236,.49],[.094,.398,.41],'3f3835','metal')
    box(m,[.713,2.224,.49],[.022,.339,.35],'805137','metal')
    # Desk and chair
    box(m,[-.08,.715,.57],[1.45,.07,.76],'945637','elm',34)
    box(m,[-.08,.667,.57],[1.438,.036,.749],'5a3021')
    box(m,[-.08,.655,.57],[1.443,.012,.751],'c78a52')
    box(m,[-.08,.351,.897],[1.33,.66,.06],'5e3528')
    for x in [-.655,.495]:
        box(m,[x,.33,.58],[.191,.66,.65],'5e3925')
    box(m,[0,.44,0],[.488,.067,.46],'5c3529')
    box(m,[0,.805,-.193],[.503,.76,.088],'503128')
    box(m,[0,.863,-.143],[.462,.601,.065],'664137','cloth')
    fittings.dress(m)
    return m

def horn(m,t):
    if t>19: return
    u=max(0,t)/30
    with m.at(SIREN+[-.46*u,-4.93*u*u,.35*u],ry(-90)@rx(305*u)@rz(211*u)):
        box(m,[0,0,-.056],[.304,.308,.151],'a01e17','metal')
        for y,r,c in [(.165,.148,'392828'),(.196,.133,'ca431e'),(.229,.121,'ff3030')]:
            m.tube([[0,y-.022,-.035],[0,y+.024,-.035]],r,c,'metal',16,.4,33)
        m.tube([[0,.238,-.035],[0,.345,-.035],[0,.392,-.035],[0,.414,-.035]],
               [.121,.119,.098,.05],'fd130b','grain',16,.61,60)
        for z,r,c in [(.022,.151,'4e2320'),(.059,.131,'d9452c'),(.073,.114,'291f21')]:
            m.tube([[0,0,z-.033],[0,0,z]],r,c,'metal',20,.43,33)
        for i in range(-3,4):
            box(m,[0,i*.028,.08],[.225-.008*i*i,.009,.014],'b54b33','metal')
        for x in [-.126,.126]:
            for y in [-.131,.131]:m.ball([x,y,.024],.013,'c49264','metal',6,.6,33)
    if 0<=t<=13:
        rng=np.random.default_rng(5142)
        for i in range(24):
            vel=rng.uniform([-2.2,-1.88,-2.08],[-.35,2.24,1.69])
            p=SIREN+vel*(u+.017)+[0,-4.93*u*u,0]
            m.tube([p,p-vel*.029],.006,'fe9621','grain',4,.2,62 if t<6 else 33)

def pistol(m,f):
    marv_pistol.draw(m,asset=marv_pistol.PROP)
    if 0<=f-BANG<5:
        with m.at(marv_pistol.MUZZLE):marv_pistol.draw(m,f-BANG,marv_pistol.FLASH)

PROPS={'pistol':pistol}

def stage(width,samples):
    global scope,room,road,car,shell
    src=''.join((coupe.HERE/f).read_text() for f in ('coupe.glsl','actors.glsl'))+studio.SHADOWS+Path(__file__).with_name('light.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    men.upload(scope)
    marv_pistol.upload(scope)
    street.textures(scope)
    fittings.artwork(scope)
    global back
    back=dict(draws=scope.upload(street.set_mesh(window=True)),uniforms={'cabin':0})
    road=dict(draws=scope.upload(street.set_mesh()),uniforms={'cabin':0})
    room=scope.upload(office().pack())
    tex=scope.ctx.texture((scope.w,scope.h),4,dtype='f2')
    scope.atlas['inside']=tex
    scope.interior=scope.ctx.framebuffer([tex])
    def parked(glass):
        a=coupe.layers(cast='',glass=glass)[0]
        if glass:
            a['uniforms']['coupeTransmission']=.84
            a['bind']=dict(coupeView='inside')
        a['draws']=scope.upload(a.pop('mesh'))
        return a
    car,shell=parked(False),parked(True)
    return scope

def prepare(f,batch_type=Mesh):
    s=play.cut[f]
    m=batch_type()
    layers=[];shadows=[]
    for k in s['visible']:
        p,batch=play.person(k,f,batch_type)
        layers.append(dict(mesh=batch.pack(),bind=play.cast[k].bind,uniforms=dict(cabin=2,artist='MGO'.index(k),anchor=p['S'],speech=float(p['talk']))))
        shadows.extend(studio.under(p))
        for side in ('L','R'):
            w=p['P']['wrist.'+side]
            shadows.append(studio.shadow([w[0],TOP,w[2]],(.096,.122),.57*np.exp(-max(0,w[1]-.78)*6)))
    if s['set'] in ('agency','window'):
        g=f-when("moment.day")
        if s['set']=='agency':street.streetlife(m,46+g if g>=0 else 46+f-s['start'])
        if s['set']=='window': shutters(m,g)
        if s['id']=='parked':
            eye,aim,v=play.lenses[f]
            out=eye-aim
            R=ry(np.degrees(np.arctan2(out[0],out[2])))@rx(-np.degrees(np.arcsin(out[1]/np.linalg.norm(out))))
            with m.at(eye,R):fittings.panel(m,0,.373,-1,.612,.079,'next')
    else:
        business.draw(m,f)
        horn(m,f-BANG)
        fittings.leaf(m,f)
        keyring(m,f)
        shadows.append(studio.shadow([-.591,TOP,.721],(.129,.252),.78))
        if f>=DOWN:shadows.append(studio.shadow([-.362,TOP,.486],(.085,.145),.57))
        fp,_=fob(f-when("moment.bump"))
        shadows.append(studio.shadow([fp[0],TOP,fp[2]],(.051,.072),.63*np.exp(-max(0,fp[1]-.76)*11)))
    return [dict(mesh=m.pack(),uniforms=dict(cabin=0,**studio.shades(shadows))),*layers]

def draw(f,layers,*,readback=None):
    lens=play.lenses[f]
    s=play.cut[f]
    common=dict(time=f/30,flash=0.,siren=SIREN,alert=float(f<BANG),blast={BANG:1.,BANG+1:.40,BANG+2:.12}.get(f,0.))
    if s['set'] in ('agency','window'):
        g=f-when("moment.day")
        if s['set']=='agency' and g<0:g=f-when('moment.bump')
        common['flash']=float(max([ease(g,i-1,i+.2)*(1-ease(g,i+9,i+13)) for i in (0,24,48)]))
        scene=[road if s['set']=='agency' else back,*layers]
        scope.render(scene+[car],lens,common,clear=(.55,.71,.89))
        scope.ctx.copy_framebuffer(scope.interior,scope.out)
        return scope.render(scene+[shell],lens,common,clear=(.55,.71,.89),readback=readback)
    return scope.render([dict(draws=room,uniforms=layers[0]['uniforms']),*layers],lens,common,readback=readback)

from ensemble import hands

def details(k,b,p):
    if k=='O':fittings.uniform(b,p)

KEY=A([.361,.764,.252])
def fob(t):
    up=ease(t,18,26)-ease(t,32,40)
    return KEY+up*A([-.027,.134,.042]),ry(-18-28*up)@rx(39*up)@rz(-13*up)

def keyring(m,f):
    t=f-when('moment.bump')
    with m.at(*fob(t)):
        box(m,[0,0,0],[.056,.021,.091],'232332','metal')
        box(m,[0,-.001,0],[.057,.003,.092],'bb9c63','metal')
        box(m,[0,.011,0],[.051,.005,.086],'1c1f28','rib')
        with m.at([0,.014-.003*(ease(t,-2,0)-ease(t,5,8)+ease(t,26,29)-ease(t,30,35)),.013]):
            box(m,[0,0,0],[.042,.005,.042],'eb251a','grain',61)
            box(m,[-.008,.0031,0],[.009,.001,.01],'fff0bb','grain',61)
            m.quad([[-.006,.0038,-.005],[-.006,.0038,.005],[.005,.0038,.012],[.005,.0038,-.012]],'fff4c1','grain',spec=61)
            for i in (1,2):
                q=np.linspace(-.83,.83,6)
                m.tube([[.004+.006*i*np.cos(a),.0036,.006*i*np.sin(a)] for a in q],.001,'fff4c1','grain',4,.3,61)
        box(m,[0,.014,-.022],[.041,.004,.012],'545160','metal')
        pts=[[.021*np.cos(v),-.005,.062+.022*np.sin(v)] for v in np.linspace(0,2*np.pi,17)]
        m.tube(pts,.003,'e4c195','metal',6,.43,33)
        for i in [-1,1]:
            with m.at([i*.011,-.009+i*.002,.082],ry(i*32)@rx(33*(ease(t,18,26)-ease(t,32,40)))):
                m.tube([[0,-.001,0],[0,.002,0]],.015,'cc9b52' if i>0 else 'c6c4b6','metal',10,.55,33)
                box(m,[0,0,.034],[.012,.004,.05],'dfbe74' if i>0 else 'beb8a4','metal')
                for z in [.027,.045,.052]:box(m,[i*.007,0,z],[.006,.004,.005],'d2b272','metal')

WIN=ry(38.15)
EYE=A([4.91,1.8,6.64])
def shutter_point(g):
    return EYE+WIN@[.065,-.107-.292*ease(g,43,81),-1.386]

def shutters(m,g):
    with m.at(EYE,WIN):
        for x in [-.54,.54]:
            box(m,[x,0,-1.53],[.103,2.2,.21],'663e2b')
        for y in [-.877,.695]:
            box(m,[0,y,-1.51],[1.23,.118,.234],'754631')
        for i in range(11):
            y=.618-.148*i
            close=ease(g-1.2*i,42,72)
            with m.at([0,y,-1.501],rx(-5+83*close)):
                box(m,[0,0,0],[1.012,.009,.158],'c3a16d' if i%2 else 'caa777')
                box(m,[0,.001,.075],[1.011,.008,.009],'986443')
        for x in [-.397,.406]:
            box(m,[x,-.086,-1.426],[.018,1.511,.009],'795235','rib')
        p=WIN.T@(shutter_point(g)-EYE)
        m.tube([[.065,.682,-1.426],p],.005,'684931','rib',5,.6,33)
        m.tube([p-[0,.064,0],p+[0,.065,0]],.016,'623b2c','elm',7,.7,33)
        m.ball(p-[0,.06,0],.021,'a37141','metal',7,.54,33)

def pose(k,f):
    p=business.pose(k,f)
    if k=='G' and play.cut[f]['set']=='window':
        g=f-when('moment.day')
        a=hands.touching('L',shutter_point(g),[-.35,-1,.4],[-.79,.03,-.38],[.49,.16,-.83],'wheel','pinch')
        p=hands.repose(p,{'L':a})
    if k!='M':return p
    t=f-when('moment.bump')
    if -35<=t<66:
        rest=hands.spec([.218,.81,.31],[.55,-1,-.6],[-.3,-.1,.95],[-.08,-1,-.08])
        u=ease(t,-9,1)
        high=hands.spec([.176,1.186,.465],[.95,-.48,.51],[-.18,.8,.51],[-1,.15,-.04],'loose')
        low=hands.spec([.313,.926,.516],[.72,-1,-.15],[-.03,.21,1],[-.97,-.12,0],'loose')
        a=hands.blend(rest,(ease(t,-32,-10),high))
        a=hands.blend(a,(u,low))
        kpos,r=fob(t)
        arm=hands.touching('L',kpos+r@[0,.021+.014*(1-ease(t,24,29)),.013],[1,-.55,-1],r@[-.29,-.32,.88],r@[-.91,-.42,-.34],'hold','thumb')
        a=hands.blend(a,(ease(t,5,18),arm,[.036,.084,.019]))
        a=hands.blend(a,(ease(t,41,59),rest,[-.037,.061,-.014]))
        p=hands.repose(p,{'L':a})
    return p
