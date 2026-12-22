"""Standing Anywhere. Workers build posed geometry. Only stage and draw own graphics."""
from pathlib import Path
from functools import lru_cache
import numpy as np
from model import Mesh,A,rx,ry,rz
import play,look,pink_coupe as car,marv_pistol
from ensemble import men
import business,trims,blocking as b,city
palette=men
HERE=Path(__file__).parent
stock=False
def fit(k,man):
    if k=='G':man.design.update(crown=None,tie=None)
def pose(k,f):
    p=business.pose(k,play.row(k,f),f,play.columns)
    if k=='G' and f<b.ALLEY:trims.sill(p)
    return p
def details(k,m,p):
    f=p['frame']
    if k=='M':
        trims.earpiece(m,p)
        trims.lining(m,p,f)
    if b.seated(k,f):trims.belt(m,p,1 if k=='M' else -1)
    if k=='G':
        trims.breast_pocket(m,p,.29*(f<1586))
        if f>=b.PLANT:
            trims.rail(m,p)
            with m.at(p['P']['wrist.L'],p['C']):
                m.box([0,.034,0],[.052,.019,.053],'33211b','grain',spec=42)
                m.box([0,.047,0],[.042,.009,.042],'e3d3b4','grain',spec=44)
def retag(pack,k='',f=0,p=None):
    for v in pack.values():
        tag=v[:,11];tag[(tag>=0)&(tag<10)]+=20
        if p and f>=b.PLANT:
            puff=b.slip(f)
            if k=='G':
                up=np.clip((v[:,1]-p['H'][1]-.062)*18,0,1)
                v[:,2]+=.038*up*puff
            if k=='M':
                tail=np.clip((1.-v[:,1])*11,0,1)*(v[:,2]<.05)*(v[:,1]>.745)
                v[:,2]+=.074*puff*tail
                v[:,1]+=.056*abs(puff)*tail
    return pack
def display(scope):
    # An original thread painted at 100 x 212. No status bar or OS furniture.
    from PIL import Image,ImageDraw
    for i in range(6):
        im=Image.new('RGB',(100,212),'#252238');d=ImageDraw.Draw(im)
        rng=np.random.default_rng(102)
        d.rounded_rectangle((14,5,95,151),8,'#f07a99')
        for y in range(14,146,7):
            x=21
            while x<78:
                end=min(88,x+int(rng.integers(5,22)))
                d.rectangle((x,y,end,y+2),'#822f52')
                x=end+4
                if rng.random()<.12:break
        if i:
            d.rounded_rectangle((4,158,51,206),9,'#d4d4da')
            if i==5:
                d.line([(18,166),(18,197)],'#232132',width=6)
                d.line([(39,166),(19,182),(39,198)],'#232132',width=6)
            else:
                for j in range(3):
                    x=15+j*13;h=5 if j==i-1 else 3
                    d.ellipse((x-h,181-h,x+h,181+h),'#231e30')
        scope.map('letter'+str(i),np.asarray(im,dtype='f')/255)
