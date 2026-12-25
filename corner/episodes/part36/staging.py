"""Moving Day. One narrow stair, bottle green plaster, worn oak and Saturday light."""
from pathlib import Path
from math import pi, sin, cos
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import play, look, business, blocking as b
from model import Mesh, A, mix, norm, col, X, Y, Z, rx, ry, rz, ease
from ensemble import men, hands
from directions import when
from characters.detail import CREW

palette = men
PEOPLE = Path("library/vehicles/pink_coupe/v1/actors.glsl")
PAINT = """
uniform vec3 outsole[12];
uniform vec3 centerLoad;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if(id>=10 && id<30) {
        int m = seated(id,c,n,v,loc);
        if(artist>=2 && id==21) {
            c*=vec3(.92,.97,.99)*(.88+.39*smoothstep(.0,36.,-col.y));
            if(artist==3 || artist==6) c*=vec3(.57,.49,.47);
            if(artist==5) c*=.86;
        }
        if (artist>=2 && id==17) c*=1.46;
        return m;
    }
    if(id==35){c*=1.37;return 0;}
    if(id==31) { c=texture(tex,uv).rgb*col; return 0; }
    if(id==32) {
        float s=pos.x+.52*pos.y-.73*pos.z;
        float light = smoothstep(1.,1.096,s)*(1.-smoothstep(2.58,2.685,s));
        float panes = 1.-.66*(1.-smoothstep(.015,.076,abs(s-1.79)));
        float trim = .82+.18*smoothstep(0.,.19,abs(pos.y-1.02));
        c*=mix(vec3(.53,.55,.64),vec3(.92,.82,.7),light*panes);
        c*=trim*(.83+.17*smoothstep(.02,1.28,pos.y));
        return -1;
    }
    if(id==36){
        float shade=.0;
        for(int i=0;i<12;i++) {
            vec3 r=pos-outsole[i];
            shade+=.61*zone(r.xz,vec2(.0,.065),vec2(.094,.164))*exp(-6.*max(0.,-r.y));
            shade+=.29*zone(r.xz,vec2(.026,.063),vec2(.21,.27));
        }
        shade+=.47*zone(pos.xz,centerLoad.xz,vec2(.59,1.29));
        c*=max(.2,1.-shade);
        c*=vec3(.76,.74,.78)*(.89+.12*n.y);
        c+=c*vec3(.58,.46,.28)*smoothstep(.12,.88,sin(2.1*pos.x-1.5*pos.z+.2));
        return -1;
    }
    if(id==33){ c=mix(c,vec3(.98,.85,.69),.33); return -1; }
    if(id==34) {
        vec2 q = vec2(uv.x+uv.y,uv.x-uv.y)*15.;
        vec2 d = abs(fract(q)-.5);
        float seam = smoothstep(.40,.48,max(d.x,d.y));
        c*=1.04-.26*seam;
        return 0;
    }
    return 0;
}
"""

def typeface(n):
    return ImageFont.truetype("engine/fonts/Inter-Bold.ttf",n)

def lettering(scope):
    # Matching carbon copies, except for the sequential property numbers.
    for code,num in (("sofa","035"),("last","036")):
        sheet=Image.new("RGB",(512,272),"#f3d799")
        d=ImageDraw.Draw(sheet)
        d.rectangle((9,9,503,263),outline="#9e3622",width=5)
        d.rectangle((20,20,492,130),fill="#b7321a")
        d.text((256,72),"EVIDENCE",fill="#fff6df",font=typeface(94),anchor="mm")
        d.text((31,146),"PROPERTY",fill="#542d20",font=typeface(34))
        d.text((31,190),"ITEM NO.",fill="#542d20",font=typeface(38))
        d.text((354,191),num,fill="#452925",font=typeface(110),anchor="mm")
        d.ellipse((242,3,270,31),fill="#754739",outline="#d0a152",width=6)
        scope.plain(code,sheet)
    for name,txt,fg,bg,size in [("bureau","FBI","#ffcb4e","#1a304f",104),
                                  ("unit","3B","#f5ce85","#312520",94),
                                  ("books","BOOKS","#463026","#c39457",59)]:
        sheet=Image.new("RGB",(256,128),bg)
        d=ImageDraw.Draw(sheet)
        d.text((128,60),txt,font=typeface(size),anchor="mm",fill=fg)
        scope.plain(name,sheet)

def card(m,name,w,h):
    x,y=w*.5,h*.5
    m.quad([[-x,-y,0],[x,-y,0],[x,y,0],[-x,y,0]],"ffffff",name,spec=31)

