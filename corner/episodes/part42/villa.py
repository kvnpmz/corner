"""A loggia, the garden court and the drive."""
import numpy as np
from model import O, Mesh, ry, rz
from math import sin, cos, pi, tau


def arcade(m, count, exterior):
    for i in range(count):
        with m.at([(i-(count-1)/2)*2.8,0,0]):
            m.box([0,2.92,-.33],[2.81,5.9,.34],"b68066","plaster",spec=31)
            if exterior:
                m.box([0,1.92,-.135],[2.18,3.75,.074],"e48053","grain",spec=36)
            else:
                m.box([0,1.92,-.135],[2.18,3.75,.074],"213861","grain",spec=35)
                town(m,i)
            for x in (-1.08,-.54,0,.54,1.08):
                m.box([x,1.84,-.075],[.037,3.68,.05],"cb9253","metal",spec=31)
            for y in (.24,1.5,2.85,3.5):
                m.box([0,y,-.064],[2.18,.05,.045],"c79359","metal",spec=31)
            m.lathe([-1.4,0,.28],[(0,.24),(.28,.24),(.35,.18),(.41,.125),(2.37,.112),
                (2.41,.157),(2.62,.21),(2.73,.21)],"efc999","plaster",12,.46,31)
            for j in range(17):
                a = (j+.5)*pi/17
                m.box([1.4*cos(a),2.67+1.40*sin(a),.265],[.257,.28,.32],
                      "edc9a9" if j%2 else "dcb899","plaster",spec=31,rot=rz(a*180/pi-90))
            for y in (2.55,2.62):
                m.lathe([-1.4,0,.28],[(y,.22),(y+.03,.22)],"cc9342","metal",12,.4,33)
            m.box([0,4.4,.17],[2.8,.175,.6],"d8ab86","plaster",spec=31)
            for x in (-1.16,1.16):
                m.lathe([x,0,.0],[(0,.237),(.74,.19),(1.38,.109),(2.78,.241),(3.89,.319)],
                        "a41937","cloth",9,.36,31)
            m.ball([-1.4,2.19,.494],[.065,.146,.075],"ffcb71","grain",7,spec=34)


def lights(m,z,y):
    def drop(x):
        return [x,y+.8*(x/6)**2,z]
    m.tube([drop(x) for x in range(-7,8)],.009,"271928","metal",4,spec=31)
    for x in np.arange(-6.72,6.9,.48):
        p = drop(x)
        m.tube([p,[x,p[1]-.07,z]],.019,"6a4021","metal",5,spec=33)
        m.ball([x,p[1]-.099,z],[.036,.057,.036],"ffcf74","grain",6,spec=34)


def make(drive):
    m = Mesh()
    rng = np.random.default_rng(42)
    if drive:
        m.box([0,-.06,0],[17,.12,19],"6c5c67","plaster",spec=30)
    else:
        for i in range(-22,23):
            for j in range(-4,5):
                x,z = i*.274, (j+.5*(i%2))*1.56
                m.quad([[x,0,z],[x+.272,0,z],[x+.272,0,z-1.558],[x,0,z-1.558]],
                       rng.choice(["a2613d","a15330","b9764a","b36847"]),"elm",(.6,3),spec=30)
    for a in (0,90,-90,180):
        with m.at(O,ry(a)):
            with m.at([0,0,-(7.45 if drive else 5.68)]):
                arcade(m, 5 if drive else 4, drive and a==0)
                if drive and a==0:
                    balcony(m)
    for i in (-1,0,1):
        lights(m, i*3.15, 2.93 + .12*i)
    if drive:
        for i,x in enumerate((-3.35,-1.05,1.05,3.35)):
            planter(m,[x,0,-5.96],14+i,1.08)
        for s in (-1,1):
            m.box([s*1.84,.005,-4.97],[.049,.01,4.9],"dca558","cloth",spec=33)
        m.box([0,.001,-4.97],[3.66,.009,4.9],"81152c","cloth",spec=30)
        for x in (-2.8,0,2.8):
            chandelier(m,[x,2.85,-6.2])
    else:
        for i,(x,z) in enumerate(((-4.17,-4.14),(.32,-4.61),(4.08,-.85),(-4.7,.38),(3.7,-3.87),(-1.9,-4.45))):
            planter(m,[x,0,z],42+i,1.06+.13*(i%3))
        for x,z in ((-3.66,-2.79),(.02,-3.6),(3.47,-2.6),(3.2,1.78),(-3.2,1.12)):
            chandelier(m,[x,2.72,z])
    return m

