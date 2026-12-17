from roster import registry,guests
"""Individual heads built from the original rig topology, tailored bodies and clipped motion."""

from tailor import *
import paint, copy
from motion import ease, pulse, mix, keys

roles = {
    "W": ("G", [1.01, .94, .88], [.24, .26, .29], 1.60, [.74,.345,.115], .105, .004, .99), 
    "E": ("G", [1.14, 1.18, 1.15], [0.13, 0.14, 0.157], 1.61, [0.127, 0.207, 0.178], 0.12, -0.001, 1.08),
    "I": ("D", [1.04, 1.09, 1.1], [2.66, 2.51, 2.04], 1.54, [0.518, 0.139, 0.338], -0.18, -0.004, 0.96),
    "O": ("M", [0.69, 0.57, 0.506], [0.29, 0.33, 0.39], 1.636, [0.201, 0.143, 0.248], 0.17, 0.002, 1.01),
    "R": ("D", [0.79, 0.69, 0.623], [0.71, 0.68, 0.59], 1.49, [0.284, 0.5, 0.776], 0.04, 0.003, 0.94),
    "B": ("D", [0.91, 0.915, 0.918], [1.58, 1.18, 1.04], 1.548, [1.18, 1.165, 1.08], -0.12, 0.001, 0.96),
    "S": ("D", [0.76, 0.68, 0.64], [0.54, 0.61, 0.69], 1.505, [0.34, 0.39, 0.74], 0.095, -0.005, 1.02),
    "P": ("M", [0.89, 0.884, 0.878], [0.84, 0.77, 0.58], 1.624, [0.102, 0.093, 0.132], 0.148, -0.003, 1.015),
    "C": ("D", [0.68, 0.578, 0.51], [0.65, 0.56, 0.51], 1.551, [1.23, 0.209, 0.157], 0.043, 0.004, 0.965),
    "J": ("G", [0.86, 0.82, 0.8], [0.166, 0.187, 0.18], 1.656, [0.251, 0.316, 0.409], 0.068, 0.004, 0.99),
    "V": ("D", [1.045, 1.06, 1.02], [3.8, 3.93, 3.3], 1.47, [0.176, 0.52, 0.432], -0.13, 0.003, 1.045),
    "L": ("M", [0.75, 0.658, 0.56], [0.54, 0.53, 0.47], 1.524, [0.647, 0.507, 0.333], -0.065, 0.006, 1.068),
    "K": ("D", [0.95, 0.859, 0.771], [2.99, 1.81, 1.25], 1.595, [0.824, 0.364, 0.54], 0.09, -0.001, 0.974),
    "N": ("G", [1.32, 1.4, 1.45], [0.33, 0.285, 0.216], 1.585, [0.352, 0.164, 0.121], -0.055, -0.005, 1.013),
    "A": ("M", [1.05, 1.025, 1.09], [1.86, 1.93, 2.34], 1.515, [0.139, 0.181, 0.252], 0.09, -0.002, 0.96),
    "F": ("D", [0.82, 0.758, 0.74], [0.87, 0.96, 0.94], 1.503, [0.966, 0.58, 0.16], -0.055, 0.001, 1.036),
}
roles={k:v for k,v in roles.items() if k in "ICRFVSKW"}
heights = dict(M=1.568, G=1.59, D=1.513)
for k, (src, _, _, h, c, *_) in roles.items():
    heights[k] = h
    cloth[k] = A(c)
cloth["D"] = A([0.066, 0.556, 0.521])
women = "DBSCVKFIRY"
paint.IRIS["W"]=(112,91,55)


def readtex(k):
    t = textures[k]
    return np.frombuffer(t.read(), np.uint8).reshape(*t.size[::-1], 4)[:, :, :3].astype(float)


