"""A silent Marv for the hotel, sharing his interview face, hands and earpiece."""
import numpy as np
from ensemble import marv, shirts, hands
from model import rx, ry, rz
from ensemble.men import pose, build
from ensemble.marv import DESIGN


def paint(key):
    # All five textures belong to the principal, who is always cast in this film.
    return dict(eye="eyeM", bind=dict(portrait="paint", cloth="Mweave", skin="flesh", key="Mkey"))


def cast(key, materials):
    man = marv.cast("M", materials)
    shirts.fit("M", man)
    return man



IVORY = "fff2d3"
GOLD = "ebba53"
NAVY = "152448"


def cloth(m,key,p,material):
    """Substitute the fabric on the rigged jacket without touching the underlying pattern."""
    for i,verts in enumerate(m.batches[key+"front"]):
        a = verts.copy()
        a[:,6:9] = (a[:,:3]-p["S"]) @ p["C"]
        a[:,11] = -material
        m.batches[key+"front"][i] = a


def veil(m,p,mom=False):
    """Ivory forehead band, long falling pleats, a separate starched cape and chain."""
    with m.at(p["H"],p["R"]["head"]):
        # The opening comes back behind the ear. The wire must be visible.
        m.lathe([0,0,0],[(.039,.099,.115),(.058,.108,.123),(.117,.107,.129),
                 (.148,.075,.092),(.156,0,0)],IVORY,"rib",24,.68)
        m.lathe([0,0,0],[(.106,.119,.132),(.132,.123,.139),
                 (.16,.104,.121),(.176,.064,.083),(.184,0,0)],"161426","cloth",20,.47)
        rings=[]
        for y,w,d,open_ in [(.127,.121,.134,.09),(.104,.128,.137,.57),
                             (.045,.132,.133,.87),(-.024,.138,.125,1.38 if mom else 1.75),
                             (-.16,.158,.15,1.49 if mom else 1.77),(-.304,.21,.162,1.44)]:
            a=np.linspace(open_,2*np.pi-open_,34)
            r=1+.047*np.sin(13*a)
            rings.append(np.stack([w*r*np.sin(a), y+.009*np.cos(6*a),
                                   d*r*np.cos(a)-.017],axis=1))
        m.rings(np.array(rings),"211d32","cloth",.38)
    with m.at(p["S"],p["C"]):
        m.lathe([0,0,0],[(-.075,.257,.214,0,.012),(-.017,.216,.181,0,.014),
                (.03,.157,.145,0,.01),(.069,.119,.115),(.069,.076,.071)],IVORY,"cloth",20,.61)
        if not mom:
            m.tube([[-.107,.031,.105],[-.065,-.054,.206],[0,-.118,.203],
                    [.065,-.054,.206],[.107,.031,.105]],.0025,GOLD,"metal",6)
            m.box([0,-.158,.21],[.016,.102,.012],GOLD,"metal",4)
            m.box([0,-.14,.21],[.071,.015,.013],GOLD,"metal",4)


def sailor(m,p):
    with m.at(p["H"],p["R"]["head"] @ rz(-7)):
        m.lathe([0,0,0],[(.072,.115,.128),(.116,.15,.16),(.155,.139,.153),
                 (.195,.111,.123),(.212,.051,.067),(.213,0,0)],IVORY,"cloth",24,.67)
        m.lathe([0,0,0],[(.073,.118,.133),(.107,.145,.161)],NAVY,"rib",24,.44)
        m.lathe([0,0,0],[(.106,.145,.162),(.143,.168,.179),(.155,.168,.179),
                (.156,.15,.161)],"fffcf0","cloth",24,.47)
        with m.at([0,.112,.179],rx(-19)):
            m.ball([0,0,0],[.034,.035,.008],NAVY,"cloth",14,.6)
            m.box([0,-.003,.008],[.006,.039,.004],GOLD)
            m.box([0,.008,.009],[.029,.005,.004],GOLD)
            m.tube([[-.02,-.006,.009],[-.014,-.016,.009],[0,-.023,.009],
                    [.014,-.016,.009],[.02,-.006,.009]],.003,GOLD,"metal",6)
            m.ball([0,.019,.01],.006,GOLD,"metal")
    with m.at(p["S"],p["C"]):
        for s in (-1,1):
            m.tube([[s*.101,.041,-.009],[s*.153,.017,.097],[s*.1,-.055,.178],[0,-.16,.218]],
                   [.035,.037,.024,.014],NAVY,"cloth",7)
            for j in range(2):
                m.tube([[s*(.132+j*.01),.048,.09],[s*(.084+j*.01),-.039,.196],[s*.007,-.151,.228]],
                       .0034,IVORY,"rib",5)
            m.tube([[s*.103,.019,.092],[s*.055,-.073,.19],[0,-.155,.223],
                    [s*.051,-.238,.221]],[.012,.014,.025,.014],"ad2b2a","cloth",6)
        m.ball([0,-.153,.227],[.029,.027,.022],"d23b2c","cloth",9)


