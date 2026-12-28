"""Via del Porto after dinner. Black saloons and the last warm windows."""
import numpy as np
from model import Mesh,ry,rz,rx

def saloon(m):
    dark="191724"
    m.box([0,.018,0],[2,.025,4.37],"19182a","plaster")
    m.lathe([0,0,0],[(.198,.818,2.10),(.37,.945,2.26),(.716,.944,2.21),(.868,.866,2.12),(.914,.825,1.5),(.923,.1)],dark,"metal",20,power=.23)
    m.lathe([0,0,0],[(.848,.845,1.419), (1.371,.757,.903,0,-.125)],"31314c","metal",20,power=.27)
    m.lathe([0,0,-.125],[(1.351,.765,.922),(1.41,.741,.909),(1.462,.565,.714),(1.466,0)],dark,"metal",20,power=.26)
    for s in (-1,1):
        for z in (-1.44,1.42):
            for x,r,color in [(.962,.323,"110f18"),(.973,.199,"837570"),(.983,.135,"413b49")]:
                m.tube([[.799*s,.324,z],[x*s,.324,z]],r,color,"metal",13)
        m.box([.642*s,.651,-2.206],[.404,.153,.052],"760d29","grain")
        m.box([.661*s,.668,-2.237],[.259,.037,.008],"ba3433","grain")
        m.box([0,.346,s*2.24],[1.844,.09,.09],"766859","metal")
        m.box([.829*s,1.097,-.08],[.036,.543,.067],dark,"metal",rot=rz(8*s))
        m.box([.948*s,.626,0],[.013,.035,3.706],"957d6d","metal")
        for z in [.237,-.856]:
            m.box([.944*s,.783,z],[.036,.05,.161],"d2bba3","metal")
        for z,l in [(-1.184,29),(1.097,-45)]:
            m.tube([[.757*s,1.364,z+.25*np.sign(l)],[.822*s,.867,z-.241*np.sign(l)]],.045,dark,"metal")
        m.box([.927*s,.968,.922],[.19,.096,.137],dark,"metal")
    m.box([0,.52,-2.26],[.478,.117,.012],"d3bc90","metal")
    for j in range(9):
        m.box([-.16+j*.04,.52,-2.271],[.019,.076,.008],"26202c","metal")

def street():
    m=Mesh()
    rng=np.random.default_rng(54)
    m.box([0,-.056,14],[25,.105,50],"685d69","plaster",.47)
    for j in range(-24,120):
        m.box([0,-.004,.25*j],[9,.009,.235],rng.choice(["786b75","706576","6a6573","736573"]),"plaster",1)
    for s in [-1,1]:
        for z in (0,5.9,12.2,18.4):
            with m.at([s*2.92,0,z+.16*s],ry(-2*s)):saloon(m)
        m.box([5.37*s,.055,12],[2.4,.122,50],"967b72","plaster")
        for j,z in enumerate(range(-9,36,6)):
            with m.at([6.02*s,0,z],ry(-90*s)):
                h=rng.uniform(9.2,13.5)
                m.box([0,h*.5,-.81],[6,h,1.6],rng.choice(["bf624b","a06955","bd9160","bd5a41","95706b"]),"plaster",.48)
                m.box([0,1.45,0],[5.995,2.9,.07],"804735","elm")
                for y in [2.88,3.03,5.9,h]:
                    m.box([0,y,.093],[6,.115,.19],"bd8356","plaster")
                for x in (-1.88,0,1.88):
                    for y in np.arange(1.38,h-.92,2.86):
                        m.box([x,y,.093],[1.31,1.98,.17],"4e2631","elm")
                        lit=rng.random()>.55
                        m.box([x,y,.186],[1.067,1.74,.024],rng.choice(["ffbc63","ff8051","ed9352"]) if lit else "343357","grain",spec=-1)
                        m.box([x,y,.21],[.047,1.8,.048],"411a24","elm")
                        m.box([x,y+.24,.21],[1.105,.049,.048],"461c2a","elm")
                        m.box([x,y-.96,.19],[1.51,.136,.31],"ca855a","plaster")
                        if 3<y<6:
                            m.box([x,y-.942,.45],[1.508,.138,.735],"a56852","plaster")
                            for a in range(-4,5):
                                m.box([x+.177*a,y-.471,.795],[.022,.81,.022],"211d26","metal")
                            m.box([x,y-.08,.795],[1.51,.048,.048],"281c24","metal")
                for i in range(-7,8):
                    m.box([i*.34,2.492,.681],[.342,.093,1.16],"cc2832" if i%2 else "edc981","cloth",rot=rx(19))
                m.tube([[2.841,0,.2],[2.841,2.94,.2],[2.841,2.94,1.45]],.044,"271e2a","metal")
                m.lathe([2.84,2.76,1.45],[(0,.245),(.065,.256),(.16,.066)],"361f22","metal")
                m.ball([2.84,2.738,1.45],[.149,.139,.149],"ffce70","flat",spec=-1)
    for z in [15,24]:
        m.tube([[-6,5.27,z],[0,4.12,z],[6,5.27,z]],.023,"231c2c","metal")
        for x in range(-5,6):
            m.ball([x,4.039+.192*abs(x),z],.064,"ffbb77","grain",spec=-1)
    return m