def phone(m,f,x,R,own=True):
    with m.at(x,R):
        m.box([0,0,0],[.072,.15,.008],'24202e' if own else '361f24','metal',spec=-28)
        m.box([0,0,.0036],[.068,.144,.002],'332e3c' if own else '694438','grain',spec=-28)
        m.box([.036,-.019,0],[.002,.024,.004],'b09a8e','metal',spec=-28)
        if own:
            i=5 if f>=b.K else 1+((f-b.DOTS)//5)%4 if f>=b.DOTS else 0
            m.quad([[.033,-.071,-.0044],[-.033,-.071,-.0044],[-.033,.071,-.0044],[.033,.071,-.0044]],'ffffff','letter'+str(i),spec=-31)
def debris(m,f):
    t=(f-b.FLASH)/30
    rng=np.random.default_rng(2071)
    for i in range(53):
        a=rng.random()*6.28;speed=rng.uniform(.16,1.56);u=rng.uniform(.43,1.92) if i<9 else rng.uniform(.5,3.43);span=2*u/9.81
        h=min(t,span)
        pos=b.BANK+[speed*np.cos(a)*h,h*(u-4.905*h),speed*np.sin(a)*h]
        size=.046 if i<6 else .003+.013*rng.random()
        m.box(pos,[size,.005,size*.63],['29283b','f7cfc1','ed7892','bbb1aa'][i%4],'grain',spec=-28,rot=ry(447*h+i*77)@rx(1080*min(t,span)*(t<span)))
def prepare(f,batch_type):
    s=play.cut[f]; layers=[]
    for k in s['visible']:
        p,m=play.person(k,f,batch_type)
        layers.append(dict(mesh=retag(m.pack(),k,f,p),bind=play.cast[k].bind,uniforms=dict(cabin=2,artist=int(k=='G'),speech=float(p['talk']),anchor=tuple(p['S']))))
    if s['id'] in ('thread','letter'):
        # Offscreen line. Carry only his two posed hands into the reverse.
        p,hands=play.person('M',f,batch_type)
        handLayer=retag({'flesh':hands.pack()['flesh']},'M',f,p)
        layers.append(dict(mesh=handLayer,bind=play.cast['M'].bind,uniforms=dict(cabin=2,artist=0,speech=0.,anchor=tuple(p['S']))))
    m=batch_type()
    if 'G' in s['visible'] and f>=b.PLANT:phone(m,f,*b.reply(pose('G',f),f),False)
    if b.owner(f)[0]=='shards':debris(m,f)
    elif b.owner(f)[0]!='stowed' and ('M' in s['visible'] or s['id'] in {'thread','letter','barrel','drop'}):
        phone(m,f,*b.screen(f))
    if s['id']=='barrel':
        g=batch_type();l=f-b.START
        with g.at(*b.barrel(l)):marv_pistol.draw(g,l)
        layers.append(dict(mesh=retag(g.pack()),uniforms=dict(cabin=0,artist=0)))
    city.action(m,f,s['set'])
    if m.batches:layers.append(dict(mesh=m.pack(),uniforms=dict(cabin=0)))
    return layers
def stage(width,samples):
    global scope,fixed
    src='\n'.join((car.HERE/n).read_text() for n in ['coupe.glsl','actors.glsl'])+'\n'+(HERE/'enamel.glsl').read_text()
    scope=look.Look(width,samples=samples,episode=src,samplers=car.SAMPLERS)
    car.upload(scope);men.upload(scope);marv_pistol.upload(scope);display(scope);city.paint(scope)
    fixed={}
    for name in ('street','alley','road'):
        m=Mesh()
        city.setpiece(m,name)
        m.lathe([0,0,0],[(94*np.sin(t),94*np.cos(t)) for t in np.linspace(-np.pi/2,np.pi/2,19)],'ffffff','plaster',sides=32,spec=-19,tile=(12,6))
        fixed[name]=scope.upload(m.pack())
    shells.cache_clear()
    return scope
@lru_cache(None)
def shells(f):
    return scope.upload(auto(f)['mesh'])
def auto(f,glass=True):
    pos,R=b.coupe(f)
    return car.layers(car.Controls(travel=pos[2],door_left=b.door(f)),pos=pos,rot=R,cast='',glass=glass,omit=('glass_R',) if f<b.ALLEY else ())[0]
def draw(f,layers,*,readback=None):
    s=play.cut[f];lens=play.lenses[f];name=s['set'];a,R=b.coupe(f)
    sun=ry(-32 if name!='alley' else 29)@[0,.44,.898]
    values=dict(people=(*[float(z) for z in play.row('M',f)[[0,2]]],*[float(z) for z in play.row('G',f)[[0,2]]]),
        castTurn=tuple(ry(-32 if name!='alley' else -91).T.ravel()),sunDir=tuple(sun),place=['street','alley','road'].index(name),
        phone=tuple(b.screen(f)[0]),carInv=tuple(R.ravel()),carPos=tuple(a),stock=int(stock),lamp=float((f-(64 if f<b.ALLEY else b.ALLEY if f<b.ARRIVE else 842))%32<15 and not b.moving(f)),time=f/30.,coupeTransmission=0.)
    scene=layers+[dict(draws=fixed[name],uniforms=dict(cabin=0))]
    if s['id']=='arrival':
        if not hasattr(scope,'window'):
            tex=scope.ctx.texture((scope.w,scope.h),4,dtype='f2')
            scope.window=scope.ctx.framebuffer([tex]);scope.atlas['inside']=tex
        scope.render(scene+[auto(f,False)],lens,values)
        scope.ctx.copy_framebuffer(scope.window,scope.out)
        shell=auto(f);shell['uniforms']['coupeTransmission']=.934;shell['bind']={'coupeView':'inside'}
    elif f<805 or (f>=880 and abs(b.slip(f))<.0001):
        shell=dict(draws=shells(0 if f<326 else 326 if f<805 else 1600),uniforms=dict(cabin=0))
    else:shell=auto(f)
    return scope.render(scene+[shell],lens,values,readback=readback)