originals={}
for key in guests:heights[key]=registry.lookup(key).height
def loadcast():
    actors = {w: Actor(w) for w in "MGD"}
    skin["G"] = actors["G"].skin
    for k, (base, tint, dye, h, c, jaw, nose, scale) in roles.items():
        obj = copy.copy(actors[base])
        obj.role = k
        obj.r = copy.copy(obj.r)
        obj.r.geo = obj.r.geo.copy()
        obj.skin = obj.skin * tint
        skin[k] = obj.skin
        obj.lip = obj.lip * (A(tint) ** 0.83) * ([0.85, 0.82, 0.81] if k in "PJ" else 1)
        geo = obj.r.geo[0]
        p = geo[0].copy()
        x, y, z = p.T
        u = x - 0.006
        x += u * jaw * bell((y - 0.723) / 0.041) * smooth((abs(u) - 0.018) / 0.031)
        z += nose * bell((y - 0.781) / 0.018) * bell(u / 0.013) * smooth((z - 0.093) / 0.045)
        y -= jaw * 0.042 * bell((y - 0.697) / 0.027)
        z += 0.005 * bell((y - 0.708) / 0.022) * bell(u / 0.031) * smooth((z - 0.094) / 0.035)
        obj.r.geo[0] = (p, *geo[1:])
        face = readtex(base + "0") * tint
        if k in "BJCPK":
            dx = {"B": 0.0019, "J": -0.0012, "P": 0.0011, "C": -0.0015, "K": 0.0014}[k]
            x += np.sign(u) * dx * bell((y - 0.815) / 0.026) * smooth((abs(u) - 0.009) / 0.011)
            x += u * (scale - 1) * bell((y - 0.778) / 0.034)
            for m, sign in [(2, 1), (3, -1)]:
                pp, *attrs = obj.r.geo[m]
                obj.r.geo[m] = (pp + [sign * dx, 0.0, 0.0], *attrs)
            if k == "C":
                obj.lip = A([0.81, 0.103, 0.084])
            if k == "B":
                obj.lip = A([0.76, 0.231, 0.205])
        if k in "PJL":
            atlas = face.transpose(1, 0, 2)[:, ::-1]
            Y, X = np.mgrid[:1024, :1024]
            r = abs(X - 495)
            line = 948 - 0.0073 * r * r + 4 * np.sin(0.093 * r)
            beard = smooth((Y - line + 6) / 13) + 0.65 * bell((Y - 916 - 0.32 * r) / 5) * smooth(
                (32 - r) / 10
            )
            beard = np.clip(beard, 0, 1) * smooth((101 - r) / 16) * smooth((990 - Y) / 13)
            grain = np.random.default_rng(ord(k)).random(r.shape)
            amt = dict(P=0.39, J=0.16, L=0.35)[k]
            atlas *= 1 - (beard * amt * (0.55 + 0.78 * grain))[:, :, None]
        for t, v in [("0", face), ("hair", readtex(base + "hair") * dye)]:
            register(k + t, Image.fromarray(np.uint8(np.clip(v, 0, 255))))
        for i in "23":
            register(k + i, paint.eyes(k))
        actors[k] = obj
    originals.update(actors)
    for key in guests:
        module=registry.lookup(key)
        actors[key]=module.cast(key,module.paint(key))
        skin[key]=actors[key].skin
    from roster import order
    assert set(actors)==set(order)
    return {k:actors[k] for k in order}


