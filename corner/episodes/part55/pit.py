"""Bay nine. The sight line from the ramp meets the hinge side of the vault."""
from math import pi,sin,cos
import numpy as np
from model import Mesh, A, rx,ry,rz
from motion import ease as e, pulse
import lettering

BRASS='eab04d'
HONEY='ffdc86'
COLD='294553'
TRIM='152537'
IVORY='ffeac3'
IRON='54717b'
FLAGS=[
 ['1a3d74','fff5da','be2636'],['154d49','fff3d5','d68c2e'],['a42836','fff1d5','194179'],
 ['202032','c62031','ffbd46'],['187167','eee8d4','d33031'],['c73138','fff2ce','c73138'],
 ['144c92','e2cb4b','b2242e'],['fffce4','b22035','fffce4'],['248899','ede5ca','334c81'],
 ['ba2329','edc841','b82427'],['166163','df3330','14574d'],['133b77','f7e6cd','123871']]


def insignia():
    """The same cloth devices on the big corner banners and the two towels."""
    blue,red,linen='123f90','bf1425','fff8e4'
    def flag(p,russia,x,y,w,h):
        def rect(a,b,c,d,ink):
            p.draw.rectangle((x+w*a,y+h*b,x+w*c,y+h*d),'#'+ink)
        rect(-.013,-.022,1.013,1.022,'f9cd78')
        if russia:
            for i,c in enumerate([linen,'104bc4','eb1220']):rect(0,i/3,1,(i+1)/3,c)
            return
        for i in range(13):rect(0,i/13,1,(i+1)/13,red if i%2==0 else linen)
        rect(0,0,.406,7/13,'132c68')
        for j in range(9):
            for i in range(6-j%2):
                a=x+.406*w*(i+.5+.5*(j%2))/6
                b=y+h*7/13*(j+.5)/9
                p.draw.polygon([(a+sin(k*pi/5)*h*(.027 if k%2==0 else .011),
                                 b-cos(k*pi/5)*h*(.027 if k%2==0 else .011)) for k in range(10)],'#'+linen)
    out={}
    for visitor,name,c in [(False,'USA',blue),(True,'RUSSIA',red)]:
        patch=lettering.Page(302,192,'172232')
        flag(patch,visitor,9,10,284,172)
        out[name+'patch']=patch.grain(55)
        cloth=lettering.Page(960,330,c)
        for y in [14,311]:cloth.draw.rectangle([0,y,959,y+6],'#efbf69')
        flag(cloth,visitor,37,54,360,222)
        cloth.fit(name,(428,88,929,242),linen)
        out[name+'corner']=cloth.grain(44,.056)
    board=lettering.Page(840,258,'161d29')
    flag(board,False,24,31,295,193)
    flag(board,True,521,31,295,193)
    board.fit('VS',(347,66,493,192),'ffcf79')
    out['match']=board.grain(56)
    won=lettering.Page(840,258,blue)
    flag(won,False,24,35,282,188)
    won.fit('USA WINS',(336,24,814,113),linen)
    won.draw.rectangle((329,133,820,239),'#0a352f')
    won.fit('NO WAR',(348,145,802,226),'93ffba')
    out['won']=won.grain(57)
    return out


def corner(m,x,z,visitor):
    # Two clips off the brass rod, with the lower edge free.
    with m.at([x,2.805,z]):
        for a in (-1,1):
            m.tube([[a*1.066,.109,0],[a*1.066,-.057,.02]],.015,HONEY,'metal',6)
        m.tube([[-1.26,0,0],[1.26,0,0]],.02,BRASS,'metal')
        def cloth(u,v):
            return [2.44*(u-.5),-v*(.788+.053*sin(pi*u)),.028*sin(26*u)+.038*v]
        for j in range(26):
            a,b=j/26,(j+1)/26
            m.quad([cloth(a,1),cloth(b,1),cloth(b,0),cloth(a,0)],'ffffff',
                   'RUSSIAcorner' if visitor else 'USAcorner',tile=(b-a,1),ofs=(a,0),spec=61)


def regalia(m,x,y,z,colors,i):
    with m.at([x,y,z],ry(7*sin(i*3))):
        for j,c in enumerate(colors):
            for k in range(3):
                t=j*3+k
                def point(n,v):
                    a=n/9
                    return [(a-.5)*.66+.032*v*sin(i),-.06-v*(.93+.043*sin(7*a+i)),
                            .038*sin(18*a+.54*i)+.06*v]
                m.quad([point(t,1),point(t+1,1),point(t+1,0),point(t,0)],c,'cloth',(.5,1))
        for s in (-1,1):
            m.tube([[.27*s,-.11,.027],[.27*s,.04,0]],.012,BRASS,'metal',6)
        m.tube([[-.345,-.057,0],[.345,-.057,0]],.018,BRASS,'metal')


