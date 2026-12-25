"""A post scooter. Both wheels start planted. One goes soft before the machine falls."""
import numpy as np
from model import Mesh, A, X, Y, Z, rx, ry, rz, norm
from motion import ease, pulse
from directions import when
from riders import FRONT, TARGET

GOLD, LEMON, PETROL, TIRE = "eba13c", "ffd67b", "12616a", "22212d"
R = .245
AXLE = .56
ORIGIN = FRONT - AXLE*Z - R*Y


def wheel(m, z, loss):
    # Axle runs across X. Keep the painted rim round as the sidewalls buckle.
    with m.at([0,R,z],rz(-90)):
        for radius,width,c in [(.174,.091,"59515a"),(.156,.098,"c8b49a"),(.136,.101,PETROL),(.062,.127,"f5d59a")]:
            m.lathe([0,-width/2,0],[(0,0),(0,radius*.94),(.006,radius),(width-.006,radius),
                                   (width,radius*.94),(width,0)],c,"metal",24,spec=57)
        for a in range(0,360,60):
            m.ball([.066+.036*np.cos(np.radians(a)),0,.036*np.sin(np.radians(a))],.012,"534651",sides=6,spec=57)
    for side in (-1,1):
        for a in np.arange(0,360,60):
            spoke=rx(a)
            m.tube([spoke@[side*.053,.048,0]+A([0,R,z]),spoke@[side*.054,.132,0]+A([0,R,z])],
                   [.013,.021],"dbbc86","metal",6,spec=57)
    a = np.linspace(0, 2*np.pi, 41)
    bands = [(-.033,.159),(-.054,.182),(-.057,.193),(-.056,.207),(-.046,.226),
             (-.027,.242),(0,.245),(.027,.242),(.046,.226),(.056,.207),(.057,.193),(.054,.182),(.033,.159)]
    rings = []
    for x,r in bands:
        h = R+r*np.cos(a)
        press = np.maximum(0., loss+.064-h)/.064
        s = x * (1+.42*np.minimum(1,press))
        rings.append(np.stack([s,np.maximum(h,loss),z+r*np.sin(a)],1))
    for i,(u,v) in enumerate(zip(rings,rings[1:])):
        c = "eed3a3" if i in (2,9) else ("34313a" if i in (4,5,6,7) else TIRE)
        m.rings(A([u,v]),c,"grain",soft=.6,spec=42,tile=(6,.8))
    # Valve and hub cap
    m.tube([[-.082,R,z],[-.087,R,z]],.042,"675346","metal",spec=48)
    m.tube([[-.088,R,z],[-.09,R,z]],.024,"ebc486","metal",6,spec=48)