def coiffure(b, w, H, R):
    def at(p):
        return H + A(p) @ R.T

    if w in "AL":
        a = np.linspace(0, 2 * pi, 17)
        for side in (-1, 1):
            q = np.stack(
                [side * (0.034 + 0.026 * np.cos(a)), 0.046 + 0.019 * np.sin(a), 0.091 - 0.005 * np.cos(a)], 1
            )
            tube(b, at(q), 0.00175, gold, m=7, res=4, axis=R[:, 2])
            tube(
                b,
                at([[side * 0.06, 0.046, 0.086], [side * 0.073, 0.048, 0.071], [side * 0.085, 0.032, 0.013]]),
                0.0022,
                [0.19, 0.09, 0.065],
                res=5,
            )
        tube(
            b, at([[-0.009, 0.046, 0.096], [0, 0.05, 0.101], [0.009, 0.046, 0.096]]), 0.0018, gold, m=7, res=5
        )
    if w == "P":
        for j in range(6):
            x = 0.013 * j - 0.052
            tube(
                b,
                at(
                    [
                        [x, 0.096, 0.061],
                        [x + 0.012, 0.122, 0.074],
                        [x + 0.041, 0.125, 0.066],
                        [x + 0.056, 0.113, 0.036],
                    ]
                ),
                [0.011, 0.017, 0.017, 0.006],
                [1.09, 1.035, 1.02],
                w + "hair",
                3,
                res=6,
            )
    if w in "JSV":
        for side in (-1, 1):
            if w == "J":
                for i in range(6):
                    ball(
                        b,
                        at([side * (0.009 + i * 0.011), 0.127 - 0.001 * i * i, 0.059 - 0.002 * i * i]),
                        [0.019, 0.018, 0.029],
                        [1.4] * 3,
                        w + "hair",
                        3,
                        6,
                        R,
                    )
            else:
                for i in range(3):
                    ball(
                        b,
                        at([side * 0.084, -0.011 - i * 0.009, 0.051]),
                        0.0051 + 0.001 * (i == 2),
                        gold if i < 2 else [1.05, 0.98, 0.935],
                        m=7,
                        res=6,
                    )
    if w in "BCKFR":
        high = w in "CR"
        top = at([0, 0.13 if high else 0.034, -0.073])
        ball(b, top, [0.087, 0.079, 0.071], [1.25, 1.2, 1.18], w + "hair", 3, 12, R)
        for i in range(7):
            ball(
                b,
                top + R @ [0.069 * sin(i * 0.9), 0.057 * cos(i * 0.9), -0.009],
                [0.038, 0.036, 0.044],
                [1.08] * 3,
                w + "hair",
                3,
                6,
                R,
            )
        for s in [-1, 1]:
            tube(
                b,
                at(
                    [
                        [s * 0.042, 0.105, 0.089],
                        [s * 0.075, 0.079, 0.088],
                        [s * 0.087, 0.009, 0.056],
                        [s * 0.073, -0.036, 0.083],
                    ]
                ),
                [0.009, 0.009, 0.005, 0.0009],
                [1.16] * 3,
                w + "hair",
                3,
                res=6,
            )
            ball(b, at([s * 0.086, -0.016, 0.036]), 0.01, gold, m=7, res=6)
    if w == "B":
        a = np.linspace(-1.52, 1.52, 19)[None, :]
        v = np.linspace(0, 1, 8)[:, None]
        q = np.stack(
            [
                (0.091 + 0.14 * v) * np.sin(a),
                0.115 - 0.854 * v + 0.022 * np.cos(a * 8) * v,
                -(0.10 + 0.135 * v) * np.cos(a) - 0.067 * v - 0.013 * np.sin(12 * a),
            ],
            2,
        )
        veil=at(q)
        hang=at(q[:1])+np.stack([.12*v*np.sin(a),-.801*v+v*.025*np.cos(a*8),-.147*v*np.cos(a)-.069*v],2)
        b.grid(mix(veil,hang,.86), [1.26, 1.29, 1.28], "twill", 10)
        tube(b, at(q[0]), 0.006, gold, m=7, res=5)
        for p in at(q[0, ::2]):
            ball(b, p, 0.011, [1, 0.98, 0.91], m=10, res=6)
        band = at(
            [
                [0.089, 0.042, 0.059],
                [0.084, 0.089, 0.089],
                [0.058, 0.125, 0.089],
                [0.008, 0.137, 0.098],
                [-0.044, 0.13, 0.097],
                [-0.078, 0.09, 0.087],
                [-0.081, 0.047, 0.055],
            ]
        )
        tube(b, band, 0.005, gold, m=7, res=6)
        for i, p in enumerate(band[1:-1]):
            ball(b, p, [0.012, 0.016, 0.011], [1.14, 0.95, 0.82], m=7, res=7)
        for i in range(3):
            ball(b, at([0.081 - i * 0.009, 0.093 + i * 0.014, 0.083]), 0.016, [1, 0.947, 0.852], m=10, res=7)
    if w in "EC":
        for i in range(8):
            x = 0.057 * sin(i * 0.785)
            z = 0.051 * cos(i * 0.785)
            ball(b, at([x, 0.109, z]), [0.041, 0.027, 0.044], [1.2] * 3, w + "hair", 3, 6, R)
    if w == "D":
        for i in range(5):
            ball(b, at([0.084, 0.061 + i * 0.008, 0.075 - i * 0.008]), 0.0056, gold, m=7, res=6)