def box(m):
    m.box([0,.124,0],[.30,.248,.384],"c28a50","plaster",2)
    for s in (1,-1):
        m.box([s*.075,.25,0],[.149,.005,.383],"d99f60","plaster",2)
        m.box([s*.149,.123,0],[.004,.242,.383],"b47a49","grain",2)
        m.box([0,.139,s*.193],[.046,.221,.002],"ac7133","elm",1.8)
        m.box([0,.236,s*.193],[.298,.003,.003],"eab76e","elm")
    m.box([0,.255,0],[.046,.004,.385],"dfa24f","elm",2)
    with m.at([.061,.137,.195],rz(-4)):
        card(m,"books",.16,.08)
    with m.at([0,.259,0],rx(-90)@rz(-5)):
        m.box([0,0,-.0018],[.256,.137,.002],"b66b3a")
        card(m,"last",.254,.135)

def padded(m,at,size,color,rounding=.04):
    x,y,z=np.array(size)*.5
    r=min(rounding,x*.48,y*.65,z*.48)
    m.lathe(at,[(-y,0),(-y,x-r,z-r),(-y+r,x,z),(y-r,x,z),(y,x-r,z-r),(y,0)],
            color,'cloth',24,.59,35,(3.5,1.45),power=.27)

def couch(m,f):
    o,R=b.load(f)
    with m.at(o,R):
        # Claret damask settee on a quilted removal blanket.
        burgundy='a23f34'
        for s in (-1,1):
            for h in (-1,1):
                m.lathe([s*.326,0,h*1.024],[(-.087,.034),(-.05,.047),(.025,.053)],'56332b','elm')
        padded(m,[0,.092,0],[.84,.184,2.46],'713438',.022)
        for j in (-1,0,1):
            padded(m,[.067,.276,.671*j],[.676,.212,.668],'af4c3c')
            with m.at([-.294,.482,.671*j],rz(7)):
                padded(m,[0,0,0],[.236,.645,.668],burgundy,.058)
                for z in [-.13,.13]:
                    m.ball([.119,.07,z],[.013,.019,.02],"6f292a","cloth",7)
        for s in [-1,1]:
            padded(m,[-.01,.327,1.119*s],[.815,.556,.231],burgundy)
            m.tube([[-.312,.536,1.108*s],[.325,.536,1.108*s]],.136,'b2513e','cloth',12,.55)
            m.tube([[.32,.536,1.108*s],[.344,.536,1.108*s]],.122,'873127','cloth',12)
            m.tube([[.34,.536,1.108*s],[.354,.536,1.108*s]],.102,'b45944','cloth',12)
        # Blue drop cloth tucked beneath the webbing, keeping the rolled arms visible.
        path=[(-.436,.045),(-.45,.691),(-.417,.82),(-.22,.83),(-.141,.794),
              (-.105,.426),(.364,.4),(.429,.32),(.433,.06),(.406,-.001),(-.415,-.001)]
        for z,w,c in [(0,.96,'526e81'),(-.444,.029,'cfb585'),(.444,.029,'cfb585'),
                        (-.353,.075,'cc9047'),(.353,.075,'cc9047')]:
            for j,((x,y),(a,d)) in enumerate(zip(path,path[1:])):
                with m.at([0,0,z],np.eye(3)*(1.012 if z else 1)):
                    m.quad([[x,y,-w/2],[a,d,-w/2],[a,d,w/2],[x,y,w/2]],c,'grain' if z else 'cloth',(np.hypot(a-x,d-y),w),spec=0 if z else 34)
        # The man on the near end changes direction and the tag flips over.
        a=when('shot.seized.start')-3
        unfurl=ease((f-a+3)/17)
        swing=sin(pi*unfurl)
        r=rz(10*(1-unfurl)+7*sin((f-a)*.24)*np.exp(-.033*max(0,f-a)))@ry(174*(1-unfurl))@rx(4)
        tie=A([.034,.525+.061*swing,1.365+.16*swing])
        m.tube([[.016,.619,1.235],[.016,.64,1.28],tie,[.04,.64,1.282],[.05,.62,1.23]],.004,'dec796','grain',5)
        with m.at(tie+r@[0,-.095,0],r):
            m.box([0,0,-.003],[.408,.218,.005],"d7b578","grain")
            card(m,'sofa',.404,.214)

