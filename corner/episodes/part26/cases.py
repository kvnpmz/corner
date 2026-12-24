"""The two dispatch cases. Local +Z is the lock edge, +X the end Marv can see."""
from math import cos, sin, pi
from model import A, X, Y, Z, O, rx, ry, rz, Mesh, ease, mix
import numpy as np
import pink_coupe as coupe
from PIL import Image, ImageDraw, ImageFont

B = '995132'
COFFEE = '67371f'
BR = 'dbaa52'
HI = 'ffe39b'
BLACK = '21182a'
TILT = rx(11)
CASE = A([.695,.835,1.792])
OTHER = A([.668,.927,1.348])
TICKS = [196,205,216,224,230,242,250,258,326,333,340,348,354,361,371,379,387,395,403,412,420]
BACK = 470
CLICKS = [479,484]
SNAP = 1155

def e(f,a,b):
    return float(ease((f-a)/(b-a)))

def bump(f,a,b,c):
    return e(f,a,b)-e(f,b,c)

def drop(f,second=False):
    end = 13 if second else 32
    return (.17 if second else .236)*(1-e(f,end-22,end))+.006*bump(f,end,end+2,end+5)

def at(f,p,second=False):
    return (OTHER if second else CASE)+TILT@A(p)+Y*drop(f,second)

def lid(f):
    return 96*(e(f,575,625)-e(f,1136,SNAP))+2*bump(f,619,626,634)+2*bump(f,SNAP,SNAP+2,SNAP+4)

def raised(f):
    return e(f,1000,1021)-e(f,1093,1115)

def vial(f,press=False):
    h=raised(f)
    if press:
        return A([0,.085-.005*h,0])
    return A([-.064*h,.085+.125*h,.108*h])

def step(f):
    return sum(e(f,t-5,t) for t in TICKS)-e(f,BACK-6,BACK)

def catch(f,i):
    t=CLICKS[i]
    return 149*(e(f,t-4,t+2)-e(f,1143,1155))+10*bump(f,t,t+3,t+8)+(57*bump(f,430,441,447) if i==1 else 0)