def dress(b, w, H, R, step=0, sit=0, feet=None):
    tr = lambda p: A(p) @ R.T + H
    col = cloth[w]
    bridal = w == "B"
    full = 1.75 if bridal else 1.07 if w in "DC" else 0.88
    a = np.linspace(-pi, pi, 23)

    def lathe(rows, t, c, mode=0):
        q = []
        for y, x, z, off in rows:
            hang = max(0, (y - 0.68) / 0.85)
            folds = 1 + (0.095 * hang + 0.013) * np.sin(12 * a + 1.8 * y)
            q.append(
                np.stack(
                    [
                        x * np.sin(a) * folds,
                        -y + 0 * a + 0.013 * hang * np.sin(6 * a + step),
                        z * np.cos(a) * folds + off + hang * 0.032 * sin(step),
                    ],
                    1,
                )
            )
        if sit and len(q)>10:
            for i,(down,width,depth,off) in enumerate(rows):
                if down<.58:continue
                yy,zz,d=np.interp(down,[.611,.685,.85,1.08,1.23,lo],[.61,.585,.584,.51,.36,.065]),np.interp(down,[.611,.685,.85,1.08,1.23,lo],[0,.12,.258,.395,.414,.42]),np.interp(down,[.611,.685,.85,1.08,1.23,lo],[.12,.13,.117,.127,.123,.14])
                beta=np.interp(down,[.611,.685,.85,1.08,1.23],[.25,1.51,1.55,.88,0])
                q[i]=mix(q[i],np.stack([(.19+.02*(down-.6))*np.sin(a),yy-H[1]+d*np.sin(beta)*np.cos(a),zz+d*np.cos(beta)*np.cos(a)],1),sit)
        if w=='D' and len(q)>10 and feet is not None:
            for j in range(10,15):
                q[j][:,2] += (.009,.033,.07,.092,.091)[j-10]*np.clip(np.cos(a),0,1)
        on_chair=w=="S" and sit and len(q)>10 and feet is not None
        if on_chair:
            seated=A(q)+[feet[:,0].mean(),H[1],feet[:,2].mean()-.42]
        q = tr(q)
        if w=='D' and len(q)>10 and feet is not None:
            F=feet.mean(0)
            for i,h in zip([11,12,13,14],[.16,.52,.78,.85]):
                bias=F-q[i].mean(0)
                q[i]+=np.array([bias[0],0,bias[2]])*h
                level=min(.32,feet[:,1].max()*2+.152)
                q[i,:,1]=np.maximum(q[i,:,1],level+(14-i)*.036)
        if w=='Y' and len(q)>10 and feet is not None:
            centre=feet.mean(0)
            radius=max(.221,.5*np.linalg.norm((feet[1]-feet[0])[[0,2]])+.087)
            for i,h in zip([9,10,11,12,13,14],[.04,.266,.68,.957,1.,1.]):
                bias=centre-q[i].mean(0)
                q[i]+=A([bias[0],0,bias[2]])*h
                ring=q[i][:,[0,2]]-centre[[0,2]]
                r=np.linalg.norm(ring,axis=1)
                q[i][:,[0,2]]+=ring*((np.maximum(r,radius)-r)/np.maximum(.01,r)*h)[:,None]
            for i,ymin in zip([12,13,14],[.292,.114,.067]):
                q[i,:,1]=mix(q[i,:,1],ymin+.012*np.sin(a*5+step),.72)
        if bridal and len(q)>10 and feet is not None:
            fly=np.clip((feet[0,1]-.06)/.43,0,1)
            for i in range(10,15):
                along=(i-10)/4
                ring=q[i]
                mid=ring.mean(0)
                fall=feet.mean(0)+[-.132,.19,0]
                gathered=mid+(ring-mid)*(1-.65*along*fly)
                q[i]=gathered+(fall-mid)*along*fly
        if on_chair:
            q[8]=mix(q[8],seated[8],.70)
            q[9:]=seated[9:]
        if len(q)>10:
            q[-2:,:,1]=np.maximum(q[-2:,:,1],.008)
        b.grid(q, c, t, mode, flip=True)
        return q

    lathe(
        [
            (-0.029, 0.045, 0.052, -0.01),
            (0.08, 0.049, 0.055, -0.009),
            (0.115, 0.11, 0.083, -0.016),
            (0.149, 0.18, 0.098, -0.015),
            (0.197, 0.175, 0.103, -0.006),
            (0.248, 0.153, 0.102, 0),
            (0.294, 0.14, 0.12, 0),
        ],
        "hide",
        A(skin[w]) * 0.97,
    )
    lo = heights[w] - (.213 if w=="D" else .044)
    q = lathe(
        [
            (0.195, 0.164, 0.123, 0.007),
            (0.21, 0.172, 0.144, 0.012),
            (0.248, 0.18, 0.154, 0.014),
            (0.285, 0.17, 0.147, 0.013),
            (0.334, 0.143, 0.127, 0),
            (0.397, 0.128, 0.102, -0.008),
            (0.429, 0.135, 0.107, -0.013),
            (0.51, 0.167, 0.127, -0.019),
            (0.611, 0.189, 0.143, -0.018),
            (0.685, 0.188, 0.142, -0.018),
            (0.85, 0.175 * full, 0.149 * full, -0.019),
            (1.08, 0.166 * full, 0.159 * full, -0.027),
            (1.23, 0.195 * full, 0.18 * full, -0.035),
            (lo - 0.04, 0.273 * full, 0.242 * full, -0.052),
            (lo, 0.29 * full, 0.25 * full, -0.052),
        ],
        "silk",
        col,
        23,
    )
    for i in (0, 5, 6):
        tube(b, q[i], 0.0032, gold if not bridal else shirt, m=7, res=4, axis=R[:, 1])
    for s in [-1, 1]:
        if w in "DVKB" or (s == 1 and w == "S"):
            tube(
                b,
                tr(
                    [
                        [0.105 * s, -0.206, 0.109],
                        [0.125 * s, -0.145, 0.062],
                        [0.13 * s, -0.128, -0.011],
                        [0.128 * s, -0.161, -0.092],
                        [0.116 * s, -0.23, -0.115],
                    ]
                ),
                0.011 if w != "B" else 0.024,
                col,
                "silk",
                23,
                6,
                axis=R[:, 0],
            )
        F=feet[int(s>0)] if feet is not None else tr([s*.105,-lo,.027])
        if w=='D':
            Q=rot(0,np.degrees(np.arctan2(R[0,2],R[2,2]))+8*s)
            at=lambda x:A(x)@Q.T+F
            tube(b,[at([0,.103,-.012]),mix(at([0,.211,-.019]),tr([s*.105,-lo+.06,0]),.41*(1-sit)),mix(tr([s*.105,-lo+.205,0]),at([0,.265,-.007]),sit)],[.03,.036,.048],skin[w],"hide",res=9)
            tube(b,[at([0,.127,-.009]),at([0,.141,-.009])],.035,gold,m=7,res=10)
            ball(b,at([.033*s,.135,-.007]),[.006,.01,.013],gold,m=7,res=7,R=Q)
            tube(b,at([[0,.001,-.034],[0,.016,-.035],[0,.064,-.038],[0,.081,-.033]]),[.011,.008,.01,.022],gold,m=7,res=7)
            stations=[(-.058,.026,.076,.119),(-.029,.036,.071,.117),(.005,.037,.061,.116),(.068,.046,.006,.064),(.109,.046,.002,.058),(.157,.031,.003,.042),(.195,.004,.011,.022)]
            for low in (True,False):
                shape=[]
                t=np.linspace(0,2*pi,11)
                for z,rx,h,y in stations:
                    hh=.009 if low else y-h
                    shape.append(at(np.stack([rx*np.cos(t),h+.5*hh*(1+np.sin(t)),0*t+z],1)))
                b.grid(A(shape),[.106,.054,.037] if low else col*.81,"silk",21,flip=False)
            tube(b,at([[-.041,.033,.105],[0,.058,.111],[.041,.033,.105]]),.004,gold,m=7,res=6)
        else:
            Q=rot(0,5*s) if w=="S" and sit else R
            if w=='Y':
                Q=rot(0,np.degrees(np.arctan2(R[0,2],R[2,2]))+8*s)
                tube(b,[F+Q@[0,.044,-.004],F+Q@[0,.146,0],mix(F+[0,.243,0],tr([.104*s,-lo+.297,.017]),.32)],[.028,.034,.045],skin[w],"hide",res=8)
            if bridal and feet is not None:
                fly=np.clip(F[1]/.53,0,1)
                Q=rot(fly*27,fly*72+8*s)
                tube(b,[F+Q@[0,.061,0],F+[-.067,.121,0],F+[-.167,.174,-s*.039]],[.031,.037,.046],skin[w],"hide",res=8)
                tube(b,[F+Q@[0,.071,-.011],F+Q@[0,.083,-.011]],.035,gold,m=7,res=8)
            ball(b, F+Q@[0,.044,.054], [.052,.043,.115], col, m=21, res=8, R=Q)
            tube(b,[F+Q@[0,.005,-.017],F+Q@[0,.068 if w=='Y' else .15,0]],.016,gold,res=5)
    if w == "C":
        for i in range(4):
            tube(b, q[2 + i], 0.004, col * 1.17, "silk", 23, res=4, axis=R[:, 1])
    if w in "BFIR":
        for s in [-1, 1]:
            ball(b, tr([s * 0.154, -0.171, -0.005]), [0.066, 0.069, 0.071], col, "silk", 23, res=9, R=R)
    if w in "SIF":
        return tr
    a = np.linspace(-1.44, 1.44, 19)
    chain = tr(np.stack([0.086 * np.sin(a), -0.109 - 0.077 * np.cos(a) ** 2, 0.014 + 0.115 * np.cos(a)], 1))
    tube(b, chain, 0.0023, gold, m=7, res=4)
    ball(b, chain[9] + [0, -0.009, 0.005], [0.008, 0.014, 0.005], gold, m=7, res=8, R=R)
    return tr


