"""Upholstery, tea service, the hand truck and its paperwork."""
import numpy as np
from functools import lru_cache
from model import A,Mesh,ry,rx,rz,X,Y,Z,pi,sin,cos,col
import blocking as b

def piping(m,path,r=.006,c='c26043'):
    m.tube(path,r,c,'cloth',5,.39,-12,tile=(.18,2))
def stud(m,pt,r=.009):
    m.ball(pt,r,'edb359','metal',5,.42,-16)
def foot(m,s,t):
    rings=[]
    for y,x,z,w,d in [(0,.437,.998,.018,.034),(.034,.437,.998,.018,.034),(.166,.35,.98,.035,.041),(.197,.35,.98,.048,.052)]:
        rings.append([[(x+i*w)*s,y,(z+j*d)*t] for i,j in [(1,1),(1,-1),(-1,-1),(-1,1)]])
    m.rings(A(rings),[col(c) for c in ['48271c','b8753a','542719','ba7b3e']],'elm',.15,-13)
    m.quad(rings[0],'462518','elm',spec=-13)
    m.box([.437*s,.026,.998*t],[.0364,.009,.0678],'cea058','metal',spec=-16)
def pad(m,p,w,h,d,c,rot=None):
    with m.at(p,rot):
        m.lathe([0,0,0],[(h*a,w*t,d*t) for a,t in [(-1,0),(-.92,.87),(-.64,.98),(.05,1),(.71,.979),(.94,.90),(1,0)]],
            c,'cloth',16,.45,-12,tile=(2.3,.71),power=.32)
@lru_cache(None)
def frame():
    m=Mesh()
    m.box([0,.231,0],[.79,.14,2.12],'612121','cloth',2,-12)
    m.box([0,.172,0],[.792,.039,2.126],'61301e','elm',2,-13)
    m.box([.401,.237,0],[.012,.129,2.11],'772325','cloth',3,-12)
    for t in [-1,1]:
        for s in [-1,1]:foot(m,s,t)
        # End rail stands clear of the upholstered well on four brackets.
        m.tube([[-.379,b.RAIL,t*b.END],[.379,b.RAIL,t*b.END]],b.RADIUS,'8d4d29','elm',10,.44,-13,tile=(.17,1.9))
        for s in [-1,1]:
            for x in [.127,.361]:
                m.tube([[x*s,b.RAIL,t*1.024],[x*s,b.RAIL,t*b.END]],.022,'855136','elm',7,.36,-13)
                stud(m,[x*s,b.RAIL,t*(b.END+.015)],.011)
        pad(m,[0,.409,.962*t],.402,.227,.112,'70202a')
        # Scroll around X with a separately worked end panel
        m.tube([[-.397,.655,t*.996],[-.324,.655,t*.996],[.25,.655,t*.996],[.397,.655,t*.996],[.428,.655,t*.996]],
            [.13,.153,.154,.151,.134],'8e2b31','cloth',16,.55,-12,tile=(2,1.5))
        for x,r in [(.417,.143),(.429,.124)]:
            piping(m,[[x,.655+r*cos(a),t*(.996+r*sin(a))] for a in np.linspace(0,2*pi,21)])
        for a in np.linspace(0,2*pi,16,endpoint=False):stud(m,[.435,.655+.103*cos(a),t*(.996+.103*sin(a))],.0105)
        piping(m,[[.405,.193,.86*t],[.405,.47,.86*t],[.42,.563,.902*t]])
        piping(m,[[.411,.19,1.05*t],[.411,.407,1.05*t],[.421,.538,1.05*t]])
        for j in range(6):
            stud(m,[.408,.209+j*.05,1.026*t])
    for z in np.arange(-.83,.86,.060):stud(m,[.413,.227,z])
    pad(m,[-.323,.562,0],.105,.389,1.086,'68232a',rz(5))
    for i in [-1,0,1]:
        z=i*.575
        pad(m,[.097,.393,z],.315,.112,.288,'9e3433')
        for y in [.327,.46]:
            piping(m,[[.379,y,z-.279],[.406,y,z-.24],[.409,y+.007,z],[.406,y,z+.24],[.379,y,z+.279]],.0044)
        pad(m,[-.221,.713,z],.139,.251,.292,'92292e',rz(9))
        for j in [-1,1]:
            piping(m,[[-.087,.499,z+j*.245],[-.066,.664,z+j*.264],[-.117,.878,z+j*.26],[-.194,.948,z+j*.254]],.0045)
            m.ball([-.085,.73,z+j*.14],[.013,.019,.019],'592026','cloth',6,.6,-12)
    # A high-contrast whip stitch crosses the bead on the near scroll.
    for i in range(5):
        z=1.003+i*.0055
        y=.655-(.124**2-(z-.996)**2)**.5
        m.tube([[.428,y-.014,z-.004],[.438,y-.003,z],[.434,y+.012,z+.004]],.0029,'ffdb16','grain',5,.42,-18)
    m.tube([[.433,.543,1.014],[.445,.521,1.013],[.443,.510,1.006]],[.004,.003,.001],'ffdb16','grain',5,.5,-18)
    return m.pack()