def pillar(m,x,z):
    with m.at([x,0,z]):
        for y,h,w,c in [(0,3.96,.6,'697778'),(0,1.4,.62,COLD),(1.28,.13,.629,BRASS),(.04,.16,.646,TRIM),(3.37,.38,.88,COLD)]:
            m.box([0,y+h/2,0],[w,h,w],c,'plaster',.92)
        for i in range(4):
            with m.at(rot=ry(90*i)):
                lettering.hang(m,'level',.5,.48,[0,1.96,.303])
                for s in (-1,1):
                    m.box([s*.233,.81,.322],[.046,1.08,.036],TRIM,'metal')


def shell(place):
    m=Mesh()
    m.box([0,-.08,0],[26,.16,25],'66616b','plaster',.4)
    for i in range(-4,5):
        x=i*2.76
        if place!='ramp':m.box([x,.001,-1],[.07,.002,16],'cdb78d','plaster',1)
        m.box([x,3.65,0],[.24,.36,24],COLD,'plaster')
        for z in (-5.4,.65,7.45):
            m.box([x+1.17,3.45,z],[1.91,.14,.35],TRIM,'metal')
            for dz in (-.08,.08):
                m.box([x+1.17,3.36,z+dz],[1.79,.052,.061],'ffefce','grain',spec=-1)
        if i%2 and place!='ramp': 
            for z in (-4.68,5.98):pillar(m,x,z)
    for z in ([] if place=="ramp" else [-5.19,4.96,-2.95]):
        m.box([0,.002,z],[22,.002,.058],'ddaa6e','plaster',.88)
    m.box([0,3.97,0],[26,.42,25],'253442','plaster')
    for s in (-1,1):
        for angle in (0,90):
            with m.at(rot=ry(angle+(180 if s==-1 else 0))):
                m.box([0,1.95,-8.29],[20,4,.25],'566575','plaster',.66)
                for y,h,c in [(.67,1.35,COLD),(1.26,.13,BRASS),(.145,.26,TRIM)]:
                    m.box([0,y,-8.12],[20,h,.112],c,'plaster')
                for i in range(-4,5):
                    m.box([2*i,2.576,-8.09],[.048,2.75,.16],TRIM,'metal')
                    for j in range(5):
                        m.box([2*i+.76,2.28+.076*j,-8.13],[1.28,.048,.18],TRIM,'metal')
    for z in (-3.66,3.25):
        for h,d,c in [(3.24,.083,'ac4632'),(3.02,.051,'475666'),(2.887,.04,BRASS)]:
            m.tube([[-10,h,z],[10,h,z]],d,c,'metal',10)
            for x in range(-7,8,2):
                m.tube([[x-.04,h,z],[x+.04,h,z]],d+.017,TRIM,'metal',10)
        if place in ("door","lane") and z>0:continue
        if place=='ramp' and z>0:continue
        team=place in ('bay','visitors') and z<0
        if team:corner(m,.44,z,place=='visitors')
        for i,colors in enumerate(FLAGS):
            if team and 4<=i<=8:continue
            regalia(m,.877*(i-5.5),2.89,z,colors,i)
    return m


def gallery(m):
    # Inset wheels and pipes on the garage bulkhead.
    for s in (1,):
        with m.at([s*2.38,0,0]):
            for a,d,c in [(-.18,.078,'ab482e'),(.08,.045,BRASS)]:
                m.tube([[a,.01,.1],[a,2.62,.1],[a+.23,2.96,.1],[a+.23,3.72,.1]],d,c,'metal',10)
                for y in (.29,1.34,2.48):
                    m.tube([[a,y,.1],[a,y+.08,.1]],d+.016,TRIM,'metal',10)
            m.box([0,1.95,.16],[.7,.64,.09],COLD,'metal')
            lettering.hang(m,'level',.59,.55,[0,1.95,.213])


def vault(m):
    gallery(m)
    for s in (-1,1):
        for y,h,c in [(1.96,4,'617681'),(.56,1.16,'2b4954'),(1.157,.115,BRASS),(.065,.13,TRIM)]:
            m.box([s*4.427,y,-.26],[7.16,h,.39 if h==4 else (.445 if h==1.16 else .49)],c,'plaster',.86)
        m.box([s*.863,1.2,0],[.173,2.43,.28],TRIM,'metal')
        m.box([s*.91,1.2,.137],[.081,2.37,.052],IRON,'metal')
        for y in np.arange(.18,2.4,.31):
            m.ball([s*.907,y,.166],.02,'8c9e9d','metal',6)
        for y in (.3,1.16,2.03):
            m.lathe([s*.784,y,.136],[(0,.064),(.19,.064)],TRIM,'metal',10)
        m.box([s*.55,.006,.266],[.43,.01,.058],BRASS,'plaster')
    m.box([0,3.14,-.25],[1.8,1.71,.42],'637789','plaster')
    m.box([0,1.2,-.486],[1.72,2.43,.52],'142332','metal')
    m.box([0,2.384,.017],[1.897,.174,.253],TRIM,'metal')
    m.box([0,2.709,.099],[1.493,.532,.181],TRIM,'metal')
    m.box([0,2.709,.194],[1.43,.466,.012],BRASS,'metal')
    m.box([0,.009,.1],[1.75,.016,.259],'9e8851','metal')
    m.box([-1.42,1.68,.04],[.658,.67,.149],TRIM,'elm')
    m.box([-1.42,1.68,.127],[.612,.618,.037],'814335','elm')
    for x in (-1.67,-1.17):
        for y in (1.435,1.925):m.ball([x,y,.152],.019,BRASS,'metal',8)
    lettering.hang(m,'round',.54,.13,[-1.42,1.248,.067])
    m.box([1.42,1.57,.014],[.35,.51,.16],'394655','metal')
    for y in range(8):m.box([1.42,1.398+.046*y,.109],[.29,.02,.043],'1b2236','metal')


