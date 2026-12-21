import rue
"""Cover Me. Moving parts come from the compiled player. Set and car upload on the GL process."""
from pathlib import Path
import numpy as np
import look, play, pink_coupe as coupe, marv_pistol
from ensemble import men
from model import Mesh,A,rx,ry,rz,norm,mix
import blocking as b
palette=men

def fit(k,m):
    if k=='G':m.design.update(tie=None,crown=None)
def pose(k,f):
    return b.solve(k,play.row(k,f),f)

def tailoring(m,p):
    with m.at(p['H'],p['R']['head']):
        m.ball([-.089,-.017,.009],[.017,.025,.021],'202330','metal',8,.3,8)
        m.ball([-.104,-.014,.01],[.005,.012,.012],'5c7491','metal',8,.5,8)
    c=p['c']
    with m.at(p['S'],p['C']):
        m.box([.116,-.103,.146],[.068,.031,.012],'df152d','cloth',8,8,rot=rz(10))
    at,R,g=b.gunframe(p)
    with m.at(at,R):
        marv_pistol.draw(m,asset=marv_pistol.PROP)
        m.box([.057,.106,0],[.124,.097,.057],'48241e','elm',9,8)
        m.box([.004,.104,0],[.018,.104,.065],'854329','elm',9,8)
        m.ball([.004,.114,.035],.008,'b68745','metal',6,.65,8)
    with m.at(p['S'],p['C']):
        x=-.052+.244*c['part']
        m.box([.076,-.204,.178],[.247,.285,.018],'141a2a','cloth',5,8)
        m.quad([[x,-.315,.255],[.208,-.315,.245],[.208,-.055,.243],[x,-.051,.247]],'263957','Mweave',spec=8)
        m.tube([[x,-.315,.255],[x,-.051,.247],[.092,.012,.16]],.008,'14182c','rib',6,.42,8)
        if c['signing']>=155:
            m.box([.008,-.196,.229],[.086,.11,.024],'1b2334','cloth',6,8)
            m.box([.008,-.141,.23],[.092,.011,.027],'3c4965','rib',6,8)

def details(k,m,p):
    if k=='P':
        with m.at(p['H'],p['R']['head']):
            m.ball([0,.081,-.005],[.114,.081,.134],'48412e','cloth',10,.44,8)
            m.ball([0,.052,.084],[.106,.011,.108],'393330','cloth',10,.3,8)
    if k=='M':tailoring(m,p)
    if k in 'MG':
        s=1 if k=='M' else -1
        pts=b.belt(p,s)
        for i,(a,z) in enumerate(zip(pts,pts[1:])):
            wide=A([.020,-.014*s,0])
            m.quad([a-wide,a+wide,z+wide,z-wide],'221d26','rib',tile=(.46,1),spec=8)
            m.tube([a+wide,z+wide],.002,'675858','cloth',4,.5,8,cap=False)
        m.tube([pts[-1],p['P']['root']+[0,.097,.19],[s*.68,.395,-.23]],.025,'231f26','rib',6,.4,8)

def stationery(m,c,owner,pad_visible):
    t=c['signing']
    if pad_visible:
        o,R=b.orderpad(c)
        with m.at(o,R):
            m.box([0,0,0],[.226,.011,.277],'69452c','elm',5,8)
            m.box([0,.008,0],[.209,.01,.258],'f7edcf','grain',5,8)
            for i in range(8):
                m.box([-.084+i*.023,.0131,0],[.00075,.00015,.225],'a4a6a7','flat',1,8)
            m.box([.093,.016,0],[.018,.008,.114],'aa8948','metal',2,8)
            m.box([.093,.021,0],[.005,.006,.103],'efd38f','metal',2,8)
            if t>=44:
                m.tube([b.autograph(i/130) for i in range(min(130,int(2*(t-43)))+1)],.00175,'10194c','flat',4,.45,8,ref=[0,1,0],cap=False)
    q,d=b.pen(c,owner)
    def segment(a,z,r,color):
        m.tube([q+d*a,q+d*z],r,color,'metal' if color!='ed1123' else 'flat',10,.56,8)
    segment(0,.026,[.001,.011],'ecc165')
    segment(.023,.173,.012,'ed1123')
    for a in (.028,.109,.162):segment(a,a+.005,.013,'ffcd70')
    segment(.171,.178,.01,'740716')
    arm=norm(np.cross(d,[-1,0,.34]))
    m.tube([q+d*.165,q+d*.165+arm*.016,q+d*.12+arm*.015],.003,'ffe598','metal',5,.4,8)

