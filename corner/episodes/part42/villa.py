"""A loggia, the garden court and the drive."""
import numpy as np
from model import O, Mesh, ry, rz
from math import sin, cos, pi, tau


def arcade(m, count):
    for i in range(count):
        with m.at([(i-(count-1)/2)*2.8,0,0]):
            m.box([0,2.92,-.33],[2.81,5.9,.34],"b68066","plaster",spec=31)
            m.box([0,1.92,-.135],[2.18,3.75,.074],"203258","grain",spec=35)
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
                arcade(m, 5 if drive else 4)
    for i in (-1,0,1):
        lights(m, i*3.15, 2.93 + .12*i)
    return m