def chandelier(m, p):
    """Three concentric hoops of pendants, with a tear of warm glass at the foot."""
    with m.at(p):
        for r,n,h in ((.54,15,.23),(.36,11,.075),(.19,7,-.075)):
            m.lathe(O,[(h,r),(h+.032,r),(h+.042,r-.012)],"f2bb5f","metal",24,.5,33)
            for j in range(n):
                with m.at(O,ry(360*j/n)):
                    m.tube([[0,.65,0],[r,h+.04,0]],.006,"e1a851","metal",5,.46,33)
                    m.ball([r,h-.076,0],[.024,.084,.025],"ffdc91","grain",6,spec=34)
                    if j%2:
                        m.ball([r,h+.092,0],[.023,.055,.023],"ffedba","grain",6,spec=34)
        m.tube([[0,-.127,0],[0,2.25,0]],.016,"af7826","metal",6,spec=33)
        m.ball([0,-.19,0],[.052,.1,.052],"ffc973","grain",8,spec=34)


def planter(m, p, seed, scale):
    """Cast urn with sprays of fan palm, salvia and bougainvillea."""
    rng = np.random.default_rng(seed)
    with m.at(p, np.eye(3)*scale):
        m.lathe(O,[(0,.18),(.055,.181),(.14,.093),(.197,.098),(.30,.213),(.44,.256),
            (.52,.233),(.534,.275),(.573,.272),(.574,0)],"ab5d47","plaster",12,.44,33)
        for h,r in ((.052,.183),(.28,.211),(.51,.248),(.56,.28)):
            m.lathe(O,[(h,r),(h+.015,r)],"d99c4d","metal",12,.46,33)
        for i in range(17):
            with m.at([0,.515,0],ry(i*137.5)):
                reach = rng.uniform(.29,.67)
                height = rng.uniform(.64,1.32) * (1.65-1.6*reach)
                pts = [[0,0,0],[0,height*.57,reach*.29],[0,height*.96,reach*.74],[0,height,reach]]
                for s,c in ((-1,"194d42"),(1,"367653")):
                    edge = [[.021*s,0,0],[.083*s,height*.56,reach*.32],[.064*s,height*.91,reach*.74],[0,height-.03,reach]]
                    for k in range(3):
                        m.quad([pts[k],pts[k+1],edge[k+1],edge[k]],c,"elm",spec=33)
        for j in range(23):
            x,z = rng.normal(size=2)*.17
            y = rng.uniform(.58,.94)
            m.ball([x,y,z],[.075,.06,.063],rng.choice(["d73f55","922848","fb9574","a22149"]),"cloth",5,spec=33)


def balcony(m):
    # A second storey in the first tilt up. The balusters silhouette against lit French windows.
    m.box([0,4.74,.37],[14.15,.22,1.10],"d7a472","plaster",spec=31)
    m.box([0,5.5,.83],[14,.095,.12],"e8b684","plaster",spec=33)
    for x in np.arange(-6.93,7,.23):
        m.lathe([x,4.805,.848],[(0,.07),(.089,.056),(.19,.075),(.48,.03),(.62,.068),(.68,.068)],
                "ffce9c","plaster",6,.4,31)
    m.box([0,6.65,-.4],[14.18,3,.43],"d98b61","plaster",spec=31)
    for x in np.arange(-5.6,6,2.8):
        for dx in (-.43,0,.43):
            m.box([x+dx,6.13,-.12],[.397,1.886,.046],"ed9967","grain",spec=36)
        m.box([x,6.02,-.08],[1.34,.04,.06],"552536","elm",spec=33)
        m.box([x,7.17,.1],[1.73,.132,.61],"eec190","plaster",spec=33)


def town(m, x):
    """A night skyline visible through one pane."""
    rng = np.random.default_rng(round(211+x*10))
    for j in range(-3,4):
        y = rng.uniform(1.06,2.43)
        m.box([j*.315,y/2,-.087],[.319,y,.017],"141938","grain",spec=35)
        for k in range(6):
            if rng.random()>.25:
                m.box([j*.315+.073*(-1)**k,y-.091-k*.186,-.073],[.047,.079,.018],
                      rng.choice(["d68f60","dbb783","fed686","7080a8"]),"grain",spec=37)