def angle(f):
    return 88*(e(f,1388,1409)-e(f,1540,1560)+e(f,1620,1630)-e(f,1654,1681))


def vault_motion(m,f):
    green=f>=1646
    lettering.hang(m,'won' if green else 'match',1.399,.431,[0,2.709,.205],spec=61)
    m.box([0,2.41,.177],[.53,.071,.069],'7cfebe' if green else 'ff4e32','grain',spec=-1)
    with m.at([.785,0,.107],ry(angle(f))):
        m.box([-.785,1.154,-.039],[1.564,2.309,.144],TRIM,'metal')
        m.box([-.785,1.154,.036],[1.5,2.27,.038],IRON,'metal',.72)
        m.box([-.785,1.157,.071],[1.3,1.946,.047],'273945','metal')
        m.box([-.785,1.157,.093],[1.195,1.841,.038],'49616e','metal',.63)
        for s in (-1,1):
            for j in range(10):
                m.ball([-.785+s*.697,.16+.216*j,.062],.024,'94a5ae','metal',6)
            for j in range(6):
                m.ball([-.785+(j-2.5)*.21,1.155+s*1.037,.062],.02,'93a2a4','metal',6)
        for y in (.499,1.858):
            m.box([-.785,y,.15],[1.46,.105,.093],'2b3b44','metal')
            m.box([-.785,y+.039,.198],[1.432,.016,.013],'a89267','metal')
        with m.at([-.785,1.161,.142],rz(-27*e(f,1376,1390)+27*e(f,1557,1563)-24*e(f,1620,1624))):
            m.tube([[0,0,0],[0,0,.142]],.085,'283036','metal',14)
            for a in range(0,360,60):
                with m.at(rot=rz(a)):
                    m.tube([[0,0,.122],[0,.263,.122]],.023,BRASS,'metal')
            m.tube([[.255*cos(a),.255*sin(a),.122] for a in np.linspace(0,pi*2,29)],.032,BRASS,'metal',8,.62,60)
            m.ball([0,0,.15],[.067,.067,.038],HONEY,'metal',10,spec=60)
    # Damped oscillation. The outer seam and the pin move in opposition.
    t=max(0,f-1202)
    wave=np.sin(t*2.04)*np.exp(-t*.123)
    with m.at([-1.42,1.68,.188],ry(16*wave)@rx(90+6*wave)):
        m.lathe([0,0,0],[(-.04,0),(-.04,.234),(-.015,.26),(.007,.26),(.02,.234),(.083,.219),(.116,.167),(.143,.088),(.148,0)],'e69c2b','metal',32,.73,60)
        for y,r,c in [(.014,.254,'ffce5e'),(.046,.237,'904623'),(.055,.232,'ffda70'),(.146,.047,'8a4c25')]:
            m.lathe([0,0,0],[(y,r),(y+.007,r)],c,'metal',32,.58,60)
        m.ball([0,.16,.004],[.029,.026,.029],'ffe595','metal',9,spec=60)


def garage(place):
    m=shell(place)
    if place in ('door','lane'):
        vault(m)
    if place=='ramp':
        # The run leads from the level parking deck up the ramp to the next floor.
        for s in (-1,1):
            m.box([s*1.34,.002,.43],[.075,.003,15],BRASS,'plaster')
            for z in (1.28,3.03,4.78,6.53):
                m.quad([[0,.004,z],[s*.67,.004,z-.44],[s*.67,.004,z-.214],[0,.004,z+.226]],IVORY,'plaster')
        m.box([-2,.32,2.3],[.24,.64,13.24],COLD,'plaster')
        m.box([-2,.48,2.3],[.25,.092,13.24],BRASS,'plaster')
        for z in range(-3,9,2):
            m.tube([[-2,.64,z],[-2,1.125,z]],.038,TRIM,'metal',7)
            for u in (0,.32,.64):
                m.tube([[-1.855,.134,z+u],[-1.855,.397,z+u+.15]],.054,BRASS,'plaster',5)
        for y,col in [(.833,IRON),(1.125,BRASS)]:
            m.tube([[-2,y,-3.43],[-2,y,8.49]],.034,col,'metal',8)
    if place=='visitors':
        m.lathe([0,0,0],[(0,.245),(.045,.245),(.068,.048),(.36,.045),(.37,.246),(.434,.255),(.434,0)],'673433','elm',18)
    return m
