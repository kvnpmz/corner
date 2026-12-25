"""Stationery, furniture and the long hand."""
from math import cos, sin, pi
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from model import A, Y, Z, rx, ry, rz, mix
from directions import when
from blocking import e

def typeface(size,family='DejaVuSansCondensed-Bold'):
    return ImageFont.truetype('/usr/share/fonts/TTF/'+family+'.ttf',size)

def label(scope,key,words,bg,ink,w,h,pt,face='DejaVuSerif-Bold'):
    im=Image.new('RGB',(w,h),'#'+bg)
    d=ImageDraw.Draw(im)
    d.rectangle((6,6,w-6,h-6),outline='#'+ink,width=3)
    d.text((w*.5,h*.465),words,anchor='mm',fill='#'+ink,font=typeface(pt,face))
    scope.plain(key,np.asarray(im))

def textures(scope):
    label(scope,'name','MARV','1b2928','ffda88',540,137,103)
    label(scope,'records','RECORDS','264744','ffebb9',480,128,74,'DejaVuSansCondensed-Bold')
    ink='#223d48'
    im=Image.new('RGB',(860,1140),'#fff1cb')
    d=ImageDraw.Draw(im)
    d.rectangle([39,42,821,1094],outline=ink,width=5)
    d.rectangle([39,42,821,199],fill=ink)
    d.text((430,121),'TIME SHEET',font=typeface(100),anchor='mm',fill='#fff3ce')
    d.text((70,250),'EMPLOYEE',font=typeface(38),anchor='lm',fill=ink)
    d.text((772,251),'MARV',font=typeface(54,'NimbusMonoPS-Bold'),anchor='rm',fill=ink)
    for y in [302,383,555,708,861]:
        d.line((40,y,820,y),fill=ink,width=4)
    d.text((330,343),'ACTIVITY',font=typeface(46),anchor='mm',fill=ink)
    d.text((716,343),'HRS',font=typeface(46),anchor='mm',fill=ink)
    d.line((622,302,622,860),fill=ink,width=5)
    # His rounded, slightly uphill block printing. Each letter is a single pen stroke.
    g=[(.93,.17),(.73,.04),(.38,.05),(.14,.24),(.06,.6),(.12,.87),(.35,1.),(.76,.96),(.92,.78),(.91,.56),(.51,.56)]
    o=[(.65,.07),(.42,.02),(.17,.16),(.03,.5),(.11,.86),(.35,1.),(.69,.96),(.92,.73),(.99,.4),(.88,.12),(.6,.06)]
    n=[(.03,1.),(.11,.03),(.84,.98),(.96,.01)]
    i=[(.15,.04),(.87,.04),(.53,.04),(.46,.98),(.15,.98),(.83,.98)]
    def write(points,x,y,w,h):
        pts=[(x+w*u+(1-v)*6,y+v*h) for u,v in points]
        d.line(pts,fill='#153c85',width=15,joint='curve')
        for p,q in [pts[0],pts[-1]]:
            d.ellipse([p-7,q-7,p+7,q+7],fill='#153c85')
    for j,stroke in enumerate((g,o,o,n,i,n,g)):
        write(stroke,65+j*77,422+[2,-2,0,1,-3,-6,-4][j],60,[103,97,101,100,98,104,100][j])
    write([(.59,.44),(.21,.26),(.23,.11),(.56,.02),(.87,.11),(.88,.24),(.46,.48),
           (.11,.7),(.1,.87),(.39,.99),(.7,.98),(.95,.82),(.94,.69),(.61,.47)],669,402,96,132)
    d.line((79,1020,763,1020),fill=ink,width=3)
    d.text((81,1052),'EMPLOYEE SIGNATURE',font=typeface(30),anchor='lm',fill=ink)
    d.text((135,946),'Marv',font=typeface(143,'Z003-MediumItalic'),anchor='lm',fill='#153c85')
    scope.plain('form',np.asarray(im))
    dial=Image.new('RGB',(768,768),'#fae9bd')
    d=ImageDraw.Draw(dial)
    for j in range(60):
        x,y=sin(j*pi/30),-cos(j*pi/30)
        r=312 if j%5==0 else 348
        d.line((384+x*r,384+y*r,384+x*370,384+y*370),fill='#362f29',width=16 if j%5==0 else 6)
        if j%5==0:
            d.text((384+x*254,380+y*254),str(j//5 or 12),font=typeface(87),anchor='mm',fill='#302622')
    scope.plain('dial',np.asarray(dial))

def sign(m,w,h,key):
    x,y=w/2,h/2
    m.quad([[-x,-y,0],[x,-y,0],[x,y,0],[-x,y,0]],'ffffff',key,spec=-33)

def report(m):
    m.box([0,0,-.004],[.245,.332,.009],'673226','cloth',2.2,spec=-31)
    for s in (-1,1):
        m.box([s*.086,.151,-.009],[.013,.012,.003],'ce9566','metal',spec=-31)
    m.box([0,.15,-.009],[.132,.019,.004],'392624','metal',spec=-31)
    m.box([0,-.002,.002],[.23,.306,.004],'d9c19e','grain',spec=-31)
    with m.at([0,-.002,.0043]):
        sign(m,.23,.306,'form')
    m.box([0,.151,.007],[.105,.024,.008],'897658','metal',spec=-31)
    m.box([0,.144,.012],[.107,.006,.005],'d6bb8b','metal',spec=-31)
    for x in [-.041,.041]:
        m.ball([x,.156,.013],[.004]*3,'3b342c','metal')

def clock(m,f,live=True):
    at=when('line.traffic.end')+39
    step=e(f,at-1,at+2) if live else 0.
    seconds=(f-at)//30+e(f,(f-at)//30*30+at,(f-at)//30*30+at+2) if live else -1.
    with m.at([1.718,2.09,.854],ry(-90)):
        with m.at([0,0,0],rx(90)):
            m.lathe([0,0,0],[(-.03,0),(-.03,.299),(.026,.306),(.042,.292),(.051,.276),(.048,.265),(.04,.262)],'493126','elm',48,spec=-31)
            m.lathe([0,0,0],[(.04,.265),(.048,.27),(.048,.276)],'d19e59','metal',48,spec=-31)
        for j in range(48):
            a,b=j*pi/24,(j+1)*pi/24
            xy=A([[0,0],[cos(a),sin(a)],[cos(b),sin(b)]])
            m.mesh(np.c_[xy*.267,np.full(3,.042)],[[0,1,2]],.5+xy*.499,'ffffff','dial',spec=-33)
        for angle,w,r,z,col in [(-120,.021,.145,.050,'2c201d'),(6.-6.*step,.014,.231,.056,'312421'),
                                  (-6*seconds,.006,.247,.063,'b72c19')]:
            with m.at([0,0,z],rz(angle)):
                m.box([0,r*.42,0],[w,r*1.16,.005],col,'metal',spec=-31)
        m.ball([0,0,.07],[.021,.021,.01],'ab502a','metal')

def door(m,f):
    # Hinges are on the far jamb. He follows the latch into the room.
    turn=-33-62*e(f,-7,24)+3*e(f,24,33)
    with m.at([.46,0,2.936],ry(turn)):
        m.box([-.51,1.061,0],[1.009,2.112,.046],'87492a','elm',1.1,spec=-31)
        for y,h in [(.521,.726),(1.54,.825)]:
            m.box([-.507,y,-.024],[.77,h,.018],'4c2924','elm',1.7,spec=-31)
            m.box([-.507,y,-.035],[.735,h-.046,.019],'b67744' if y<1 else '789b92','elm' if y<1 else 'plaster',1.3,spec=-31)
        m.box([-.914,.998,-.034],[.082,.23,.022],'cc9951','metal',spec=-31)
        m.ball([-.915,1.015,-.089],[.044,.042,.042],'e4b465','metal',spec=5)

def room(m):
    def box(p,size,c,tex='elm',scale=1.5,tag=-31):
        m.box(p,size,c,tex,scale,spec=tag)
    def panel(cx,span,z):
        box([cx,1.61,z],[span,3.22,.072],'c0b89a','plaster',.87,-30)
        box([cx,.487,z+.049],[span,.974,.04],'3b6562','elm',1.18,-30)
        for y,h,w,clr in ((.07,.14,.105,'493227'),(.94,.08,.10,'62412c'),(.991,.02,.124,'bd8850'),
                          (2.72,.09,.12,'63412e'),(2.775,.022,.13,'ab7850')):
            box([cx,y,z+.032],[span,h,w],clr)
        for x in np.arange(cx-span/2+.08,cx+span/2,.44):
            box([x,.51,z+.079],[.033,.797,.026],'426a62')
    box([0,3.146,.59],[11,.09,12],'958674','plaster',.8,-30)
    box([0,-.051,1],[11,.1,9],'7b5640','elm',1.8,-30)
    panel(-1.08,5.75,-1.45)
    with m.at([1.82,0,.762],ry(-90)):
        panel(0,4.512,0)
    with m.at([-.05,0,2.99],ry(180)):
        for s in [-1,1]:
            panel(s*1.602,2.144,0)
            box([s*.578,1.111,.047],[.116,2.222,.169],'6a3e29')
            box([s*.541,1.101,.146],[.028,2.21,.031],'b9804a')
        box([0,2.724,0],[1.067,1.17,.077],'c0b89a','plaster',1.,-30)
        box([0,2.185,.072],[1.29,.127,.127],'683b26')
        box([0,2.139,.146],[1.137,.033,.031],'bd8450')
    with m.at([0,0,5.03],ry(180)):
        panel(0,7,0)
        box([0,2.03,.102],[.79,.225,.04],'c79153')
        with m.at([0,2.03,.125]):
            sign(m,.747,.187,'records')
    # Three steel cabinets and brass pulls, seen in the reverse.
    for j in range(3):
        x=.52+j*.416
        box([x,.719,-1.062],[.405,1.438,.525],'435956','metal',1.65)
        box([x,1.45,-1.062],[.409,.026,.534],'708074','metal')
        for i in range(4):
            y=.243+i*.331
            box([x,y,-.786],[.375,.315,.038],'526968','metal')
            box([x,y+.064,-.759],[.122,.052,.018],'be8852','metal')
            box([x,y+.064,-.747],[.099,.03,.008],'decd9f','grain')
            box([x,y-.035,-.738],[.143,.023,.043],'c3a279','metal')
        if j!=1:
            for i in range(4+j*2):
                box([x,.0+1.503+i*.075,-1.023],[.385-i*.012,.067,.427],'785342' if i%2 else 'b5905b')
    # Venetian blinds. Side light rakes the wall and falls across the veneer.
    box([-.671,1.825,-1.354],[1.322,1.48,.072],'573426')
    box([-.671,1.831,-1.304],[1.205,1.34,.041],'edcc92','plaster',.8,-32)
    for i in range(17):
        box([-.671,1.212+i*.078,-1.245],[1.204,.049,.051],'af875f')
    for x in [-1.124,-.214]:
        box([x,1.837,-1.207],[.016,1.348,.016],'604234')
    box([-.671,1.096,-1.25],[1.425,.068,.218],'8e5936')
    for x in [-.436,1.444]:
        box([1.684,1.865,x],[.109,1.234,.056],'8f5b32')
    # Walnut desk and a single brass nameplate.
    box([0,.745,.805],[1.46,.044,.76],'995939','elm',1.36,-30)
    box([0,.718,.805],[1.445,.01,.746],'d89d63')
    box([0,.682,.805],[1.402,.065,.71],'633424')
    box([0,.418,1.076],[1.28,.48,.043],'6b3a29')
    for s in [-1,1]:
        box([s*.563,.33,.805],[.226,.66,.665],'6a3c27')
        box([s*.563,.064,.805],[.236,.128,.68],'412823')
    with m.at([-.122,.767,.764],ry(-13)):
        box([0,.011,0],[.313,.022,.086],'48281e')
        box([0,.026,0],[.285,.01,.062],'ac733c','metal')
        with m.at([0,.059,.003],rx(-19)):
            box([0,0,0],[.279,.078,.016],'d79f51','metal')
            with m.at([0,0,.009]):
                sign(m,.265,.067,'name')
    return m
