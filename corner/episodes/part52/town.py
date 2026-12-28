"""The top of the old exchange. Cream limestone, copper trim, canal tiles."""
from math import pi,sin,cos
from model import A,Mesh,ry,rx,rz
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from motion import ease
import pink_coupe as coupe

def box(m,p,size,c,tex='plaster',tag=31,turn=None,scale=2):
    m.box(p,size,c,tex,scale,tag,rot=turn)

def textures(scope):
    # Minute notches and hour figures, after the office clock in 29.
    dial=Image.new('RGB',(768,768),'#ffe8b5')
    d=ImageDraw.Draw(dial)
    for j in range(60):
        x,y=sin(j*pi/30),-cos(j*pi/30)
        r=311 if j%5==0 else 340
        d.line((384+x*r,384+y*r,384+x*366,384+y*366),fill='#362c28',width=13 if j%5==0 else 5)
        if j%5==0:
            d.text((384+x*251,378+y*251),str(j//5 or 12),font=ImageFont.truetype('library/cast/DejaVuSerif-Bold.ttf',88),anchor='mm',fill='#302329')
    for r,w in [(376,7),(183,3),(167,5),(54,8)]:d.ellipse((384-r,384-r,384+r,384+r),outline='#b97c44',width=w)
    scope.plain('dial',np.asarray(dial))

def disc(m,x,y,z,r,depth,c,tag=31):
    m.tube([[x,y,z-depth],[x,y,z]],r,c,'metal',56,.33,tag,ref=A([0,1,0]))

def tower():
    m=Mesh()
    box(m,[0,-3,-1.61],[3.95,10,3.09],'c58455')
    for s in (-1,1):
        box(m,[1.91*s,-2,-.087],[.28,8,.24],'e9b777')
        for h in range(-12,5):
            box(m,[1.91*s,.39*h,.013],[.38,.28,.18],'dc9868')
        for y in (-1.61,1.61):
            disc(m,s*1.6,y,.12,.18,.24,'62412d')
            disc(m,s*1.6,y,.14,.124,.03,'cf8944')
    for y,w,h,c in [(2,4.43,.25,'693e33'),(2.16,4.59,.13,'36635d'),(-2.14,4.32,.31,'e9b680'),(-2,4.37,.09,'66372a'),(-2.35,4.22,.15,'924434')]:
        box(m,[0,y,-1.6],[w,h,w-.43],c,'elm')
    for x in [-1.32,-.44,.44,1.32]:
        box(m,[x,-3.81,-.031],[.54,2.57,.1],'573d38','elm')
        for j in range(13): box(m,[x,-2.6-.16*j,.037],[.553,.108,.06],'815242','elm',31,rx(26))
    # Belfry
    for x in [-1.55,-.52,.52,1.55]:
        box(m,[x,3.13,-.38],[.31,1.88,.32],'e4a568')
        box(m,[x,3.9,-.38],[.38,.18,.4],'f2ba7a')
    for x in [-1,0,1]:
        m.lathe([x,2.58,-.57],[(0,.35),(.09,.37),(.21,.27),(.56,.21),(.6,0)],'a47739','metal',14,spec=31)
        m.ball([x,2.52,-.57],.08,'755032','metal')
    box(m,[0,4.17,-1.56],[4.22,.41,3.52],'315755')
    m.lathe([0,4.31,-1.58],[(0,2.71),(.25,2.58),(.77,2.12),(2,0)],'427467','metal',8,spec=31)
    for r,z,c in [(1.80,.14,'693b28'),(1.75,.22,'215055'),(1.58,.23,'dda749'),(1.54,.24,'442d2a')]:
        disc(m,0,0,z,r,.22,c)
    for i in range(48):
        a,b=i*pi/24,(i+1)*pi/24
        xy=A([[0,0],[cos(a),sin(a)],[cos(b),sin(b)]])
        m.mesh(np.c_[xy*1.49,np.full(3,.251)],[[0,1,2]],.5+xy*.499,'ffffff','dial',spec=36)
    for i in range(12):
        a=i*pi/6
        m.ball([1.662*cos(a),1.662*sin(a),.217],.048,'dfb362','metal',7,.8,31)
    return m

def seconds(f):
    # At 32 seconds, fast-forward an extra 65. The first bell is at frame 1650.
    if 960<=f<=1020:
        u=(f-960)/60
        return 32+2*u+65*(u-.088*sin(2*pi*u))
    return f//30+ease(f%30,27,30)+(65 if f>1020 else 0)

def dial(m,f):
    t=seconds(f)
    advance=ease(t,58,60)+ease(t,118,120)
    for angle,r,w,z,c,tag in [(-59-t/120,.83,.104,.28,'32232b',37),(12-6*advance,1.21,.069,.315,'231f29',37),(-6*t,1.38,.041,.353,'e31916',38)]:
        with m.at([0,0,z],rz(angle)):
            box(m,[0,r*.408,0],[w,1.15*r,.026],c,'metal',tag)
            if tag==37:
                box(m,[0,r*.86,.002],[1.39*w,1.39*w,.027],c,'metal',37,rz(45))
            else: disc(m,0,-.223,.02,.069,.03,c,38)
    disc(m,0,0,.39,.106,.13,'48272a')
    disc(m,0,0,.41,.055,.021,'f6b644')

CAR=A([.0,-9.7,4.35])
def street():
    m=Mesh()
    box(m,[0,-9.83,5.4],[24,.256,18],'d9c9ac','plaster',33)
    for s in [1,-1]:
        z=4.55+s*2.82
        box(m,[0,-9.68,z+s*.93],[20,.21,1.86],'d0af8a','plaster',33)
        for x in np.arange(-8,9,.73):
            box(m,[x,-9.614,z],[.72,.155,.28],'ebcfae')
        for x in np.arange(-7,8,2):
            box(m,[x,-9.69,z-s*.36],[1.17,.013,.09],'fcebce')
        for x in [-4,3.53]:
            box(m,[x,-9.683,z-s*.4],[.39,.042,.29],'554843','metal')
            for i in range(5):box(m,[x-.14+i*.067,-9.65,z-s*.4],[.024,.015,.25],'2e2828')
    for x in [-3.45,3.62,5.43]:
        m.tube([[x,-9.6,1.09],[x,-8.96,1.09]],.086,'385653','metal',8)
        m.ball([x,-8.95,1.09],.116,'ae8051','metal',7)
    with m.at(CAR,ry(-90)):
        coupe.draw(m,coupe.Controls(door_left=72,door_right=72))
    # Worn bay markers and gutter cover.
    for x in [-3.17,3.2]:
        for z in [1.98,6.96]:
            box(m,[x,-9.691,z],[.067,.013,1.13],'fff3cb')
    return m

def city(m):
    rng=np.random.default_rng(127)
    for i in range(32):
        a=360*i/32
        r=rng.uniform(19,34)
        with m.at(ry(a)@[0,0,-r-17.5],ry(a)):
            for x,off in [(-3,0),(3.7,9)]:
                h=.7+2.3*sin(a+off)
                box(m,[x,h-10,0],[6.96,20,6.8],'c37e62','plaster',34)
                for s in (-1,1):box(m,[x,h+1.1,s*1.7],[7.1,.34,4.44],'8d615a','elm',34,rx(s*32))
                if i%4==0:
                    box(m,[x,h+2.2,0],[1.74,5,1.74],'be835a','plaster',34)
                    m.lathe([x,h+4.5,0],[(0,1.44),(.39,1.03),(2.44,.28),(3.93,.02)],'375759','metal',8,spec=34)
        with m.at(ry(a)@[0,0,-r],ry(a)):
            h=rng.uniform(-5.9,1.8)
            w=.237*r
            wall=rng.choice(['d1956d','c48558','ce9d85','c57857','c49c72','e7b67c'])
            tile=rng.choice(['975243','904739','3f555c','6f4349'])
            box(m,[0,h-9,0],[w,18,5.5],wall,'plaster',34)
            for y in range(4):
                for x in np.arange(-w*.45,w*.45,1.53):
                    box(m,[x,h-1.43-2.47*y,2.78],[.78,1.42,.16],rng.choice(['353745','514146','845247','dea45f']),'elm',34)
                    box(m,[x,h-2.1-2.47*y,2.91],[1.05,.1,.25],'edb685','plaster',34)
                    box(m,[x,h-1.22-2.47*y,2.88],[.85,.048,.06],'ce9276','elm',34)
                    for sign in (-1,1):
                        box(m,[x+.525*sign,h-1.43-2.47*y,2.83],[.22,1.4,.083],'455d57','elm',34)
                    if y==0 and i%3==1:
                        box(m,[x,h-1.72,3.035],[1.34,.063,.055],'4d382e','metal',34)
                        for j in range(-3,4):box(m,[x+.185*j,h-1.94,3.04],[.04,.53,.039],'503738','metal',34)
                box(m,[0,h-2.344-2.47*y,2.807],[w,.108,.244],'eebf8c','elm',34)
            box(m,[0,h,0],[w+.36,.21,5.88],'f2c9a6','plaster',34)
            for s in [-1,1]:
                box(m,[0,h+.83,s*1.4],[w+.44,.24,3.51],tile,'elm',34,rx(s*31))
            for x in [-1.86,.8]:
                hh=h+rng.uniform(1.8,3.5)
                box(m,[x,hh-1,.56],[.54,2.13,.7],wall,'plaster',34)
                box(m,[x,hh,.56],[.67,.17,.85],'573e38','elm',34)
            if i%3==1:
                box(m,[0,h+2.74,.12],[.041,3.02,.041],'423b36','metal',34)
                for y in [3.61,4.06]:
                    box(m,[0,h+y,.12],[1.7,.037,.036],'423b36','metal',34)

def rooftop():
    m=Mesh()
    box(m,[0,-.101,-5.5],[17,.197,11],'a6917b','plaster',30)
    box(m,[0,-.074,-.079],[17,.148,.37],'dfc49c','plaster',30)
    box(m,[0,-.158,-.081],[17,.038,.358],'a65333','elm')
    box(m,[0,-.221,-.098],[17,.084,.332],'755144','plaster')
    box(m,[0,-7.18,-5.62],[17,14,11],'c98962','plaster',32)
    for i in range(-11,12):
        box(m,[i*.79,-.077,-.079],[.007,.155,.372],'987357')
    for j in range(4):
        for x in np.arange(-7.75,8.9,2.77):
            y=-1.76-j*3.2
            box(m,[x,y,-.105],[1.42,1.985,.075],'ad754a')
            box(m,[x,y,-.07],[1.21,1.84,.036],'354251','metal')
            for s in (-1,1):
                box(m,[x+.70*s,y,-.106],[.105,2.04,.154],'f0c497')
                box(m,[x,y+s,-.086],[1.55,.127,.135],'ecc698')
            box(m,[x,y,-.053],[.062,1.86,.038],'a88465','elm')
            box(m,[x,y+.31,-.053],[1.27,.056,.038],'c1a380','elm')
    rng=np.random.default_rng(59)
    for i in range(545):
        x,z=rng.uniform([-2.48,-3.2],[3.2,-.27])
        q=rng.uniform(.01,.041)
        box(m,[x,.001,z],[q,q*.37,q*.68],rng.choice(['816752','cbb18d','ddc6a6','6c6360']),'grain',31,ry(x*73)@rx(x*7))
    for x in [-4.32,3.5,5.52]:
        box(m,[x,.55,-5.3],[.69,1.1,.58],'b45f43','plaster',32)
        box(m,[x,1.09,-5.3],[.86,.17,.69],'e6b891')
        for j in [-1,1]:m.tube([[x+.16*j,1.18,-5.3],[x+.16*j,1.49,-5.3]],.111,'794636','elm',8)
    stairwell(m)
    city(m)
    return m

def stairwell(m):
    for z,w in [(-2.54,1.36),(-.493,.369)]:
        box(m,[2.958,1.38,z],[.22,2.76,w],'d8895c','plaster',32)
    box(m,[2.96,2.464,-1.766],[.22,.621,2.913],'d8895c','plaster',32)
    box(m,[4.01,1.39,-.456],[2.103,2.77,.293],'d19068','plaster',32)
    box(m,[4.01,1.393,-3.1],[2.103,2.77,.27],'7b604f','plaster',32)
    box(m,[5.024,1.393,-1.728],[.17,2.77,2.73],'473534','plaster')
    for j in range(7):
        box(m,[4.826,.14+.24*j,-1.816],[.16,.17,2.379],'402f2e','elm')
    box(m,[4.637,1.917,-1.893],[.061,.086,2.32],'b98650','elm',31,rx(23))
    box(m,[3.977,2.823,-1.764],[2.58,.144,3.15],'3c6159','metal')
    box(m,[3.977,2.739,-1.764],[2.487,.128,3.03],'634237','elm')
    for z in [-1.924,-.606]:
        box(m,[2.862,1.106,z],[.2,2.212,.149],'62402d','elm')
        box(m,[2.773,1.106,z],[.061,2.212,.087],'355855','elm')
    box(m,[2.86,2.21,-1.269],[.232,.14,1.48],'345756','elm')
    for i in range(9):
        box(m,[2.847,2.318+.037*i,-1.294],[.084,.024,1.01],'794933','elm')
    for z in [-2.67,-2.756]:
        m.tube([[2.742,.02,z],[2.742,2.88,z],[3.3,3.04,z]],.036,'464238','metal',8,.35,31)
    for x in [3.56,4.49]:
        box(m,[x,1.53,-.269],[.7,.56,.074],'694838','elm')
        for i in range(7):
            box(m,[x,1.318+.07*i,-.205],[.609,.056,.095],'384d4a','metal',31,rx(-20))

def door(m,f):
    from blocking import leaf,bolt,LOCK,BANG
    with m.at([2.853,0,-1.862],leaf(f)):
        box(m,[0,1.075,.597],[.094,2.15,1.194],'41726d','elm')
        for y,h in [(1.617,.76),(.527,.812)]:
            box(m,[-.053,y,.59],[.036,h,.901],'253d3e','elm')
            box(m,[-.067,y,.59],[.028,h-.069,.845],'578582','elm')
        box(m,[-.068,1.083,1.017],[.044,.247,.126],'3c3533','metal')
        with m.at([-.153,1.09,1.018],rx(-17*bolt(f))):
            m.tube([[.092,0,0],[0,0,0],[0,0,-.203]],.026,'edbe67','metal',9,.53,31)
            m.ball([0,0,-.2],.033,'e6a646','metal',9,.6,31)
        box(m,[-.08,1.382,1.113],[.047,.081,.243],'453733','metal')
    # Black hasp against green paint and a bright brass padlock.
    dt=f-BANG
    sec=max(dt,0)/30
    # The shackle strikes the stone. Skid to a stop on the broad face.
    slide=min(.28,max(0.,sec-.48))
    reach=min(sec,.48)+slide*(1-slide/.56)
    roll=rx(min(180,264*sec))@rz(min(90,181*sec))
    floor=.001+abs(roll[1])@np.array([.0455,.0815,.096])
    bounce=.043*max(0.,1-((dt-17)/2)**2)+.009*max(0.,1-((dt-20)/1.1)**2)
    height=max(floor+bounce,LOCK[1]-4.91*sec**2)
    with m.at(LOCK+[-.49*reach,height-LOCK[1],.296*reach],roll):
        m.tube([[0,.06,-.06],[0,.163,-.06],[0,.192,-.04],[0,.199,.04],[0,.164,.06],[0,.063,.06]],.016,'dcd7bd','metal',8,.62,31)
        box(m,[0,0,0],[.091,.163,.192],'f7af37','metal')
        box(m,[-.047,-.048,0],[.009,.019,.193],'b36127','metal')
        m.ball([-.047,.01,0],[.006,.024,.024],'392722','grain',8)
        box(m,[-.05,-.009,0],[.017,.043,.02],'301e1c','metal')
    if 0<=dt<11:
        rng=np.random.default_rng(42)
        for j in range(21):
            vel=rng.uniform([-1.41,-1.7,-.827],[-.23,2.23,1.33])
            p=LOCK+vel*(sec+.036)+[0,-4.86*sec**2,0]
            m.tube([p,p-vel*.029],.006,'ffbb50','grain',4,.32,39 if dt<6 else 31)

def radio(m,f):
    import blocking as b
    o,r=b.radio(f)
    on=b.tx(f)
    with m.at(o,r):
        box(m,[0,0,0],[.076,.153,.041],'202337','rib')
        box(m,[0,.021,.021],[.065,.093,.01],'343746','metal')
        for j in range(6):box(m,[0,.006+.008*j,.027],[.048,.004,.004],'0c1020','rib')
        for x,h,radius in ((-.024,.216,.006),(.017,.1,.013)):
            m.tube([[x,.076,0],[x,.099,0],[x,h,0]],[.013,.012,radius],'171a24','rib',8,spec=31)
        box(m,[.016,.06,.028],[.016,.009,.003],'591720','metal',38 if on>.52 else 31)
        box(m,[-.008,.031,.034-.006*on],[.032,.026,.014],'ee7b32','grain')
        box(m,[0,-.039,.022],[.05,.016,.003],'c89958','metal')