def sofa(f):
    o,Q,_=b.load(f)
    output={}
    for name,v in frame().items():
        r=v.copy()
        r[:,:3]=(v[:,:3]-[0,b.RAIL,0])@Q.T+o
        r[:,3:6]=v[:,3:6]@Q.T
        if name in ('cloth','grain','metal'):
            soft=(v[:,1]>.5)&(abs(v[:,2])>.85)
            d=np.clip((.168-abs(r[:,2]))/.082,0,1)
            r[soft,0]-=np.maximum(0,r[soft,0]-.469)*d[soft]
            push=.015*b.e(f,548,583)*np.clip((v[soft,1]-.50)*4,0,1)*np.clip(1-abs(v[soft,0])*4,0,1)
            r[soft,:3]-=(np.sign(v[soft,2])*push)[:,None]*Q[:,2]
        output[name]=r
    return output

def china(m,f):
    cup,dish,q=b.tea(f)
    with m.at(dish,q):
        m.lathe([0,0,0],[(-.009,0),(-.009,.053),(.007,.106),(.013,.105),(.003,.063),(.002,0)],'f6e7d5','grain',20,.72,-14)
        m.lathe([0,0,0],[(.009,.106),(.012,.106)],'1d4d77','grain',20,.7,-16)
    with m.at(cup,q):
        m.lathe([0,0,0],[(-.009,0),(-.009,.033),(.003,.036),(.023,.048),(.08,.055),(.084,.052),(.059,.049)],'eeeada','grain',20,.62,-14)
        for y,c in [(.07,'20547b'),(.076,'b99744')]:
            m.lathe([0,0,0],[(y,.055),(y+.003,.055)],c,'grain',20,.55,-16)
        m.lathe([0,0,0],[(.068,.051),(.068,0)],'4d2516','grain',18,.5,-13)
        m.tube([[-.044,.009,0],[-.075,.022,0],[-.087,.046,0],[-.081,.066,0],[-.05,.067,0]],.008,'f9efd9','grain',7,.6,-14)

def order(m,f):
    o,q=b.pad(f)
    with m.at(o,q):
        m.box([0,0,0],[.249,.357,.012],'704126','elm',3,-13)
        m.box([0,0,.008],[.227,.321,.004],'e8dfbe','grain',3,-14)
        m.box([0,.145,.021],[.118,.042,.01],'776b53','metal',3,-16)
        m.box([0,.149,.029],[.057,.014,.005],'be996c','metal',3,-16)
        for j in range(11):
            m.box([0,.11-j*.023,.0105],[.208,.0015,.001],'726653','grain',spec=-10)
        m.box([0,-.067,.013],[.226,.181,.004],'efe3ca','grain',spec=-14)
        for j in range(5):
            m.box([0,.008-j*.029,.0154],[.212,.0015,.0004],'897d61','grain',spec=-10)
            m.box([-.1+j*.05,-.064,.0155],[.001,.157,.0005],'927a59','grain',spec=-10)
    o,q=b.picture(f)
    with m.at(o,q):
        m.box([0,0,0],[.15,.167,.001],'fffbe1','grain',spec=-14)
        m.quad([[-.068,-.07,.0007],[.068,-.07,.0007],[.068,.076,.0007],[-.068,.076,.0007]],'ffffff','suspect',spec=-19)