def upper(b, w, H, R, sw, lining=None, breadth=None, detail=None):
    if w in women:
        return dress(b, w, H, R, sw)
    if w in "MG":
        return suit(b, w, H, R, 0.011 * sin(sw))
    tr = lambda p: A(p) @ R.T + H
    a = np.linspace(-pi, pi, 17)
    c = cloth[w]
    dark = lining if lining is not None else c if w == "P" else shirt

    def form(rows, col, t="twill"):
        q = tr([np.stack([x * np.sin(a), a * 0 - y, z * np.cos(a) + off], 1) for y, x, z, off in rows])
        b.grid(q, col, t, flip=True)

    form(
        [(-0.032, 0.047, 0.052, -0.023), (0.075, 0.057, 0.065, -0.02), (0.135, 0.074, 0.074, -0.02)],
        skin[w],
        "hide",
    )
    form(
        [
            (0.061, 0.061, 0.071, -0.017),
            (0.109, 0.091, 0.088, -0.007),
            (0.17, 0.164, 0.11, 0),
            (0.285, 0.154, 0.14, -0.006),
            (0.435, 0.136, 0.12, 0),
        ],
        dark,
    )
    width = breadth if breadth else 1.09 if w == "J" else 0.91 if w in "LA" else 1
    for s in (-1, 1):
        rows = []
        for y, rx, rz, edge in [
            (0.085, 0.088, 0.091, 0.068),
            (0.12, 0.187, 0.121, 0.09),
            (0.16, 0.22, 0.134, 0.103),
            (0.207, 0.22, 0.14, 0.095),
            (0.265, 0.212, 0.16, 0.078),
            (0.346, 0.183, 0.155, 0.052),
            (0.45, 0.167, 0.143, 0.012),
            (0.526, 0.173, 0.143, 0),
            (0.649, 0.19, 0.144, 0),
            (0.687, 0.178, 0.144, 0.026),
        ]:
            ang = np.linspace(np.arcsin(edge / rx), pi, 12)
            rows.append(np.stack([width * s * rx * np.sin(ang), a[:12] * 0 - y, rz * np.cos(ang) - 0.013], 1))
        q = A(rows)
        b.grid(tr(q), c, "twill", flip=s == 1)
        if w=="Q":continue
        edge = q[:7, 0] + [0, 0, 0.008]
        rim = edge + A(
            [
                [s * x, dy, dz]
                for x, dy, dz in [
                    (0, 0, 0),
                    (0.063, -0.005, -0.013),
                    (0.07, -0.011, -0.026),
                    (0.046, -0.019, -0.01),
                    (0.101, -0.057, -0.049),
                    (0.062, -0.03, -0.01),
                    (0, 0, 0),
                ]
            ]
        )
        b.grid(
            tr(np.stack([edge, (edge + rim) * 0.5 + [0, 0, 0.016], rim], 1)),
            c * 1.18,
            "silk",
            23,
            flip=s == 1,
        )
        tube(b, tr(rim), 0.002, c * 0.55, res=4)
        if w != "P":
            tube(
                b,
                tr([[s * 0.034, -0.078, 0.056], [s * 0.071, -0.125, 0.088], [s * 0.05, -0.182, 0.102]]),
                [0.013, 0.028, 0.003],
                dark,
                res=5,
            )
    for y in [-0.45, -0.535]:
        ball(b, tr([0, y, 0.131]), 0.009, gold, m=7, res=6)
    if w == "P":
        box(b, tr([0, -0.086, 0.066]), [0.031, 0.016, 0.006], shirt, R=R, m=10)
    elif detail:
        detail(b,tr)
    else:
        for s in (-1, 1):
            ball(b, tr([0.026 * s, -0.118, 0.096]), [0.033, 0.024, 0.014], c, m=3, res=6, R=R)
    return tr


