"""Fifth Street. Faces, tray return, register and the coupe in one space."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from ensemble import men as palette, studio
import street_life, look, play, business, street, marv_pistol, pink_coupe as coupe
from model import A, Mesh, ry, rx, rz
from motion import ease
from directions import when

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
    m.box([0,.034,0],[.17,.076,.001],'a1ab73','grain',5,32)
    street.wall(m,0,.034,.0006,.17,.075,'ffffff','bill',33)
def sheet(m,f):
    if f>=when('line.rhyme.start+53'):return
    m.box([0,.094,0],[.207,.249,.004],'c29c6d','grain',4,32)
    street.wall(m,0,.094,.0022,.204,.247,'ffffff','register',33)
    with m.at([0,0,-.0022],ry(180)):
        street.wall(m,0,.094,0,.204,.247,'ffffff','register',33)

def tray(m,f):
    m.box([0,.013,0],[.377,.01,.225],'efe9cf','plaster',3,32)
    m.box([0,.0208,0],[.348,.0056,.198],'eddfbc','cloth',3,32)
    for s in (-1,1):
        m.box([.185*s,.019,0],[.009,.026,.225],'93b7b0','metal',2,32)
        m.box([0,.019,.109*s],[.37,.026,.009],'93b7b0','metal',2,32)
def pistol(m,f):
    marv_pistol.draw(m,asset=marv_pistol.PROP)
def doorframe(m,f):
    m.box([0,0,0],[.03,.072,.027],'db807b','metal',2,40,rot=rx(17))
PROPS=dict(doorframe=doorframe,cash=cash,tray=tray,sheet=sheet,pistol=pistol)

def car(f):
    travel=max(0,(f-when('shot.exit.start+16'))/30)**2*2.59
    from blocking import doorangle
    angle=doorangle(f)
    return coupe.Controls(door_left=angle,door_right=angle*.81 if f>=when('shot.exit.start') else 0,travel=travel),A([-.34+travel,0,3.53]),ry(90)

def pose(k,f):
    if f>=when('shot.exit.start'):
        from pink_coupe.fittings import ride
        controls,pos,rot=car(f)
        return ride(f,driver=k=='G',controls=controls,pos=pos,rot=rot,channels=dict(smile=-.48 if k=='M' else -.1))
    return business.pose(k,f)

def details(k,m,p):
    if k=='R':
        # Enamel name badge on the teal uniform.
        with m.at(p['S']+p['C']@[.073,-.104,.16],p['C']@ry(15)):
            m.box([0,0,0],[.076,.028,.004],'f6e3bf','grain',2,33)
            for i,w in enumerate([.024,.033]):m.box([0,.004-.007*i,.003],[w,.003,.002],'274448','grain',2,33)
        return
    if k!='M' or p.get('sit'):return
    # Keep the knit cuff seated against the wrist on the downward turn.
    w=p['P']['wrist.R']
    forearm=w-p['P']['lowerarm01.R']
    m.tube([w-.08*forearm,w,w+.44*(p['P']['finger3-1.R']-w)],
           [.023,.027,.026],'bb774b','flesh',9,.74,8)
    if 35<=p['frame']<=77:
        m.tube([w+.06*forearm,w+.089*forearm],[.035,.031],'24202c','cloth',8,.48,8)
    # The welt curves over the left hip. Let the note pass under the seam.
    with m.at(p['P']['root'],p['R']['root']):
        edge=A([[.038,.032,.139],[.076,.011,.189],[.131,-.011,.219],[.182,-.014,.215],[.221,-.008,.182],[.238,.004,.079]])
        low=A([[.045,-.151,.109],[.077,-.179,.147],[.128,-.188,.149],[.177,-.188,.133],[.209,-.178,.113],[.208,-.135,.048]])
        roll=edge-[0,.045,.003]
        for top,bottom,h in [(edge,roll,.079),(roll,low,.163)]:
            for a,b,c,d in zip(top,top[1:],bottom,bottom[1:]):
                m.quad([c,d,b,a],'344662','cloth',tile=(.075,h),spec=32)
        m.tube(edge,.0052,'152435','cloth',8,.8,32)
        m.tube(edge+[0,-.006,.003],.0029,'546888','cloth',8,.8,32)
        m.tube(edge+[0,-.012,.003],.001,'a58366','cloth',6,.8,32)
    if p['frame']<74:
        # Keep the dressed figure separate from the leather pocket for the clearance test.
        p['wearer']=[block for blocks in m.batches.values() for block in blocks]
    with m.at(p['P']['root'],p['R']['root']):
        if p['frame']>=74:
            with m.at([-.208,-.024,.113],rx(90)@ry(-90)):
                marv_pistol.draw(m,asset=marv_pistol.PROP)
        with m.at([-.208,-.046,.227]):
            m.lathe([0,0,0],[(-.113,0,0),(-.11,.03,.038),(-.091,.037,.055),(.065,.049,.077),
                    (.074,.053,.083),(.076,.041,.065),(.031,.038,.06),(.025,0,0)],'4c2721','grain',12,.53,32,power=.54)
            m.box([0,.01,-.118],[.042,.126,.141],'452323','grain',4,32)
            m.lathe([0,0,0],[(.018,.052,.079),(.054,.053,.079)],'7e432c','grain',12,.58,32,power=.59)
            m.ball([-.052,.036,.009],.009,'d5a461','metal',8)
            for i in range(9):
                m.box([-.052,.025,.013*i-.053],[.002,.0018,.007],'e4ad66','grain',2,32)

def stage(width,samples):
    global scope,road,parked
    src=''.join((coupe.HERE/f).read_text() for f in ('coupe.glsl','actors.glsl'))+studio.SHADOWS+Path(__file__).with_name('street.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    street.paint_signs(scope)
    street_life.upload(scope)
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
    props=business.draw(batch_type(),f,names)
    if play.cut[f]['id']=='national':
        street_life.walker(props,4,f,[3.02,0,11.417],142,still=True)
        street_life.walker(props,8,f,[3.59,0,11.60],-105,still=True)
        street_life.walker(props,2,f-274,[2.498,0,10.69],-90,period=39)
    if play.cut[f]['id'] in ('news','show','truth','report','weapon','log','goon','cost','handle','drive'):
        for i,v in enumerate([-8,-16,-24,-37,-47,-58]):
            t=f*(1 if i%2==0 else -1)
            x=v+(0 if i%2==0 else 4.3)
            distance=(.935+.034*(i%5))*(1.14+.097*(i%4))*t/39
            if -32<x+distance<-3.4:
                street_life.walker(props,i,f,[x,0,.91+.59*(i%2)],90 if i%2==0 else -90,period=39)
    props=props.pack()
    if props:layers.append(dict(mesh=props,uniforms=dict(cabin=0)))
    return [studio.shades(spots),*layers]

def draw(f,layers,*,readback=None):
    controls,pos,rot=car(f)
    scene=[road,*layers[1:]]
    common=dict(time=f/30,distanceRun=controls.travel,**layers[0])
    lens=play.lenses[f]
    if f>=when('shot.handle.start'):
        return coupe.through_glass(scope,lens,controls,cast='',pos=pos,rot=rot,omit=('glass_L','glass_R'),scene=scene,common=common,readback=readback)
    return scope.render(scene+[parked],lens,common,clear=(.52,.699,.92),readback=readback)