def cylinder(p):
    return p["S"]+p["C"]@[.131,-.29,.249]


def cradle(p):
    """Two different heights keep both thumbs out of the label."""
    a,C = cylinder(p),p["C"]
    arms = {}
    for side,s,y in (("L",1,.225),("R",-1,.096)):
        dest = a+C@[s*.076,y,.052]
        hand = hands.touching(side,dest,C@[s*.58,-1,-.42],C@[-s*.48,.13,.87],
                              C@[-s*.87,0,-.48],"lap","palm")
        hand["thumb"] = [-34,5,6]
        hand["curl"] *= 1.14
        arms[side] = hand
    previous = p.get("touch")

    def fit(side, vertices):
        if previous:
            previous(side, vertices)
        local = (vertices-a)@C
        faces = hands.hand_data(side)[1]
        local[:,[0,2]] = hands.wrap(local[:,[0,2]], faces, .073)
        vertices[:] = local@C.T+a

    p["touch"] = fit
    return hands.repose(p,arms)

def oxygen(m,p):
    a,C = cylinder(p),p["C"]
    with m.at(a,C):
        m.lathe([0,0,0],[(0,.056),(.015,.073),(.284,.073),(.321,.062),(.34,.029),(.341,0)],
                "138065","metal",16,.66)
        m.lathe([0,0,0],[(.268,.074),(.293,.074),(.325,.061),(.345,.026),(.35,0)],"e1ded1","metal",16)
        m.lathe([0,0,0],[(.344,.026),(.386,.026),(.391,.013),(.421,.011)],"bd863c","metal",10)
        m.lathe([0,0,0],[(.407,.044),(.427,.044),(.428,0)],"256b57","metal",10)
        m.box([0,.364,.025],[.036,.033,.079],GOLD,"metal",6)
        with m.at([0,.368,.051],rx(90)):
            for y,r,c in [(0,.042,"292632"),(.024,.037,IVORY)]:
                m.lathe([0,y,0],[(0,r),(.012,r),(.013,0)],c,"metal",16)
            m.box([.006,.038,-.008],[.005,.003,.032],"882925",rot=ry(-39))
        m.quad([[-.045,.136,.075],[.045,.136,.075],[.045,.212,.075],[-.045,.212,.075]],
               "ffffff","gas",spec=-31)
    H,head = p["H"],p["R"]["head"]
    for s in (-1,1):
        def local(x,y,z):
            return H+head@[x*s,y,z]
        m.tube([local(0,-.043,.117),local(.029,-.046,.103),local(.058,-.041,.083),
                local(.083,-.038,.032),local(.078,-.095,.048),local(.029,-.146,.106),
                local(0,-.153,.111)],.0031,"a8d3cd","metal",6)
        with m.at(H,head):
            m.tube([[s*.065,.065,.086],[s*.086,.053,.053],[s*.089,.01,.025]],
                   [.021,.028,.015],"e9e2d8","grain",7)
            m.tube([[s*.009,.015,.094],[s*.039,.022,.092],[s*.065,.013,.073]],
                   [.003,.007,.002],"d2c6b4","grain",7)
    m.tube([local(0,-.153,.111),a+C@[-.181,.228,.013],a+C@[-.169,.182,.034],
            a+C@[-.15,.161,.054],a+C@[-.132,.155,.064],a+C@[-.112,.166,.071],
            a+C@[-.101,.2,.063],a+C@[-.096,.29,.06],a+C@[-.081,.338,.044],
            a+C@[-.054,.361,.018],a+C@[0,.37,0]],.0048,
           "a4c9c3","metal",7)


def dress(m,man,p):
    man.dress(m,p)
    shirts.earpiece(m,p)
    import play
    shot = play.cut[p["frame"]]["id"]
    if shot=="tank":
        cloth(m,"M",p,37)
        for i,verts in enumerate(m.batches["locks"]):
            a=verts.copy()
            a[:,11]=-36
            m.batches["locks"][i]=a
        oxygen(m,p)
    elif shot=="navy":
        cloth(m,"M",p,38)
        sailor(m,p)
    else:
        cloth(m,"M",p,39)
        veil(m,p)