def floor_knee(F):
    return F+A([-.023,.082,.424])
def legs(b, w, H, R, feet, sit=0, body=None):
    c = A([.13,.09,.13]) if w=="Q" else cloth[w]
    t = "stripe" if w == "M" else "check" if w == "G" else "twill"
    a = np.linspace(-pi, pi, 10)
    for s, F in zip([-1, 1], feet):
        Q = R @ rot(0, s * 8)
        boot = (
            A(
                [
                    np.stack([x * np.sin(a), a * 0 + y, z * np.cos(a) + off], 1)
                    for y, x, z, off in [
                        (0.139, 0.041, 0.054, 0),
                        (0.069, 0.052, 0.076, 0.009),
                        (0.048, 0.059, 0.128, 0.051),
                        (0.022, 0.061, 0.131, 0.055),
                        (0, 0.061, 0.132, 0.055),
                    ]
                ]
            )
            @ Q.T
            + F
        )
        b.grid(boot[:4], [0.183, 0.105, 0.077], "hide", 21)
        b.grid(boot[3:], [0.084, 0.058, 0.055], "hide")
        hip = H + (body if body is not None else R) @ [s * 0.083, -0.608, -0.026]
        if sit>0:
            ankle=F+R@[0,.089,0]
            line=unit(ankle-hip)
            forward=R[:,2]
            pole=unit(forward-line*(line@forward))
            knee=(hip+ankle)/2+pole*np.sqrt(max(.002,.462**2-np.linalg.norm(hip-ankle)**2*.25))
            knee=mix(knee,F+R@[0,.573,-.003],sit**3)
            if w=='M' and s==1 and H[2]<3:
                knee=mix(knee,floor_knee(F),ease(sit,.19,.52))
            tube(b,[hip-R[:,2]*.034,hip,hip*.67+knee*.33,hip*.12+knee*.88,knee,
                    knee*.89+ankle*.11,knee*.78+ankle*.22,knee*.34+ankle*.66,knee*.11+ankle*.89,ankle],
                 [.091,.104,.096,.081,.082,.075,.077,.066,.071,.066],c,t,res=10,axis=R[:,0])
            continue
        lift = max(0,F[1]-.321)
        q = []
        for u, r in [
            (0, 0.086),
            (0.09, 0.091),
            (0.33, 0.08),
            (0.451, 0.073),
            (0.49, 0.078),
            (0.54, 0.07),
            (0.57, 0.074),
            (0.79, 0.062),
            (0.87, 0.066),
            (0.90, 0.062),
            (0.926, 0.069),
            (0.937, 0.067),
        ]:
            dr = r + 0.003 * np.sin(a * 3 + u * 17)
            crease = 0.01 * bell(a / 0.181)
            p = np.stack(
                [
                    dr * np.sin(a),
                    0.009 + 0.012 * np.sin(a + s * 1.4 + u * 18),
                    (1.13 * dr + crease) * np.cos(a) + (0.03 + lift * 1.45) * sin(pi * u),
                ],
                1,
            )
            q.append(p @ R.T + hip * (1 - u) + F * u)
        b.grid(A(q), c, t, flip=True)
        tube(b, A(q)[1:, -3 if s == 1 else 3], 0.0019, c * 0.7, res=3, axis=R[:, 2])