def upright(m,f):
    origin,R = b.piano(f)
    with m.at(origin,R):
        # Padded bottom board, sounding board and a complete projecting keyboard.
        wool='516e89'
        m.box([0,.59,-.125],[1.48,1.18,.348],"3b2c2b","elm")
        padded(m,[0,.624,-.122],[1.52,1.19,.4],wool,.034)
        m.quad([[-.746,.901,.08],[.746,.901,.08],[.746,1.193,.08],[-.746,1.193,.08]],wool,'cloth',(1.32,.277),spec=34)
        for y in [.16,.575,.978,1.196]:
            m.box([0,y,.085],[1.516,.018,.025],"d8a665","cloth")
        padded(m,[0,1.216,-.104],[1.566,.089,.46],'38536a',.02)
        m.box([0,.671,.223],[1.523,.089,.376],'2c2120','elm')
        m.box([0,.726,.248],[1.44,.075,.325],'161618','elm')
        for j in range(33):
            x=(j-16)*.0422
            m.box([x,.767,.286],[.033,.087,.264],'ffedce','grain',spec=33)
            if j%7 not in (2,6) and j<32:
                m.box([x+.021,.826,.291],[.026,.089,.252],'100e12','elm')
        padded(m,[0,.895,.128],[1.494,.098,.14],'597a91',.023)
        m.box([0,.134,.022],[1.52,.103,.205],'422e24','elm')
        for s in (-1,1):
            x=.729*s
            padded(m,[x,.75,.237],[.079,.158,.389],wool,.018)
            m.box([x,.091,.066],[.102,.09,.683],'342523','elm')
            m.lathe([x,.11,.343],[(0,.039),(.105,.044),(.14,.066),(.19,.052),(.409,.044),(.5,.061),(.565,.06)],'452723','elm')
            for z in (-.198,.315):
                m.ball([x,.038,z],[.039,.044,.033],'c78739','metal')
            m.tube([[x,.151,.388],[x,.15,.03]],.017,'966a45','metal')
            x=.544*s
            # Slings go under the base and taut to the hook above.
            path=[[x*.29,2.7,-.07],[x,1.27,-.344],[x,.033,-.348],[x,.018,.19],
                  [x,.625,.447],[x,.84,.449],[x*.29,2.7,-.07]]
            for a,d in zip(path,path[1:]):
                v=X*.039
                m.quad([a-v,d-v,d+v,a+v],"cc7a2e","cloth")
            m.tube([path[0],[0,3.22,-.1],[0,9.3,-.1]],.018,'604839','grain',7)
        for x in [-.126,0,.126]:
            m.tube([[x,.134,.12],[x,.102,.249],[x,.099,.329]],[.021,.025,.032],'ebac41','metal',8)
            m.ball([x,.105,.33],[.046,.023,.075],'ffd564','metal')
        m.quad([[-.744,.167,.101],[.744,.167,.101],[.744,.599,.101],[-.744,.599,.101]],wool,'cloth',(1.36,.47),spec=34)

def wall(m,w,h=4.3):
    # Local +z faces into the stairwell.
    for low,high,c in [(0,1.041,'48716f'),(1.041,h,'dbc092')]:
        m.box([0,(low+high)/2,-.08],[w,high-low,.157],c,'plaster',.62,spec=32)
    for y,h,z,c in [(.097,.194,.066,'513b31'),(.19,.026,.082,'845737'),
                     (.967,.088,.038,'573b2e'),(1.018,.026,.051,'b07749'),(1.037,.012,.036,'dcb679'),
                     (2.82,.052,.047,'976140'),(2.875,.042,.062,'5c3b28')]:
        m.box([0,y,z/2],[w,h,z],c,'elm')

