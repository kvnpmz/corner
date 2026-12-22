"""Two layers of real windshield transmission outside. One unbroken space inside."""
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from model import Mesh,A,rx,ry,rz,norm,mix
import play,look,pink_coupe as coupe,blocking as b,stalls,hotel
from ensemble import men
palette=men
HERE=Path(__file__).parent

def fit(k,m):
    if k=='G':m.design.update(tie=None,crown=None)
    if k=='M':
        # Isolate the lower-lid squeeze and cheek compression from speech animation.
        expression=m.expression
        def strain(p):
            face=expression(p)
            t=p['c']['clock']
            pinch=b.phase(t,409,429,473,507)
            air=p['c']['puff']
            if pinch or air:
                x,y,z=m.d['base'].T
                front=np.clip((z-.035)*20,0,1)
                cheeks=np.exp(-((abs(x)-.048)/.027)**2-((y+.049)/.027)**2)*front
                face[:,0]+=.009*air*cheeks*np.sign(x)
                face[:,2]+=.007*air*cheeks
                face[:,1]+=.0038*pinch*np.exp(-((abs(x)-.033)/.019)**2-((y+.014)/.011)**2)*front
            return face
        m.expression=strain
    if k=='B':
        m.design['shoes']=['241819','331715','5f2920','97381c','802119','512420','683122','381714']

def pose(k,f):
    return b.solve(k,play.row(k,f),f)

def headset(m,p):
    c=p['c']
    with m.at(p['H'],p['R']['head']):
        right=A([-.113,-.013,.002])
        left=b.cup(c)
        for s,q in [(-1,right),(1,left)]:
            with m.at(q,rz(-14*s*c['cup'])):
                m.ball([0,0,0],[.031,.077,.066],'151325','rib',12,.49,8)
                m.ball([s*.025,0,0],[.021,.065,.056],'384053','metal',10,.44,8)
                m.tube([[s*.036,0,0],[s*.049,0,0]],.033,'191c29','metal',12,.4,8)
                m.tube([[s*.048,0,0],[s*.05,0,0]],.025,'b69259','metal',12,.42,8)
        band=[right,[-.12,.095,-.006],[-.088,.169,-.009],[0,.197,0],[.088,.163,0],mix(left,[.10,.162,.003],.52),left]
        m.tube(band,.014,'222333','rib',7,.41,8)
        m.tube(A(band)+[0,0,.011],.004,'827262','metal',5,.4,8)
        m.tube([[-.139,-.028,.01],[-.135,-.062,.085],[-.091,-.085,.148],[-.045,-.08,.151]],.005,'252228','metal',7,.46,8)
        m.ball([-.041,-.08,.15],[.023,.015,.015],'1c1821','rib',9,.51,8)
    S,C=p['S'],p['C']
    pts=A([[-.725,1.117,-.45],S+C@[-.172,.044,.041],S+C@[-.136,.011,.146],
        S+C@[-.073,-.105,.206],S+C@[.062,-.292,.19],p['P']['root']+[.174,.068,.149],[-.118,.385,-.119]])
    for a,z in zip(pts,pts[1:]):
        wide=A([.020,.014,0])
        m.quad([a-wide,a+wide,z+wide,z-wide],'221d26','rib',tile=(.46,1),spec=8)
        m.tube([a+wide,z+wide],.002,'675858','cloth',4,.5,8,cap=False)