@lru_cache(None)
def clip(w, name, idx):
    b, _ = rigs[w].pose(name, idx / 30)
    return np.stack([b[k][:3, 3] for k in ("head", "spine01", "foot.R", "foot.L", "wrist.R", "wrist.L")])


rigs = {}


def bind(actors):
    rigs.update({w: a.r for w, a in actors.items()})


def cycle(w, f):
    u = (f % 32) * 0.75
    i = int(u)
    return mix(clip(w, "Walk", i), clip(w, "Walk", i + 1), u - i)


def step_pose(w, f):
    a = 25 if w == "M" else 31
    length = 9
    u = np.clip((f - a) / 16, 0, length)
    start = -0.27 if w == "M" else -0.40
    stride = 0.583
    poses = []
    for i, s in enumerate((-1, 1)):
        j = int(np.floor((u - i) / 2)) * 2 + i
        p = np.clip((u - j - 0.07) / 0.86, 0, 1)
        d = mix(max(0, j - 0.5), min(length, j + 1.5), ease(p, 0, 1))
        if j < 0:
            d = 0.5
            p = 0
        z = start + stride * d
        poses.append(A([s * 0.112, 0.092 * sin(p * pi) ** 1.4, z]))
    z = start + stride * u
    if u == length:
        q = ease(f, a + 16 * length, a + 16 * length + 15)
        poses[1][2] = mix(z - stride * 0.5, z, q)
        poses[1][1] = 0.063 * sin(pi * q)
    if u == 0:
        poses[1][2] = start + 0.5 * stride
        poses[1][1] = 0
    return z, A(poses)