def ink(scope):
    def sign(name,sz,fg,bg,label,font='Sans',size=80):
        im=Image.new('RGB',sz,'#'+bg)
        d=ImageDraw.Draw(im)
        ft=ImageFont.truetype('/usr/share/fonts/TTF/DejaVu'+font+'-Bold.ttf',size)
        d.text((sz[0]//2,sz[1]//2-3),label,font=ft,fill='#'+fg,anchor='mm')
        scope.plain(name,np.asarray(im))
    sign('brass',(320,104),'2c1920','ffda80','GUS','Serif',106)
    sign('cream',(416,96),'16364a','fffdf3','LOTION','Sans',88)
    for key in 'MG':
        bg,fg=('1e1d29','fff4dc') if key=='M' else ('fffbf0','2c2230')
        im=Image.new('RGB',(768,384),'#'+bg)
        d=ImageDraw.Draw(im)
        ft=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf',118)
        d.multiline_text((384,191),'NO PLANS\nTODAY',font=ft,anchor='mm',align='center',spacing=14,fill='#'+fg)
        scope.plain('jersey'+key,np.asarray(im))
    tag=np.load(coupe.HERE/'maps.npz')['plate'].copy()
    orig=tag.copy()
    tag[19:83,20:365]=tag[20,21]
    tag[19:83,38:154]=orig[19:83,24:140]
    tag[19:83,154:358]=orig[19:83,160:364]
    scope.plain('plate',tag)

def bottle(m,f,label,press):
    # Same two-step flip cap as in the stakeout. Lying on its side.
    with m.at(vial(f,press),rz(-90)@ry(-90) * 1.55):
        m.lathe([0,-.055,0],[(0,0),(0,.019),(.004,.022),(.075,.022),(.088,.019),(.094,.012),(.098,0)],'fffaf1','grain',20,.7,-32)
        m.lathe([0,.04,0],[(0,.013),(.016,.013),(.017,0)],'fff4dd','grain',16,.6,-32)
        m.lathe([0,.056,0],[(0,.013),(.0015,.013)],'695a54','grain',16,.4,-32)
        m.lathe([0,.057,0],[(0,.0134),(.005,.013),(.006,0)],'fffbe8','grain',16,.4,-32)
        if label:
            for lo,hi in [(-.047,-.045),(.018,.021)]:
                m.lathe([0,0,0],[(lo,.0221),(hi,.0221)],'277c88','flat',20,.4,-32)
            for j in range(8):
                a,b=(j-4)*.145,(j-3)*.145
                def pt(t,y):
                    return [sin(t)*.02235,y,cos(t)*.02235]
                m.quad([pt(b,-.045),pt(b,.018),pt(a,.018),pt(a,-.045)],'ffffff','cream',uv=A([[0,1-(j+1)/8],[1,1-(j+1)/8],[1,1-j/8],[0,1-j/8]]),spec=-31)

def well(m):
    # Machined lip, vertical cut, dark backing. Trace the shoulder and the step down to the cap.
    topo=[(-.207,0),(-.088,0),(-.088,.031),(-.080,.0365),(.03,.0365),(.052,.031),
          (.061,.0225),(.096,.0225),(.1,.0195),(.1,0),(.207,0)]
    m.box([0,.034,0],[.416,.03,.275],'0e0915','cloth',6,spec=-34)
    for s in (-1,1):
        for (a,h),(b,k) in zip(topo,topo[1:]):
            p=A([a,.09,h*s])
            q=A([b,.09,k*s])
            if a!=b:
                m.quad([p,q,[b,.09,s*.137],[a,.09,s*.137]],'494454','cloth',uv=A([[a,h],[b,k],[b,.137],[a,.137]])*9,spec=-34)
            if h+k>0:
                m.quad([p,q,q-.042*Y,p-.042*Y],'1d1c2a','grain',spec=-34)
                m.tube([p,q],.00125,'8c8591','grain',5,spec=-34,ref=Y)

def dial(m,f):
    m.box([0,.06,.154],[.103,.079,.012],BLACK,'elm',7)
    with m.at([0,.061,.159],rx(90)):
        m.lathe(O,[(0,.04),(.005,.04),(.007,.038),(.007,0)],BR,'metal',32,.2,-33)
        with m.at(O,ry((step(f)-len(TICKS)+1)*22.5)):
            m.lathe(O,[(.007,.034),(.022,.034),(.025,.032),(.025,0)],'302539','grain',32,.12,-32)
            for j in range(16):
                with m.at(O,ry(22.5*j)):
                    m.box([0,.0254,-.026],[.0025 if j%4 else (.009 if not j else .004),.001,.015 if j%4==0 else .007],HI if j else 'ff2a16','flat',spec=-31)
                    m.box([0,.015,-.034],[.0016,.012,.001],BR,'metal',spec=-33)
            m.lathe([0,.026,0],[(0,.014),(.001,.014),(.003,.012),(.003,0)],BR,'metal',12,.4,-33)
    m.box([0,.102,.164],[.012,.012,.004],'ff4523','flat',spec=-31)

def luggage(m,f,other=False,label=True,press=False):
    t=-40 if other else f
    with m.at(at(f,O,other),TILT):
        m.box([0,.02,0],[.432,.04,.30],B,'elm',5,spec=-30)
        for s in (-1,1):
            m.box([s*.211,.065,0],[.01,.054,.30],B,'elm',5,spec=-30)
            m.box([0,.064,s*.143],[.416,.056,.014],B,'elm',5,spec=-30)
            m.box([0,.088,s*.15],[.43,.006,.005],COFFEE,'elm',8)
            m.box([s*.216,.088,0],[.003,.006,.3],COFFEE,'elm',8)
            for z in [-.135,.135]:
                m.box([s*.19,.017,z],[.061,.034,.037],BR,'metal',9,spec=-33)
                m.ball([s*.204,.019,z*1.14],[.004]*3,HI,'metal',6,spec=-33)
            m.box([s*.153,.046,.151],[.047,.062,.006],BR,'metal',8,spec=-33)
            m.box([s*.153,.055,.156],[.032,.024,.007],BLACK,'grain')
            m.box([s*.153,.061,.16],[.028,.007,.005],HI,'metal',8,spec=-33)
            m.tube([[s*.089,.036,.15],[s*.089,.036,.202]],.008,BR,'metal',8,spec=-33,ref=Y)
        m.tube([[-.09,.036,.202],[.09,.036,.202]],.013,'472a25','elm',12,spec=-30)
        with m.at([.22,.046,0],ry(90)):
            m.box(O,[.16,.062,.006],COFFEE,'elm',5)
            m.quad([[-.076,-.026,.0031],[.076,-.026,.0031],[.076,.026,.0031],[-.076,.026,.0031]],'ffffff','brass' if not other else 'metal',spec=-31)
        for s in (-1,1):
            for z in (-.122,.122):
                m.box([s*.13,-.008,z],[.035,.018,.023],COFFEE,'elm',6,spec=-30)
            m.box([s*.153,.046,.153],[.054,.075,.002],COFFEE,'elm',7,spec=-30)
        dial(m,t)
        if lid(t)>0:
            well(m)
            bottle(m,t,label,press)
        with m.at([0,.093,-.15],rx(-lid(t))):
            m.box([0,.044,.15],[.432,.02,.30],B,'elm',5,spec=-30)
            m.box([0,.054,.15],[.414,.004,.279],'ba774a','cloth',9,spec=-30)
            for s in (-1,1):
                m.box([0,.056,.15+s*.13],[.394,.001,.003],'673922','grain',6,spec=-30)
                m.box([s*.199,.056,.15],[.003,.001,.258],'673922','grain',6,spec=-30)
            m.box([0,.033,.15],[.418,.005,.28],'31283d','cloth',8,spec=-34)
            for s in (-1,1):
                m.box([s*.211,.017,.15],[.01,.034,.3],B,'elm',5,spec=-30)
                m.box([0,.017,.15+s*.144],[.42,.034,.012],B,'elm',5,spec=-30)
                m.box([s*.164,.054,.15],[.021,.007,.3],COFFEE,'elm',8)
                for z in (.015,.285):
                    m.box([s*.19,.04,z],[.061,.034,.037],BR,'metal',9,spec=-33)
                    m.ball([s*.2,.057,z],[.004]*3,HI,'metal',6,spec=-33)
                m.box([s*.153,.022,.302],[.048,.036,.009],BR,'metal',9,spec=-33)
                with m.at([s*.153,.02,.312],rx(-catch(t,int(s>0)))):
                    m.tube([[-.026,0,0],[.026,0,0]],.006,HI,'metal',8,spec=-33)
                    m.box([0,-.036,0],[.039,.07,.008],'ffc14d','metal',12,spec=-33)
                    m.box([0,-.037,.004],[.024,.033,.002],BLACK,'elm',8)
                    m.box([0,-.072,0],[.043,.009,.015],HI,'metal',8,spec=-33)