def details(k,m,p):
    if k=='G':headset(m,p)
    if k=='M':
        c=p['c']
        with m.at(p['H'],p['R']['head']):
            m.ball([-.089,-.017,.009],[.017,.025,.021],'202330','metal',8,.3,8)
            m.ball([-.104,-.014,.01],[.005,.012,.012],'5c7491','metal',8,.5,8)
            if c['water']>.01:
                for s in (-1,1):
                    v=c['water']
                    m.ball([s*.035,-.013-.011*v,.091],A([.004,.008,.003])*v,'b1dada','metal',6,.6,8)
            if c['swallow']>.01:
                m.ball([0,-.154+.019*c['swallow'],.057],[.019,.027,.016],'ae6942','flesh',8,.5,5)
        with m.at(p['S'],p['C']):
            m.box([.117,-.066,.139],[.067,.018,.012],"bc112b","cloth",8,8,rot=rz(10))
    if k=='B':
        with m.at(p['P']['wrist.R']+[-.007,-.489,-.032],ry(90)):
            stalls.luggage(m)
        with m.at(p['H'],p['R']['head']):
            m.ball([0,.075,.005],[.12,.073,.15],'835437','cloth',10,.35,8)
            m.ball([0,.041,.044],[.127,.012,.164],'543526','cloth',10,.33,8)
            m.ball([0,-.061,.099],[.033,.009,.009],'422817','locks',7,.42,8)
    if k=='P':
        with m.at(p['H'],p['R']['head']):
            m.lathe([0,0,0],[(.042,.107,.127),(.105,.115,.139),(.112,0,0)],'992626','cloth',10,.42,8)
            m.lathe([0,0,0],[(.041,.109,.128),(.052,.11,.131)],'ffcf5a','metal',10,.41,8)
        with m.at(p['S'],p['C']):
            for h in range(3):
                for s in (-1,1):m.ball([.088*s,-.093-h*.075,.169],.013,'dda75a','metal',6,.5,8)

def prepare(f,batch_type):
    shot=play.cut[f]
    street=shot['set']=='street'
    layers=[]; extra=batch_type()
    t=round(play.row('M',f)[play.columns.index('clock')])
    for k in shot['visible']:
        if k=='B' and not street:continue
        p,m=play.person(k,f,batch_type)
        data=m.pack()
        for v in data.values():
            tag=v[:,11];tag[(tag>=0)&(tag<10)]+=20
        layers.append(dict(mesh=data,bind=play.cast[k].bind,uniforms=dict(artist='MGFBP'.index(k),cabin=2,
            anchor=p['S'],speech=float(p['talk']))))
        if k=='M':stalls.applicator(extra,p['c'])
    if not street:
        if 'B' in shot['visible']:stalls.neighbour(extra,t)
        if 'M' in shot['visible'] and shot['camera'] not in ('foot','trigger'):stalls.paper(extra,t)
        elif t>=b.SNAP and 'M' not in shot['visible']:stalls.bug(extra,t,None)
    if extra.batches:layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    return layers

def stage(width,samples):
    global scope,street,tiles,car,under
    src='\n'.join(path.read_text() for path in [coupe.HERE/'coupe.glsl',coupe.HERE/'actors.glsl',HERE/'interior.glsl',HERE/'staging.glsl'])
    scope=look.Look(width,samples=samples,episode=src,samplers=coupe.SAMPLERS,once=samples==4)
    coupe.upload(scope);men.upload(scope);hotel.textures(scope)
    tex=scope.ctx.texture((scope.w,scope.h),4,dtype='f2')
    scope.atlas['inside']=tex
    scope.interior=scope.ctx.framebuffer([tex])
    street=dict(draws=scope.upload(hotel.set_mesh()),uniforms=dict(cabin=0))
    tiles=dict(draws=scope.upload(stalls.room()),uniforms=dict(cabin=0))
    def parked(glass):
        row=coupe.layers(cast="",glass=glass)[0]
        if glass:
            row['uniforms']['coupeTransmission']=.954
            row['bind']=dict(coupeView='inside')
        row['draws']=scope.upload(row.pop('mesh'))
        return row
    car,under=parked(True),parked(False)
    return scope

def draw(f,layers,*,readback=None):
    return expose(f,layers,play.lenses[f],readback)

def expose(f,layers,lens,readback=None):
    outer=play.cut[f]['set']=='street'
    values=dict(mode=0,cabin=0,travel=0.,time=f/30,stock=0,testLight=0,tiled=int(not outer))
    if outer:
        scene=[street]+list(layers)
        scope.render(scene+[under],lens,values,clear=(.55,.71,.89))
        scope.ctx.copy_framebuffer(scope.interior,scope.out)
        return scope.render(scene+[car],lens,values,clear=(.55,.71,.89),readback=readback)
    t=round(play.row('M',f)[play.columns.index('clock')])
    values.update(cup=stalls.case_origin(t),leftBoot=stalls.shoe(t,1)[0],rightBoot=stalls.shoe(t,-1)[0])
    return scope.render([tiles]+layers,lens,values,readback=readback)