def body(m):
    # Step-through deck, pressed mudguards, broad enclosed engine and saddle.
    m.box([0,.278,-.006],[.39,.065,.75],GOLD,"metal",spec=56)
    m.box([0,.316,-.016],[.36,.018,.67],TIRE,"cloth",spec=56)
    for x in [-.18,.18]:
        m.tube([[x,.283,-.31],[x,.283,.32],[x,.445,.357]],.013,LEMON,"metal",spec=48)
    m.ball([0,.515,-.45],[.236,.225,.442],GOLD,"metal",sides=14,spec=56)
    for s in (-1,1):
        m.ball([s*.14,.497,-.511],[.125,.17,.353],GOLD,"metal",sides=12,spec=56)
        for a in range(3):
            m.box([s*.257,.45+a*.035,-.5],[.013,.012,.201],"a56724","metal",spec=57)
    m.lathe([0,.642,-.376],[(0,.16,.28),(.067,.165,.292),(.09,.156,.281),(.105,0,0)],"43242b","cloth",16,power=.62,spec=56)
    m.lathe([0,.685,-.376],[(0,.168,.297),(.012,.168,.297)],LEMON,"metal",16,power=.62,spec=57)
    m.tube([[0,.285,.309],[0,.807,.414],[0,1.005,.311]],.071,GOLD,"metal",spec=56)
    m.lathe([0,.299,.313],[(0,.18,.05),(.14,.21,.053,.0,.02),(.423,.226,.067,.0,.045),
                             (.545,.165,.052,0,.046),(.578,.0,.0,0,.045)],GOLD,"metal",14,power=.66,spec=56)
    for s in (-1,1):
        m.tube([[s*.086,.245,.56],[s*.09,.52,.446],[s*.09,.703,.386]], [.026,.031,.034],"b1a592","metal",spec=48)
        m.tube([[s*.098,.245,.56],[s*.098,.415,.493]],.036,PETROL,"metal",spec=56)
        m.tube([[s*.216,.535,.371],[s*.219,.718,.388],[s*.164,.832,.364]],.009,LEMON,spec=48)
    # Front wheel arch
    path=[[0,R+.295*np.cos(a),.56+.295*np.sin(a)] for a in np.linspace(-1.18,1.05,19)]
    for dx in (-.076,.076):
        m.tube([p+dx*X for p in path],.013,GOLD,"metal",spec=56)
    m.rings(A([[p-.078*X, p+.031*Y, p+.078*X] for p in map(A,path)]), GOLD,"metal",spec=56)
    m.tube([[-.352,1.016,.265],[0,1.024,.333],[.352,1.016,.265]],.017,"bcb7a8","metal",spec=48)
    for s in (-1,1):
        m.tube([[s*.232,1.018,.286],[s*.352,1.016,.265]],.025,TIRE,spec=56)
        m.tube([[s*.19,1,.303],[s*.238,1.17,.338],[s*.276,1.214,.338]],.009,"ded4bd","metal",spec=48)
        m.ball([s*.276,1.214,.338],[.063,.059,.022],"474251","metal",spec=48)
    m.ball([0,1.02,.355],[.118,.107,.139],GOLD,"metal",spec=56)
    m.tube([[0,1.02,.446],[0,1.02,.488]],.099,"c4ac84","metal",16,spec=48)
    m.tube([[0,1.02,.489],[0,1.02,.496]],.083,"fff2c0","grain",16,spec=52)
    # Insulated courier case and cream envelope on both sides.
    m.box([0,.646,-.804],[.412,.046,.455],"624034",spec=57)
    m.box([0,.87,-.846],[.478,.41,.398],PETROL,"cloth",3,56)
    m.box([0,1.052,-.846],[.499,.071,.417],"16454c","cloth",4,56)
    for s in [-1,1]:
        with m.at([s*.242,.855,-.847],ry(s*90)):
            m.box([0,0,0],[.25,.152,.006],"ffefd3",spec=57)
            m.tube([[-.122,.068,.007],[0,-.018,.007],[.122,.068,.007]],.009,PETROL,spec=57)
            for d in [-1,1]:
                m.box([d*.161,.02,.002],[.022,.41,.012],"c39154",spec=57)
                m.box([d*.161,.124,.01],[.031,.05,.012],"f7d399","metal",spec=48)


def tilt(t):
    return (7*ease(t,21,29) + 20*ease(t,27,38) + 44*ease(t,36,48)
            - 5*pulse(t,51,1.7) - 1.7*pulse(t,56,1.45))


def machine(m, f):
    t = f - when("moment.report")
    loss = .078*ease(t,5,21)
    turn = rz(tilt(t)) @ rx(np.degrees(np.arcsin(loss/(2*AXLE))))
    pivot = A([0.,0.,-AXLE])
    # Set the lowest point of the fork, bars or rubber on the street as the frame rolls over.
    model = Mesh()
    body(model)
    wheel(model, AXLE, loss)
    wheel(model, -AXLE, 0)
    packed = model.pack()
    low = min(((v[:,:3]-pivot) @ turn[1]).min() for v in packed.values())
    for name, v in packed.items():
        v[:,:3] = (v[:,:3]-pivot) @ turn.T + ORIGIN + pivot - Y*low
        v[:,3:6] = v[:,3:6] @ turn.T
        m.batches[name].append(v)
    if 4 <= t < 14:
        u = (t-4)/10
        for j in range(7):
            d = A([-.45-.3*(j%3),.6-j*.17,.52*np.cos(j*6.8)])
            p = TARGET + d*(.04+.21*u) - Y*.092*u*u
            m.tube([p,p+d*(1-u)*.033],.005*(1-u),"fee1a6" if j%3==0 else "423848",spec=57)
