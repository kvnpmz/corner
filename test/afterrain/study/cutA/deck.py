"""Stern of the Stella. The deck is the reference frame for the performance."""
from model import A,O,X,Y,Z,col,sin,cos,pi,ease,mix,rx,ry,rz,np,norm,Rng
import os

def camera(t):
    if os.getenv('CLOSE'):
        return A([.057-.061*t/6,.455,1.52]),A([.006,.389,-.056]),28.7
    u=.68*t/6+.32*ease(t/6)
    return mix([-.146,.425,2.27],[.018,.36,1.75],u),A([.028,.245,.025]),38.4

def make(m):
    rail(m)
    buoy(m)
    wheelhouse(m)

def rail(m):
    # Layered cross section of the teak cap and its brass edge.
    m.box([0,-.033,.05],[2,.066,.258],"894729","elm",scale=1.45)
    m.box([0,-.058,.052],[2,.012,.263],"432119","elm",scale=1.19)
    m.box([0,-.066,.053],[2,.008,.241],"b77b36","metal",scale=1.75)
    m.box([0,-.088,.054],[2,.036,.23],"462d23","elm",scale=1.35)
    m.box([0,-.32,.02],[2,.515,.241],"214650","elm",scale=.98)
    # continuous sign with reveals in the siding
    for k in range(5):
        y=.940-k*.202
        x=-.489
        z=.146-.001*(k%2)
        p=[[x,-.49+.411*v,z] for v in [y-.198,y]]
        m.quad([p[0],p[0]+X*.833,p[1]+X*.833,p[1]],"ffffff","stella",(.999,.198),(0,y-.198))
        m.box([-.07,p[0][1]-.002,.144],[.84,.004,.0035],"111e25")
    for x in [-.405,.254]:
        m.box([x,-.37,.152],[.038,.56,.022],"183234","metal",scale=1.9)
        for h in range(5):
            m.ball([x,-.136-.081*h,.161],[.007,.007,.005],"81523a","metal",8)
    for x in [-.448,.295]:
        m.box([x,-.035,.05],[.041,.077,.268],"573728","metal",scale=2)
        for h in [-.019,-.05]:
            m.ball([x,h,.184],.005,"c79b5c","metal",8)

def buoy(m):
    # Four canvas straps, a braided safety line, suspended on the starboard side.
    ctr=A([.413,-.343,.235])
    def arc(a):
        return A([sin(a),cos(a),0])
    def loop(a,b,n,r,w,c,tex):
        pts=[]
        shades=[]
        for th in np.linspace(a,b,n):
            row=[]
            for u in np.arange(10)*pi/5:
                row.append(ctr+arc(th)*(r+w*cos(u))+Z*w*sin(u))
                shades.append(col(c)*(.812+.18*sin(u)+.14*cos(u)*cos(th)-.19*max(0,-cos(u))))
            pts.append(row)
        m.rings(A(pts),A(shades),tex,.22,tile=(.56,2 if n>20 else .23))
    loop(0,2*pi,37,.211,.065,"dc5124","metal")
    for j in range(4):
        a=j*pi/2+.29
        loop(a-.162,a+.162,5,.211,.068,"e4ce9b","cloth")
        for b in [a-.148,a+.143]:
            loop(b-.009,b+.009,2,.211,.069,"a08363","cloth")
        pts=[ctr+arc(a+q*pi*.5)*(.268+.074*sin(pi*q))-.053*Y*sin(pi*q)+Z*.046 for q in np.linspace(0,1,11)]
        m.tube(pts,.009,"b09260","rope",7,.38,tile=(1,4.5))
        with m.at(pts[0],rz(-a)):
            m.box(O,[.041,.029,.028],"b39f71","cloth",scale=4)
    # leather back straps over the rail
    for x in [.307,.495]:
        m.box([x,-.102,.194],[.039,.214,.014],"59311d","elm",scale=2)
        m.box([x,.005,.09],[.039,.01,.222],"65422b","metal")
        m.ball([x,-.033,.203],.0073,"b4874d","metal",7)