def hall():
    m=Mesh()
    m.box([0,-.04,0],[4.4,.08,6.6],'885941','elm')
    with m.at([0,0,-1.37]):
        wall(m,4.7)
        for x in [-1.65,1.59]:
            m.box([x,1.52,.015],[.21,3.16,.112],'985e38','elm')
        # scumbled repair line and a warm caged sconce
        for x in [-1.09,1.09]:
            m.box([x,2.18,.036],[.119,.31,.082],'513224','metal')
            m.lathe([x,2.04,.105],[(0,.052),(.07,.077),(.21,.077),(.27,.052)],'ffdc97','plaster',10,.6,33)
            for y in [2.046,2.3]:
                m.lathe([x,y,.104],[(-.04,.039),(-.02,.087),(.014,.087),(.033,.04)],'5b3923','metal')
    with m.at([1.64,0,.08],ry(-90)):
        wall(m,4.9)
        for s in [-1,1]:
            m.box([.644*s,1.278,.061],[.152,2.556,.118],'5c392d','elm')
            m.box([.69*s,1.28,.13],[.028,2.56,.05],'bb865c','elm')
        m.box([0,2.5,.085],[1.48,.144,.175],'8a5640','elm')
        m.box([0,1.212,.076],[1.15,2.414,.089],'723925','elm',.66)
        for y,h in [(.52,.72),(1.66,1.28)]:
            for x in [-.25,.25]:
                m.box([x,y,.13],[.43,h,.03],'b0673f','elm')
                m.box([x,y,.148],[.39,h-.04,.03],'4d291d','elm')
                m.box([x,y,.165],[.358,h-.08,.021],'864429','elm')
        with m.at([.32,1.894,.182]):
            m.box([0,0,0],[.252,.145,.012],'d9a45b','metal')
            with m.at([0,0,.009]): card(m,'unit',.235,.123)
        m.box([-.46,1.11,.191],[.08,.225,.039],'b98b4c','metal')
        m.ball([-.46,1.11,.252],.058,'b98b4c','metal')
    with m.at([-1.785,0,-.082],ry(90)):
        # Window. Nothing interrupts the middle pane.
        for x in [-1.76,1.76]:
            with m.at([x,0,0]): wall(m,1.31)
        for y,h,c in [(.362,.725,'48716f'),(3.077,1.1,'d9ba8c')]:
            m.box([0,y,-.04],[2.24,h,.081],c,'plaster',.71)
        for x in [-1.086,1.086]:
            for w,z,c in [(.168,.012,'4d3325'),(.116,.063,'c58c53'),(.06,.105,'8f5735')]:
                m.box([x,1.656,z],[w,2.012,.055],c,'elm')
        for y in [.714,2.296,2.556]:
            m.box([0,y,.045],[2.33,.082,.136],'885938','elm')
            m.box([0,y+.029,.118],[2.35,.025,.037],'c2915a','elm')
        m.box([0,.693,.021],[2.488,.089,.428],'79452f','elm')
        m.box([0,3,-9],[24,20,.3],'b2d7d7','plaster',.32,33)
        for j in range(-4,5):
            with m.at([j*3,0,-8+.28*cos(j)]):
                h=2.56+.72*cos(j*7)
                m.box([0,h-3,0],[3,6,.22],['c99469','9cabb0','dfbc83'][j%3],'plaster',.7,33)
                m.box([0,h+.16,0],[3.06,.32,.69],'8e4e3c','elm',.6,33)
                for x in [-.875,0,.875]:
                    for y in [h-.91,h-2.61,h-4.31]:
                        m.box([x,y,.127],[.531,1.237,.04],'734934','elm',spec=33)
                        m.box([x,y,.158],[.463,1.136,.04],'385568','grain',spec=33)
                        m.box([x,y+.121,.192],[.47,.057,.043],'f9d398','elm',spec=33)
                        m.box([x,y-.642,.21],[.733,.085,.219],'ede0b9','plaster',spec=33)
    return m

def stairs():
    m=Mesh()
    m.box([0,-.087,.2],[5,.174,11.2],'987554','plaster',spec=36)
    for i in range(14):
        z=-(i+.5)*b.TREAD
        level=(i+1)*b.RISE
        m.box([0,level-.087,z],[2.84,.174,.40],'84583e','elm',spec=36)
        m.box([0,level-.032,z+.173],[2.844,.06,.052],'cc9261','elm')
        m.box([0,level+.002,z],[1.623,.004,.395],'7a3533','cloth',spec=36)
        for s in [-1,1]:
            m.box([.756*s,level+.005,z],[.032,.002,.398],'c6a467','cloth',spec=36)
            m.lathe([s*1.235,level-.02,z],[(-.035,.071),(.127,.061),(.205,.045),(.29,.062),(.46,.034),(.789,.04),(.88,.069),(.97,.06)],'523529','elm',10)
    for s in [-1,1]:
        m.tube([[s*1.235,1.046,-.01],[s*1.235,2.935,-5.6]],.072,'744930','elm')
        m.lathe([s*1.235,0,0],[(0,.139),(.2,.125),(.3,.09),(.89,.097),(1.,.12),(1.09,.073)],'4c2e24','elm')
        m.ball([s*1.235,1.14,0],.106,'bd8252','metal',10)
        with m.at([2.02*s,0,-1],ry(-s*90)): wall(m,10,6)
    with m.at([0,1.86,-5.6]): wall(m,5,5)
    return m

