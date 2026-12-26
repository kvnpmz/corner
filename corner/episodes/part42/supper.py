"""A pair of hotel china side plates. A little cocktail sauce, citrus and prawns."""
from model import O, ry, rx


def prawn(m):
    # Back of the C is banded vermilion. Separate tail fans break the silhouette.
    arc = [[-.009,.004,.013],[-.019,.005,.002],[-.018,.007,-.012],[-.006,.010,-.020],
           [.008,.014,-.017],[.017,.02,-.006],[.018,.023,.007]]
    m.tube(arc, [.014,.016,.015,.014,.011,.009,.006],"ff6942","grain",8,.55,32)
    m.tube([[x,y+.006,z] for x,y,z in arc],[.010,.012,.011,.010,.008,.006,.003],"ffbd8b","grain",7,.53,32)
    for i in (1,2,3,4):
        x,y,z = arc[i]
        m.ball([x,y+.012,z],[.005,.004,.005],"ef4d29","grain",5,spec=32)
    for a in (-1,1):
        m.tube([arc[-1],[.019+a*.004,.031,.014],[.02+a*.01,.038,.023]],
               [.004,.007,.0015],"f54d28","grain",6,.4,32)


def plated(m):
    m.lathe(O,[(0,0),(0,.067),(.007,.069),(.018,.107),(.025,.118),(.033,.119),
               (.033,.098),(.019,.079),(.014,0)],"fff6df","grain",24,.68,32)
    m.lathe(O,[(.027,.1193),(.031,.1196),(.034,.116),(.034,.11)],"d89b3e","metal",24,.42,32)
    m.lathe(O,[(.013,.031),(.046,.035),(.046,.03),(.043,.03)],"fcdfb3","grain",14,.55,32)
    m.ball([0,.043,0],[.031,.006,.031],"a62619","grain",10,spec=32)
    for i in range(6):
        with m.at(O,ry(60*i + 18)):
            with m.at([0,.032,.068],ry(15*i-21) @ rx(14)):
                prawn(m)
    for a in (-25,12):
        with m.at([-.045,.041,.027],ry(a)):
            m.ball([-.01,.004,0],[.033,.01,.015],"67943a","grain",7,spec=32)
    m.ball([-.041,.057,.02],[.014,.016,.031],"ffdd4e","grain",7,spec=32)


def table(m):
    with m.at([0,.06,-.131]):
        m.lathe(O,[(-.059,.235),(-.02,.222),(.05,.102),(.1,.048),(.81,.031),(.83,.226)],
                "b77338","metal",18,.44,33)
        m.lathe(O,[(.83,.35),(.85,.35),(.87,.353),(.87,0)],"45212b","elm",24,.4,33)
        m.lathe(O,[(.61,.38),(.85,.357),(.876,.342),(.88,0)],"872645","cloth",28,.47,33)
        m.lathe(O,[(.622,.383),(.633,.382)],"fadd89","cloth",28,.36,33)


from functools import lru_cache
from model import Mesh


@lru_cache(None)
def porcelain():
    m = Mesh()
    plated(m)
    return m.pack()


def dish(m, f):
    for tex, src in porcelain().items():
        v = src.copy()
        v[:,:3] = src[:,:3] @ m.rot.T + m.pos
        v[:,3:6] = src[:,3:6] @ m.rot.T
        m.batches[tex].append(v)
