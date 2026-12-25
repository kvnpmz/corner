"""Hazard Pay. The ledge of the desk stays fixed through the rise."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import business
from directions import when
import office
from blocking import e
import look
import play
from ensemble import furniture, hands, men, suit, tux
from model import A, Mesh, Y, Z, rx, ry, rz, mix

palette = men
PEOPLE = Path('library/vehicles/pink_coupe/v1/actors.glsl')
PAINT = """
int episode(int id, inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    float edge=pow(max(0.,1.-abs(dot(n,v))),2.4);
    float window=max(0.,dot(n,normalize(vec3(-.95,.42,-.45))));
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==21)c*=vec3(.846,.879,.911);
        if(id==11 && artist==1)c*=vec3(1.39,1.33,1.24);
        if(mat>0){
            c*=vec3(.944,.945,.986)+window*vec3(.20,.115,.04);
            c+=vec3(.197,.125,.069)*edge*window;
        }
        return mat;
    }
    if(id==-23){
        vec3 ink=texture(tex,clamp(uv,.003,.997)).rgb;
        vec3 base=artist==0?vec3(.112,.108,.134):vec3(.948,.947,.916);
        float patch=step(.0,col.x);
        float weave=mapAt(cloth,col.xy*2.3).r;
        float folds=.976+.042*cos(uv.y*36.+cos(uv.x*4.)*4.)+.016*sin(uv.y*115.+uv.x*12.);
        c=mix(base,ink,patch)*(.64+.36*weave)*folds*clamp(col.z,.46,1.15);
        c*=(artist==0?1.16:1.13);
        c+=vec3(.149,.095,.059)*edge*window;
        return 2;
    }
    if(id==-33){
        c=texture(tex,clamp(uv,.002,.998)).rgb;
        c*=vec3(.98,.974,.962)*(.904+.082*mapAt(cloth,pos.xy*1.92).r);
        return -1;
    }
    if(id==-32){c*=1.29;return -1;}
    if(id==-30 || id==-31){
        vec3 cold=vec3(.578,.648,.705);
        float h=pos.y+.282*pos.x-.215*pos.z;
        float light=smoothstep(-.24,1.12,h)*(1.-smoothstep(2.55,3.35,h));
        float key=max(0.,dot(n,normalize(vec3(-.61,.69,.525))));
        float blinds=smoothstep(.10,.56,sin(27.*h+.41));
        vec3 sun=vec3(.63,.423,.213)*light*(.43+.59*key);
        c*=cold+sun*(id==-30?.51+.43*blinds:1.);
        c*=1.-.21*smoothstep(1.15,2.44,abs(pos.z-.83));
        if(abs(pos.y-.767)<.001)c*=1.-.52*zone(pos.xz,vec2(-.106,.766),vec2(.169,.045));
        if(pos.y<.003)c*=1.-.45*zone(pos.xz,vec2(0.,.844),vec2(.934,.58));
        if(pos.z<-.7)c*=vec3(.894,.93,.957);
        return -1;
    }
    return 0;
}
"""
RISE = ([-1.15,1.38,1.95], [.03,1.305,.25], 37)
SIDE = ([-4.2,.98,.4], [0,.945,.4], 29)
DESK = furniture.Surface(0,.835,1.46,.70,.767)
PAD = .436

def fit(k,man):
    man.design.update(crown=None,tie=None,ring=False)
    man.design['band']=dict(man.design['band'],colour='262231' if k=='M' else 'f3ecde')
    man.design['cuffs']=suit.cuffs('20202c' if k=='M' else 'f8eee2')

def shirts(scope):
    for key in 'MG':
        bg,fg=('1e1d29','fff4dc') if key=='M' else ('fffbf0','2c2230')
        im=Image.new('RGB',(768,384),'#'+bg)
        d=ImageDraw.Draw(im)
        ft=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf',118)
        d.multiline_text((384,191),'NO PLANS\nTODAY',font=ft,anchor='mm',align='center',spacing=14,fill='#'+fg)
        scope.plain('jersey'+key,np.asarray(im))

def clothes(k,p,m):
    pack=m.pack()
    for v in pack.values():
        tags=v[:,11]
        tags[(tags>=0)&(tags<10)]+=20
    v=pack.pop(k+'front')
    local=(v[:,:3]-p['S'])@p['C']
    v[:,6:8]=local[:,:2]/[.296,.148]+[.5,1.41]
    v[:,8]=np.where(v[:,11]<17.2,local[:,2]-.074,-.08)
    v[:,9]=local[:,1]
    v[:,11]=-23
    pack['jersey'+k]=v
    return pack

def details(k,m,p):
    if k=='M':
        tux.earpiece(m,p)
        a=p['H']+p['R']['head']@[-.09,-.027,-.008]
        d=p['S']+p['C']@[-.124,-.006,-.032]
        t=np.linspace(0,1,66)
        pts=[mix(a,d,u)+p['R']['head']@[-.006*np.sin(u*65),0,.006*np.cos(u*65)] for u in t]
        m.tube(pts,.0026,'bca98b','metal',5,spec=44)

def wheels(t):
    return -.025-.148*e(t,29,65)+.009*e(t,65,73)

def chair(m,t):
    with m.at([0,0,wheels(t)]):
        m.box([0,.398,0],[.478,.076,.464],'60403a','cloth')
        m.box([0,.347,0],[.44,.033,.406],'462c26','elm')
        m.tube([[0,.073,0],[0,.335,0]],.047,'605550','metal')
        m.box([0,.74,-.254],[.458,.491,.061],'704238','cloth',rot=rx(-8))
        for s in [-1,1]:
            m.tube([[.165*s,.34,-.116],[.165*s,.34,-.262],[.165*s,.71,-.286]],.015,'65574e','metal')
        for i in range(5):
            with m.at([0,0,0],ry(i*72)):
                m.tube([[0,.10,0],[0,.058,.24]],.019,'453c36','metal')
                m.ball([0,.035,.24],[.026,.035,.035],'262227','metal')

def marv(p,t):
    feet,arms={},{}
    for side,s in [('L',1),('R',-1)]:
        feet[side]=([s*.14,.092,.238-.024*s],ry(s*9),None)
        palm=hands.touching(side,[s*.20,.783,.526],[s*.55,-1,-.46],[-s*.12,-.09,1],-Y,'flat','palm')
        apart=e(p['frame'],when('line.deleting.end-17')-s*3,when('line.cant.start+4')-s*3)
        resting=hands.touching(side,[s*.044,.79+(.066 if s==1 else 0),.528],
                   [s*.66,-1,-.36],[-s*.875,-.07,.41],-Y,'flat' if s==1 else 'rest','palm')
        brace=hands.blend(resting,(apart,palm,[0,.035,.018]))
        arms[side]=hands.blend(brace,(e(t,44+3*s,73+3*s),hands.hang(p,s),[s*.045,.09,.001]))
    hands.repose(p,arms,feet)
    furniture.around(p,[DESK],furniture.Surface(0,wheels(t),.478,.46,PAD))
    # Flatten the palm across the rounded desk edge, including the ends
    # of finger segments that straddle it as the weight comes off his arms.
    def support(side,q):
        over=q[:,2]>.451
        q[over,1]=np.maximum(q[over,1],.7675)
    p['touch']=support
    return p

def report_pose(p,f):
    # The same edge stays in his left hand from the doorway through the stare.
    read=e(f,when('line.company.start-9'),when('line.company.start+19'))
    reveal=e(f,when('line.sheet.start+9'),when('line.sheet.start+44'))-e(f,when('line.honest.start'),when('line.honest.start+28'))
    sink=e(f,when('line.federal.start'),when('line.federal.start+34'))
    strike=e(f,when('line.deleting.start-7'),when('line.deleting.start+26'))
    stop=e(f,when('line.cant.start+3'),when('line.why.end+21'))
    low=1-read+sink-strike+.61*stop
    pivot=p['origin']+A([-.165-.098*low+.085*reveal,.359-.302*low+.03*reveal-.064*strike,
             -.439+.115*low-.006*reveal+.012*np.sin(.068*f)])
    rot=ry(13+32*low+176*reveal)@rx(-35+14*low+37*reveal-16*strike)@rz(5-13*low-8*reveal)
    return pivot+rot@[.114,.072,0],rot

def gus(p,f):
    center,r=report_pose(p,f)
    guide=[-.72,-1.,.47]
    arm=hands.touching('L',center+r@[-.106,-.075,0],guide,r@[.80,.565,-.25],r@[0,0,1],'hold','pinch')
    reach=e(f,when('line.deleting.start+7'),when('line.deleting.end-6'))-.18*e(f,when('line.cant.start+3'),when('line.cant.end'))-.82*e(f,when('line.why.start+2'),when('line.why.end+15'))
    right=hands.hang(p,-1)
    right['wrist']+=p.get('swing',{}).get('R',0)
    point=hands.touching('R',center+r@[.069,.012,.010],[1,-.65,.23],r@[-.53,.9,-.47],r@[-.15,.1,-1.],'point','index')
    hands.repose(p,{'L':arm,'R':hands.blend(right,(reach,point,[.15,.102,-.035]))})
    def edge(side,q):
        if side!='L':
            return
        u=(q-center)@r
        thumb=hands.hand_data(side)[0]>.45
        grip=(u[:,0]>-.126)&(u[:,1]>-.166)
        u[grip&thumb,2]=np.maximum(.0046,u[grip&thumb,2])
        u[grip&~thumb,2]=np.minimum(-.009,u[grip&~thumb,2])
        q[:]=center+u@r.T
    p['touch']=edge
    p['report']=(center,r)
    return p

def pose(k,f):
    if k=='G':
        return gus(business.pose(k,f),f)
    row=dict(zip(play.columns,play.row(k,f)))
    return marv(hands.body(row,f),f-when('shot.standing.start'))

def stage(width,samples):
    global scope,walls
    scope=look.Look(width,samples=samples,samplers=men.SAMPLERS,
                    episode=PEOPLE.read_text()+PAINT,once=samples==4)
    men.upload(scope)
    shirts(scope)
    office.textures(scope)
    # Stationery and wall signs use their own grain, independent of either shirt.
    walls=dict(draws=scope.upload(office.room(Mesh()).pack()),
               bind={'cloth':'cloth'},uniforms=dict(cabin=0))
    return scope

def prepare(f,batch_type=Mesh):
    layers=[]
    props=batch_type()
    for k in play.cut[f]['visible']:
        p,m=play.person(k,f,batch_type)
        if k=='G':
            with props.at(*p['report']):
                office.report(props)
        layers.append(dict(mesh=clothes(k,p,m),bind=play.cast[k].bind,
                   uniforms=dict(cabin=2,artist='MG'.index(k),anchor=tuple(p['S']),speech=float(p['talk']))))
    chair(props,f-when('shot.standing.start'))
    office.door(props,f)
    office.clock(props,f)
    layers.append(dict(mesh=props.pack(),bind={'cloth':'cloth'},uniforms=dict(cabin=0)))
    return layers

def draw(f,layers,*,readback=None):
    return scope.render([walls,*layers],play.lenses[f],readback=readback)