def prepare(f,batch_type):
    layers=[]; shot=play.cut[f]; cast=shot['visible']
    owner=None
    for k in cast:
        p,m=play.person(k,f,batch_type)
        if k=='M':owner=p
        data=m.pack()
        for v in data.values():
            tag=v[:,11];tag[(tag>=0)&(tag<10)]+=20
        layers.append(dict(mesh=data,bind=play.cast[k].bind,uniforms=dict(artist='MGLKP'.index(k),cabin=2,
            anchor=p['S'],speech=float(p['talk']))))
    extra=batch_type()
    rue.streetlife(extra,f)
    if shot['id'] in ('barrel','reverse'):telephoto(extra,f)
    if 'L' in cast or shot['id']=='keep':
        stationery(extra,dict(zip(play.columns,play.row('L',f))),owner,'L' in cast)
    if extra.batches:layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    return layers

def stage(width,samples):
    global scope,car,first,world,static
    src=''.join((coupe.HERE/f).read_text() for f in ('coupe.glsl','actors.glsl'))+Path(__file__).with_suffix('.glsl').read_text()
    scope=look.Look(width,samples=samples,episode=src,samplers=coupe.SAMPLERS,once=samples==4)
    coupe.upload(scope);men.upload(scope);marv_pistol.upload(scope)
    tex=scope.ctx.texture((scope.w,scope.h),4,dtype='f2')
    scope.atlas['inside']=tex
    scope.interior=scope.ctx.framebuffer([tex])
    rue.textures(scope)
    world=rue.set_mesh();static=dict(draws=scope.upload(world),uniforms=dict(cabin=0))
    car,first=[parked(glass) for glass in (True,False)]
    return scope
def vehicle(f,glass):
    row=coupe.layers(coupe.Controls(travel=b.road(f)),cast="",omit=('glass_L',),glass=glass)[0]
    if glass:
        row['uniforms']['coupeTransmission']=.954
        row['bind']=dict(coupeView='inside')
    return row
def parked(glass):
    row=vehicle(108,glass)
    row['draws']=scope.upload(row.pop('mesh'))
    return row
def draw(f,layers,*,readback=None):
    lens=play.lenses[f]
    return expose(f,layers,lens,readback)
def expose(f,layers,lens,readback=None,stock=0,testLight=0):
    values=dict(mode=0,cabin=0,travel=b.road(f),time=f/30,stock=stock,testLight=testLight)
    street=static
    if f<108 and play.cut[f]["id"]!="barrel":
        data={k:v.copy() for k,v in world.items()}
        for v in data.values():v[:,2]-=b.road(f)
        street=dict(mesh=data,uniforms=dict(cabin=0))
    scene=[street]+list(layers)
    shell=car if f>=108 else vehicle(f,True)
    under=first if f>=108 else vehicle(f,False)
    scope.render(scene+[under],lens,values,clear=(.55,.71,.89))
    scope.ctx.copy_framebuffer(scope.interior,scope.out)
    return scope.render(scene+[shell],lens,values,clear=(.55,.71,.89),readback=readback)

def telephoto(m,f):
    o,r=b.cameraPose(f)
    with m.at(o,r):
        m.box([0,0,0],[.201,.123,.088],'252633','rib',12,8)
        m.box([0,.068,0],[.082,.036,.082],'383939','metal',9,8)
        m.box([-.081,.0,.04],[.061,.123,.048],'181621','rib',9,8)
        m.tube([[-.072,.06,.013],[-.072,.071,.013]],.018,'b2a585','metal',9,.4,8)
        for a,z,q,c in [(.03,.25,.064,'191925'),(.044,.056,.066,'afa895'),(.075,.149,.068,'2c2a2b'),(.161,.166,.066,'c7a062'),(.194,.29,.072,'1e1d25'),(.286,.311,.08,'25232d'),(.31,.313,.068,'101324'),(.312,.315,.057,'224068'),(.315,.316,.044,'0b1224')]:
            m.tube([[0,0,a],[0,0,z]],q,c,'rib' if z-a>.05 else 'metal',16,.55,8,ref=[0,1,0])
        m.ball([-.012,.025,.317],[.013,.007,.002],'a1bed5','flat',6,.7,8)
