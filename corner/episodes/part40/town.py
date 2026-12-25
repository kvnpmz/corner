"""The stone portico and the two sides of the courier's street."""
import numpy as np
from model import Mesh, A, X, Y, Z, ry, rz
from pink_coupe import fittings

LIME = "d9be99"
IRON = "28283b"
PAVING = "9c9596"


def block(m, x, y, z, w, h, d, c, tex="plaster", spec=-40):
    m.box([x,y,z],[w,h,d],c,tex,scale=.93,spec=spec)


def facade(m, number, c, hall=False):
    """House front, normal +Z. A fanlight, two rows of tall sashes, and folding shutters."""
    block(m,0,4.23,-.18,8.5,8.6,.35,c)
    for y,h in [(.3,.54),(3.26,.17),(6.16,.14),(8.5,.21)]:
        block(m,0,y,.058,8.5,h,.19,LIME)
    for x in (-4.01,4.01):
        for i in range(11):
            block(m,x,.15+i*.29,.045,.45,.274,.145,"ad9483")
    for y in (1.78,4.77,7.42):
        for x in (-2.68,0.,2.68):
            if y==1.78 and x==0:
                continue
            lit = int(number+5*y+x*2)%4 != 0 and not hall
            block(m,x,y,.041,1.28,1.98,.1,"534249")
            block(m,x,y,.096,1.12,1.8,.04,"ffce84" if lit else "394b64","cloth",-41 if lit else -40)
            for u in (-.59,0,.59):
                block(m,x+u,y,.139,.055,1.88,.065,LIME)
            for v in (-.93,.02,.51,.93):
                block(m,x,y+v,.139,1.2,.05,.065,LIME)
            block(m,x,y-.997,.17,1.5,.12,.37,"c5b49b")
            for s in (-1,1):
                block(m,x+s*.89,y,.102,.444,1.81,.1,"33585b","elm")
                for i in range(-4,5):
                    block(m,x+s*.89,y+i*.19,.159,.44,.037,.045,"254444")
            if y==4.77:
                block(m,x,y-1.03,.289,1.86,.122,.61,"95766c")
                for i in range(-6,7):
                    block(m,x+i*.136,y-.694,.564,.026,.68,.026,IRON)
                block(m,x,y-.34,.564,1.75,.05,.05,IRON)
    for j in range(3):
        block(m,0,.162+j*.104,.335-j*.115,2.21-j*.1,.105,.77-j*.23,LIME)
    block(m,0,1.581,.11,1.84,2.49,.18,IRON)
    for s in (-1,1):
        block(m,s*.413,1.418,.208,.807,2.0,.051,"1b454b","elm")
        for y in (1.004,1.885):
            block(m,s*.413,y,.256,.643,.777,.065,"316064","elm")
            block(m,s*.413,y,.293,.51,.612,.03,"20424a","elm")
        block(m,s*.986,1.532,.145,.197,2.795,.31,LIME)
        m.ball([s*.113,1.302,.29],.053,"dfb366","metal",spec=48)
    block(m,0,2.98,.21,2.408,.182,.417,LIME)
    block(m,0,2.61,.221,1.65,.338,.053,"ffe29f","cloth",-41)
    for x in np.arange(-.7,.8,.14):
        block(m,x,2.61,.257,.024,.34,.039,IRON)
    for x in (-1.335,1.335):
        m.tube([[x,2.51,0],[x,2.635,.346],[x,2.481,.37]],.031,IRON,"metal",spec=-40)
        m.lathe([x,2.14,.37],[(0,.08),(.324,.144)],"ffe1a3","grain",6,spec=-41)
        for y in [2.121,2.48]:
            m.lathe([x,y,.37],[(0,.175),(.071,.099),(.09,0)],IRON,"metal",6,spec=-40)
    # Bay trees in terracotta
    for x in (-1.62,1.62):
        m.lathe([x,.12,.512],[(0,.167),(.32,.23),(.33,.244),(.388,.244),(.39,0)],"9a4c3c","plaster",9,spec=-40)
        block(m,x,.771,.512,.041,.607,.041,"54382c")
        for k in range(6):
            m.ball([x+.144*np.cos(2*k),.964+.109*k,.512+.107*np.sin(2*k)],[.223,.265,.228],
                   ["45563b","677139","304e3d"][k%3],"grain",7,spec=-40)


def street(hall):
    m=Mesh()
    block(m,0,-.032,-2,32,.064,35,"736978" if not hall else "9a8780","metal",-42)
    for s in (-1,1):
        kerb = s*(4.64 if s>0 else 1.37)
        block(m,kerb+s,-.045,-1,2.,.313,26,PAVING,"plaster")
        for i in range(-13,13):
            block(m,kerb+s*.063,.065,i,.193,.13,.983,"d1bfb1")
        for j in range(-1,2):
            with m.at([kerb+s*1.91,0,j*8.5],ry(-90*s)):
                facade(m,j+2+s,["ad7e6a","bcb096","a5786b"][j+1],hall)
    for j in (-1,0,1):
        with m.at([j*8.5,0,-5.83 if hall else -11.66]):
            facade(m,17+j,"c4aa88" if hall else "c38c77",hall)
    if hall:
        # The ceremony is just through those doors. Brass stanchions and a runner.
        block(m,0,.006,-4.106,1.509,.012,2.13,"893749","cloth")
        for s in (-1,1):
            for z in (-4.91,-3.97,-3.03):
                m.lathe([s*.835,0,z],[(0,.12),(.04,.099),(.1,.018),(.86,.018),(.86,.0)],"c99540","metal",8,spec=48)
                m.ball([s*.835,.866,z],.051,"ffd489","metal",spec=48)
                if z < -3.1:
                    m.tube([[s*.835,.83-.2*np.sin(k*np.pi/8),z+.94*k/8] for k in range(9)],.025,"92213e","cloth",spec=-40)
            for x in (1.72,3.8):
                m.lathe([s*x,0,-4.63],[(0,.348),(.32,.348),(.39,.252),(3.66,.221),(3.82,.357),(3.97,.357)],LIME,"plaster",12,spec=-40)
                for k,c in enumerate(["293e69","ffeed0","ac2836"]):
                    block(m,s*x+(k-1)*.225,2.301,-4.241,.225,2.749,.021,c,"cloth")
        block(m,0,4.206,-4.903,9,.5,1.97,LIME)
    return m


def tickets(m, f, shot):
    n={"pink":0, "first":1, "more":5, "fan":12}.get(shot,12)
    for j in range(n):
        x = [-.33,-.17,-.46,-.056,.124,-.241,.215,.028,-.395,-.105,.161,-.27][j]
        a = np.radians([-8,13,-19,-8,15,-29,18,9,6,-17,-8,24][j])
        up = np.cos(a)*fittings.GLASS_UP + np.sin(a)*X
        fittings.ticket(m,fittings.glass(x,.027+(j%3)*.016,.005+j*.0016),up,
                        fittings.GLASS_OUT,.07+.067*np.sin(f*.35+j*4))