def stage(width, samples):
    global scope, walls
    scope = look.Look(width, samples=samples, samplers=men.SAMPLERS,
                      episode=PEOPLE.read_text()+PAINT, once=samples==4)
    men.upload(scope)
    lettering(scope)
    walls = {k:dict(draws=scope.upload(m.pack()),uniforms={'cabin':0}) for k,m in
             [('hall',hall()),('stairs',stairs())]}
    return scope

@lru_cache(None)
def underside(side):
    turn = hands.hand_turn(side,Z,Y)
    skin = hands.skin_of(side,'slab') @ turn.T
    return float(np.max(skin[:,1][skin[:,2]>.132]))-.003

def support(p,side,wrist,fwd,palm,guide):
    arm=hands.spec(wrist,guide,fwd,palm,'slab')
    arm['oppose']=A(-24.)
    return arm

def pose(k,f):
    p=business.pose(k,f)
    arms={}
    if k in CREW:
        i=CREW.index(k)
        s, row=2*(i%2)-1,1-i//2
        o,R=b.load(f)
        for h,side in [(1,'L'),(-1,'R')]:
            at=o+R@[s*(b.WIDTH/2+.062),-underside(side),row*b.SPAN+s*h*.167]
            arms[side]=support(p,side,at,R@[-s,0,-h*s*.04],R@Y,R@[.47*s,-1,.64*h*s])
        return hands.repose(p,arms,b.shoes(k,f))
    o,R=b.carton(f)
    take=f-when('moment.take')
    for h,side in [(1,'L'),(-1,'R')]:
        if k=="G":
            leave=ease((take+.5)/10)
            at=o+R@[.067,.083,h*(.192+underside(side))]+A([.283,.069,h*.054])*leave
            arms[side]=support(p,side,at,R@[-1,.065,0],R@[0,0,-h],[.15,-1,h*.55])
        elif k=="M" and side=='R' and when('word.twelve.hand')<=f<when('line.twelve.end')+12:
            # Give the work crew the credit, with one matter of fact sweep.
            t=f-when('word.twelve.hand')
            hand=ease(t/21)-ease((t-41)/19)
            arm=hands.spec([-.247,1.436,.188+.111*ease(t/37)],[-.25,-1,.62],
                           [.57,.35,.652],[.272,1,.135],'flat')
            arms[side]=hands.blend(hands.settled(p,side),(hand,arm,[.052,0,.021]))
        elif k=="M" and f>=when("word.boast.both")-16:
            show=ease((f-when("word.boast.both")+12-h*2)/23)
            hold=ease((take+25)/25)
            level=ease((take+25)/15)
            present=A([-.208,1.278,.082-h*.151])
            at=mix(present, o+R@[-.13,-underside(side),-h*.105],hold)
            at[1]-=.114*sin(pi*hold)
            at[0]-=.093*sin(pi*hold)
            arm=support(p,side,at,mix([.19+.173*h,.75,-.11-h*.465],R@X,level),
                        mix([1.,.04,.61],R@Y,level),[-.24,-1,-h*.66])
            arm['oppose']=A(-8.-16*level)
            arms[side]=hands.blend(hands.settled(p,side),(show,arm,[-.035,0,-h*.067]))
    return hands.repose(p,arms) if arms else p

def prepare(f,batch_type=Mesh):
    shot=play.cut[f]
    layers=[]
    extras=batch_type()
    if shot['set']=='stairs':
        couch(extras,f)
    else:
        if 'G' in shot['visible']:
            with extras.at(*b.carton(f)):
                box(extras)
        if shot['id']=='piano':
            upright(extras,f)
    if extras.batches:
        layers.append(dict(mesh=extras.pack(),uniforms=dict(cabin=0)))
    for k in shot['visible']:
        p,m=play.person(k,f,batch_type)
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist=('MG'+CREW).index(k),anchor=p['S'],speech=float(p['talk']))))
    return layers

def draw(f,layers,*,readback=None):
    wall=walls[play.cut[f]['set']]
    if play.cut[f]['set']=='stairs':
        feet=[(a-[0,.092,0]).tolist() for k in CREW for a,_,_ in b.shoes(k,f).values()]
        wall=dict(wall,uniforms=dict(cabin=0,outsole=feet,centerLoad=b.load(f)[0]))
    return scope.render([wall,*layers],play.lenses[f],readback=readback)
