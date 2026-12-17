"""Tanner. Original Marv topology and clips, with his own face, hair and suit."""
from math import sin, cos
from types import SimpleNamespace
import copy
import numpy as np
A=np.array
height=1.627
tint=[0.815,0.758,0.713]
dye=[0.45,0.43,0.48]
ivory=A([1.07,1.015,0.861])

def paint(k):
    from company import readtex, register, Image, smooth, bell, paint, cloth
    base="M"
    cloth[k]=ivory
    face=readtex(base+"0")*tint
    atlas = face.transpose(1, 0, 2)[:, ::-1]
    Y, X = np.mgrid[:1024, :1024]
    r = abs(X - 495)
    line = 948 - 0.0073 * r * r + 4 * np.sin(0.093 * r)
    beard = smooth((Y - line + 6) / 13) + 0.65 * bell((Y - 916 - 0.32 * r) / 5) * smooth(
        (32 - r) / 10
    )
    beard = np.clip(beard, 0, 1) * smooth((101 - r) / 16) * smooth((990 - Y) / 13)
    grain = np.random.default_rng(ord(k)).random(r.shape)
    amt = 0.52
    atlas *= 1 - (beard * amt * (0.55 + 0.78 * grain))[:, :, None]
    for t, v in [("0", face), ("hair", readtex(base + "hair") * dye)]:
        register(k + t, Image.fromarray(np.uint8(np.clip(v, 0, 255))))
    for i in "23":
        register(k + i, paint.eyes(k))
    return dict(face=k+"0",hair=k+"hair",tint=tint,coat=ivory)

def cast(k,materials):
    from company import originals,bell,smooth
    obj=copy.copy(originals["M"])
    obj.role=k
    obj.r=copy.copy(obj.r)
    obj.r.geo=obj.r.geo.copy()
    obj.skin=obj.skin*materials["tint"]
    obj.lip=obj.lip*(A(materials["tint"])**.83)*[.85,.82,.81]
    obj.materials=materials
    obj.shoulder=.204
    jaw,nose,scale,dx=.183,.006,1.055,.0015
    geo = obj.r.geo[0]
    p = geo[0].copy()
    x, y, z = p.T
    u = x - 0.006
    x += u * jaw * bell((y - 0.723) / 0.041) * smooth((abs(u) - 0.018) / 0.031)
    z += nose * bell((y - 0.781) / 0.018) * bell(u / 0.013) * smooth((z - 0.093) / 0.045)
    y -= jaw * 0.042 * bell((y - 0.697) / 0.027)
    z += 0.005 * bell((y - 0.708) / 0.022) * bell(u / 0.031) * smooth((z - 0.094) / 0.035)
    obj.r.geo[0] = (p, *geo[1:])
    x += np.sign(u) * dx * bell((y - 0.815) / 0.026) * smooth((abs(u) - 0.009) / 0.011)
    x += u * (scale - 1) * bell((y - 0.778) / 0.034)
    for m, sign in [(2, 1), (3, -1)]:
        pp, *attrs = obj.r.geo[m]
        obj.r.geo[m] = (pp + [sign * dx, 0.0, 0.0], *attrs)
    y -= 0.0035 * bell((y - 0.844) / 0.012) * bell((abs(u) - 0.033) / 0.022)
    z += 0.003 * bell((y - 0.834) / 0.014) * smooth((z - 0.091) / 0.034)
    return obj

def pose(row,frame):
    from rig import rot
    H=row[:3]
    R=rot(*row[3:6])
    return SimpleNamespace(H=H,R=R,Q=rot(*row[6:9]),head=H+R@[0,.027,0],
                           face=row[9:18],seat=row[18],row=row,frame=frame)

def build(b,adapter,p):
    from company import ball,tube,gold,rot
    w=adapter.role
    H,R=p.head,p.Q
    jaw,fr,rnd,wide,sm,bl,br,gx,gy=p.face
    adapter.head(b,H,R,jaw,sm,bl,br,(gx,gy),fr,.005*sin(p.frame*.072),rnd,wide)
    def at(x):return H+A(x)@R.T
    for i in range(15):
        theta = i * 2.4
        x = 0.067 * sin(theta) * (0.49 + 0.51 * i / 15)
        z = 0.065 * cos(theta)
        y = 0.126 - 0.44 * abs(x) + 0.006 * sin(i * 9)
        P = at([x, y, z])
        ball(
            b,
            P,
            [0.035, 0.029, 0.043],
            [1.25, 0.99, 0.91],
            w + "hair",
            3,
            res=6,
            R=R @ rot(22, 17 * i, 37),
        )
    ball(b, at([0.084, -0.002, 0.006]), 0.0047, gold, m=7, res=7)
    for i in range(7):
        x = (i - 3) * 0.019
        q = at(
            [
                [x + 0.022, 0.139 - abs(x) * 0.31, 0.042],
                [x, 0.126, 0.082 - 0.37 * abs(x)],
                [x - 0.014, 0.107, 0.093 - 0.41 * abs(x)],
                [x + 0.003, 0.097 + 0.008 * cos(i * 2), 0.088 - 0.37 * abs(x)],
            ]
        )
        tube(b, q, [0.014, 0.015, 0.012, 0.002], [1.3, 1.15, 1.08], w + "hair", 3, res=5)

def boutonniere(b,tr):
    from company import ball,tube
    for i in range(3):
        ball(
            b,
            tr([0.129 + 0.015 * i, -0.246 + 0.013 * i, 0.118 - 0.016 * i]),
            [0.021, 0.018, 0.021],
            [0.89, 0.333, 0.211],
            m=3,
            res=7,
        )
    tube(b, tr([[0.123, -0.283, 0.125], [0.147, -0.223, 0.099]]), 0.004, [0.206, 0.38, 0.16], res=5)

def dress(b,adapter,p):
    from company import upper,legs
    from business import arms
    w=adapter.role
    upper(b,w,p.H,p.R,p.frame*.082+ord(w),A([.172,.078,.082]),1.09,boutonniere)
    legs(b,w,p.H,p.legsR,p.feet,p.seat,p.R)
    return arms(b,w,p.frame,p.row,p.rows,shoulder=.204)
