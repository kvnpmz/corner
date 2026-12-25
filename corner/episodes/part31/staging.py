"""The personnel office, a short walk up from the street."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw
import look, play, business, marv_pistol, pink_coupe as coupe, street, needlework
from ensemble import men, tux
from model import Mesh, ry, rx, rz

palette=men
def fit(k,man):
    man.design.update(crown=None, tie=None, cuffs=None)
    man.design["maps"] = dict(man.design["maps"], coat="cloth", band="rib")
    man.design["band"] = dict(colour="0c5735" if k=="M" else "961a23", tile=(3,.75))
    man.bind = dict(man.bind, key="noPlans")
    if k=="G":
        man.design["hand"]="b97049"

def pose(k,f):
    return business.pose(k,f)

def details(k,m,p):
    if k=='M':tux.earpiece(m,p)

def paper_map():
    im=Image.new('RGB',(440,608),'#fff2ce')
    d=ImageDraw.Draw(im)
    def label(x,y,text,size,c='#22383e',a='lm'):
        d.text((x,y),text,font=ImageFont.truetype('engine/fonts/Inter-Bold.ttf',size),fill=c,anchor=a)
    d.rectangle((20,19,420,586),outline='#646455',width=3)
    d.rectangle((22,21,418,111),fill='#214146')
    label(220,66,'DAILY SCHEDULE',39,'#ffedc6','mm')
    for j,(h,name,c) in enumerate([('8h','SLEEP','#496477'),('8h','WORK','#436f69'),('','EXERCISE','#be5d3b'),('','SOCIALIZE','#ad853d')]):
        y=168+j*108
        d.line((35,y+54,405,y+54),fill='#af9a77',width=3)
        d.rectangle((39,y-32,109,y+32),fill=c)
        if h:label(74,y,h,38,'#fff2ce','mm')
        else:
            d.line((51,y,69,y+16,98,y-18),fill='#fff2ce',width=9)
        label(125,y,name,49)
    label(220,566,'OPERATIONS    /    PERSONNEL',18,'#7f4436','mm')
    return np.asarray(im)/255*np.random.default_rng(31).normal(1,.042,(608,440,1))

def paper(m,f):
    m.box([0,.0003,0],[.304,.0006,.22],'e4c999','grain',4,32)
    m.quad([[-.152,.001,-.11],[-.152,.001,.11],[.152,.001,.11],[.152,.001,-.11]],'ffffff','schedule',spec=35)
PROPS={'paper':paper}

def wallclock(m):
    for z,r,c in [(.02,.234,'233137'),(.071,.211,'b28754'),(.078,.201,'fff2c6')]:
        m.tube([[0,0,z-.013],[0,0,z+.014]],r,c,'grain',36,.62,32)
    for a in range(0,360,30):
        with m.at([0,0,.095],rz(a)):
            m.box([0,.165,0],[.012,.038,.005],'202830','elm',3,32)
    for a,l in [(68,.116),(-48,.144)]:
        with m.at([0,0,.101],rz(a)):
            m.box([0,l*.45,0],[.016,l,.004],'24262a','elm',3,32)
    m.ball([0,0,.11],.021,'9b3c28','metal',8)

def office():
    m=Mesh()
    for a in (0,90,-90):
        with m.at([0,0,0],ry(a)):
            m.box([0,1.47,-2.53],[5.2,3.25,.06],'7eaaa4','plaster',2.1,30)
            m.box([0,.377,-2.472],[5,.75,.06],'4a5047','elm',2.8,32)
            m.box([0,.764,-2.449],[5,.067,.076],'835c43','elm',2.2,32)
            for x in np.arange(-2.3,2.4,.38):
                m.box([x,.375,-2.43],[.042,.716,.023],'664933','elm',2.2,32)
    m.box([0,-.045,0],[6,.09,8],'75533b','elm',3,36)
    m.box([0,3,0],[6,.1,8],'c2b496','plaster',1,32)
    with m.at([0,1.98,-2.42]):wallclock(m)
    for x in [-1.21,1.21]:
        with m.at([x,1.66,-2.39]):
            m.box([0,0,0],[1.51,1.9,.14],'67412a','elm',2,32)
            m.box([0,0,.08],[1.34,1.68,.05],'c9dee2','grain',2,31)
            for i in range(15):
                m.box([0,.79-i*.073,.134],[1.35,.042,.065],'caba94','elm',2,32,rot=rx(12))
            for q in [-.5,.5]:m.box([q,.264,.17],[.014,1.12,.02],'73614a','rib',4,32)
            m.box([0,-.5,.127],[1.34,.046,.05],'886948','elm',2,32)
            m.box([0,-.86,.145],[1.58,.072,.37],'aa814c','elm',3,32)
    for a in (-90,):
        with m.at([0,0,0],ry(a)):
            for i in range(3):
                x=(.42+i*.545)*(1 if a>0 else -1)
                m.box([x,.61,-2.17],[.533,1.22,.59],'384e50','metal',4,32)
                for j in range(3):
                    y=.243+j*.374
                    m.box([x,y,-1.86],[.499,.352,.055],'59716a','metal',2,33)
                    m.box([x,y+.074,-1.82],[.154,.058,.024],'b09253','metal',1,32)
                    m.box([x,y+.074,-1.804],[.131,.034,.01],'ecdcaf','grain',5,32)
                    m.box([x,y-.03,-1.82],[.184,.056,.06],'1e3030','metal',2,32)
                    m.box([x,y-.02,-1.78],[.19,.024,.017],'ae844c','metal',2,32)
                for j in range(2+i):
                    m.box([x,1.243+j*.048,-2.12],[.375,.042,.307],['8f4b2a','b68c4c','d0ad6a'][j%3],'elm',2,32,rot=ry(7*j-13))
    for x,h in [(-.704,90),(.704,-90)]:
        with m.at([x,0,0],ry(h)):
            m.box([0,.737,-.212],[.456,.69,.062],'4a2f23','elm',3,32)
            m.box([0,.741,-.18],[.41,.598,.034],'643a2c','cloth',3,32)
            m.box([0,.432,0],[.456,.066,.427],'4a3025','elm',3,32)
            for a in [-.187,.187]:
                for b in [-.17,.17]:m.box([a,.2,b],[.053,.4,.053],'553526','elm',2,32)
    m.box([0,.715,0],[.89,.07,1.45],'92552e','elm',2.33,34)
    m.box([0,.673,0],[.87,.034,1.426],'4d3223','elm',3,32)
    for z in [-.583,.583]:
        m.box([0,.33,z],[.814,.66,.215],'543522','elm',2,32)
        m.box([0,.38,z*1.186],[.73,.53,.012],'69452d','elm',2,32)
    m.box([0,.442,.411],[.75,.475,.051],'5a3c28','elm',2,32)
    # Case file on the far edge, the open page comes out of it.
    m.box([.228,.7503,-.395],[.342,.00055,.275],'ca863a','grain',3,32)
    m.box([.348,.7502,-.547],[.097,.00034,.036],'e7b765','grain',4,32)
    sidearm(m)
    return m

def sidearm(m):
    with m.at([-.108,.767,.36],ry(-21)@rx(-90)):
        marv_pistol.draw(m,asset=marv_pistol.PROP)

def stage(width,samples):
    global scope, room, road, car, shell
    src=''.join((coupe.HERE/f).read_text() for f in ('coupe.glsl','actors.glsl'))+Path(__file__).with_name('office.glsl').read_text()
    scope=look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    men.upload(scope)
    scope.map("noPlans", needlework.jersey())
    marv_pistol.upload(scope)
    scope.map('schedule',paper_map())
    street.textures(scope)
    road=dict(draws=scope.upload(street.set_mesh()),uniforms={'cabin':0})
    room=dict(draws=scope.upload(office().pack()),uniforms={'cabin':0})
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
    if play.cut[f]['set']=='agency':
        extra=batch_type()
        street.streetlife(extra,f)
        return [dict(mesh=extra.pack(),uniforms=dict(cabin=0))]
    desk=dict(cabin=0,page=business.places(play,f)['paper'],marvHand=(-.32,.80,.176),gusHand=(.32,.80,-.176))
    layers=[dict(mesh=business.draw(batch_type(),f).pack(),uniforms=desk)]
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        desk['marvHand' if k=='M' else 'gusHand']=.56*p['P']['wrist.R']+.44*p['P']['finger2-2.R']
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,uniforms=dict(cabin=2,artist='MG'.index(k),anchor=p['S'],speech=float(p['talk']))))
    return layers

def draw(f,layers,*,readback=None):
    lens=play.lenses[f]
    if play.cut[f]['set']=='agency':
        scene=[road,*layers]
        scope.render(scene+[car],lens,dict(time=f/30),clear=(.55,.71,.89))
        scope.ctx.copy_framebuffer(scope.interior,scope.out)
        return scope.render(scene+[shell],lens,dict(time=f/30),clear=(.55,.71,.89),readback=readback)
    return scope.render([room,*layers],lens,dict(time=f/30,**layers[0]["uniforms"]),readback=readback)