def wheelhouse(m):
    # Receding planks and corner post
    with m.at([-.407,0,-.70],ry(25)):
        for i in range(12):
            y=-.29+i*.145
            m.box([-.62,y,-.05],[1.22,.14,.12],"d3ac78","elm",scale=1.2,ofs=(.15*i,.13*i))
        m.box(O+[0,.53,0],[.088,2,.119],"41281e","elm",scale=1.22)
        m.box([.029,.53,.051],[.021,2,.023],"956438","elm",scale=1.1)
        m.box([-.28,1.145,.064],[1.31,.12,.44],"4c2c21","elm",scale=1.58)
        m.box([-.28,1.091,.079],[1.32,.021,.454],"785038","elm",scale=1.18)
        m.box([-.227,.544,.013],[.29,.656,.018],"573123","elm")
        m.box([-.225,.55,.026],[.25,.611,.01],"d07a38","metal")
        for y in [.353,.596,.801]:
            m.box([-.23,y,.043],[.278,.016,.022],"5b3824","elm")
        for y in [.214,.948]:
            m.box([0,y,.003],[.1,.066,.135],"3f3532","metal",scale=3)
            m.ball([0,y,.073],.011,"977240","metal",8)
    with m.at([-.315,.72,-.457]):
        m.tube([[0,.163,0],[0,.376,0]],.009,"34221a","metal")
        lamp(m)
    # dark standing rigging
    m.tube([[-.288,.182,-.85],[-.113,1.65,-1.25]],.009,"453128","rope",8,tile=(1,9))

def lamp(m):
    brass="563421"
    dark="321e18"
    def brasswork(profile,c):
        m.lathe(O,profile,c,"metal",10,.21)
    brasswork([(-.157,.001),(-.151,.04),(-.129,.066),(-.118,.082),(-.092,.083),(-.087,.066),(-.087,.002)],brass)
    brasswork([(-.128,.084),(-.121,.086),(-.115,.083)],dark)
    brasswork([(.091,.001),(.092,.092),(.101,.092),(.132,.047),(.158,.042),(.166,.02),(.17,.001)],brass)
    brasswork([(.096,.092),(.102,.094),(.105,.084)],dark)
    m.lathe(O,[(-.096,.063),(-.053,.069),(.065,.066),(.098,.058)],[1.46,1.26,1.15],"lamp",10,.56,-1,tile=(3,1))
    for j in range(6):
        p=ry(60*j+30)@Z
        m.tube([k*p+h*Y for k,h in [(.068,-.114),(.077,-.079),(.077,.053),(.063,.105)]],.0048,dark,"metal",6)
    for y in [-.046,.041]:
        m.tube([ry(j*30)@Z*.076+Y*y for j in range(13)],.0035,brass,"metal",6,ref=Y)

def move(m,t):
    for j in range(2):
        u=t-.69*j
        phase=u*(8.1+j*.7)+.6
        z=-24.-j*6-1.4*u
        x=9.-3.08*u+.36*j
        y=4.08+.72*sin(.79*u)+1.95*j-.12*cos(phase)
        beat=sin(phase)*(.91-.84*ease((u-1.55)/.81)+.62*ease((u-3.2)/.43))
        with m.at([x,y,z],ry(36-8*u)@rz(13*sin(1.97*u)+5)):
            gull(m,beat,j)
    with m.at([0,.132*sin(t*1.85),-44],rz(1.35*sin(t*1.37-.5))):
        m.quad([[-37,-14,0],[16,-14,0],[16,20,0],[-37,20,0]],"ffffff","port",spec=-2)

def gull(m,beat,j):
    c="473948" if j==0 else "645362"
    m.tube([[0,.034,-.244],[0,0,-.1],[0,0,.071],[0,.037,.179],[0,.04,.226]],[.008,.056,.062,.036,.012],c,"grain",5,.12,-1,ref=X)
    for sign in (-1,1):
        a=rz(sign*(22+beat*38))
        b=rz(sign*(-13+beat*57))
        elbow=a@[sign*.317,0,.055]
        tip=elbow+b@[sign*.355,0,-.147]
        m.quad([[0,0,.086],elbow+.071*Z,elbow-.074*Z,[0,0,-.105]],c,"flat",spec=-1)
        m.quad([elbow-.074*Z,elbow+.071*Z,tip,mix(tip,elbow,.31)-Z*.048],c,"flat",spec=-1)
        m.quad([elbow-.011*Y,elbow+.025*Y,tip,mix(elbow,tip,.62)-Y*.018],c,"flat",spec=-1)
        m.quad([[0,0,0],elbow+.025*Y,elbow-.012*Y,[0,-.033,0]],c,"flat",spec=-1)

