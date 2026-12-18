"""Wheel-relative two-link hands and planted feet on the live rigs."""

import numpy as np
from cabin import FLOOR, HIP, HUB, RADIUS, TILT
from characters.bones import SIDES
from model import A, Mesh, Y, norm, rx, ry, rz

from characters import formal, gus, marv, perform

rig = perform.rig


def pose(key, frame=0, steer=0., **action):
    """Seat the full bodies with a forward footwell and a wheel-relative grip."""
    driver = key == "M"
    base = HIP.copy()
    if not driver:
        base[0] *= -1
    r = perform.row(
        x=base[0],
        y=base[1],
        z=base[2],
        bx=-13,
        pitch=2,
        yaw=0 if driver else 33,
        smile=0.08 if driver else 0.23,
        lx=base[0] + 0.2,
        ly=0.74,
        lz=0.13,
        rx=base[0] - 0.2,
        ry=0.74,
        rz=0.13,
    )
    for name, value in action.items():
        r[perform.INDEX[name]] = value
    p = perform.pose(r, frame)
    p["arch"]=action.get("walk",0)
    if r[perform.INDEX["step"]]:
        p["talk"]=r[perform.INDEX["step"]]
        p["R"]["jaw"]=p["R"]["head"]@rx(10*p["talk"])
    world = {k: v for k, v in p["R"].items() if not k.startswith("finger")}
    local = {}
    for s, side in SIDES:
        outside = (s > 0) == driver
        foot = A([base[0] + s * (0.101 if outside else 0.138), FLOOR + 0.092, 0.534 if outside else 0.586])
        # Pole up, so each knee stays in its own lane even at a shallow shin angle.
        world["root"] = rx(-90)
        rig.plant(world, p["P"], side, foot, ry(s * 4))
        world["root"] = p["R"]["root"]
        if driver:
            radial = rx(TILT) @ rz(-3*steer) @ [s * np.cos(0.22), np.sin(0.22), 0]
            grip = HUB + RADIUS * radial
            fingers = norm(A([0, 0.29, 1.0]))
            palm = -radial
            wrist = grip - fingers * 0.084 + radial * 0.037
            curl = [(40, 60, 29), (47, 61, 33), (49, 63, 32), (51, 61, 34)]
        else:
            wrist = base + [s * 0.173, 0.304, 0.279]
            fingers = norm(A([-s * 0.31, -0.04, 1]))
            palm = -Y
            curl = [(10, 15, 9), (13, 17, 12), (16, 19, 13), (18, 21, 15)]
        rig.reach(world, p["P"], side, wrist, [s * (0.39 if driver else 0.255), -1, -0.39])
        spec = {"fwd": fingers, "palm": palm, "curl": curl, "spread": (-2, -1, 1, 2), "thumb": (-10, 15, 12)}
        rig.hand(world, local, side, s, spec, p["t"], ripple=False)
    p["R"], p["P"] = rig.solve(world=world, local=local, origin=base)
    return p


def layer(key,m,bind,p):
    packed=m.pack()
    for v in packed.values():
        tag=v[:,11]
        tag[(tag>=0)&(tag<10)]+=20
    return dict(mesh=packed,bind=bind,uniforms=dict(artist="MG".index(key),cabin=2,speech=float(p['talk']),anchor=p['S']))


def details(key,m,p):
    side=1 if key=="M" else -1
    # Flatten the woven shoulder strap along the chest, then pull it back to the pillar.
    from characters.suit import cast_on
    surface,_=p["coat"]
    y=np.linspace(-.345,.01,17)
    xy=np.stack((side*(.106+.708*y),y),axis=1)
    z=cast_on(xy,surface,p["chest_faces"])
    assert np.isfinite(z).all(),z
    pts=np.column_stack((xy,z+.014))@p["C"].T+p["S"]
    pts=np.vstack(([.174*side,.42,-.07],pts,[side*.522,.975,-.21],[side*.54,.98,-.31],[side*.805,1.067,-.52]))
    p["strap"]=pts
    for a,b in zip(pts,pts[1:]):
        for ofs,w,tint in [(0,.026,"202335"),(-.022,.0011,"595056"),(.022,.0011,"524757")]:
            def v(q,dx):
                return q+A([side*(dx+ofs)*.83,-(dx+ofs)*.57,.0008 if ofs else 0])
            m.quad([v(a,-w),v(a,w),v(b,w),v(b,-w)],tint,'cloth',tile=(.5,2),spec=56)
    m.box(pts[0],[.052,.07,.065],'5e3937','metal',spec=57)
    m.box(pts[-1],[.06,.08,.08],'272939',spec=42)
    if key=='M':
        with m.at(p["H"],p["R"]["head"]):
            m.ball([-.082,-.02,-.003],[.01,.021,.015],"1b1b2b","metal",8,spec=42)
            m.ball([-.091,-.019,-.002],[.004,.012,.008],"b8b3a5","metal",6,spec=44)
            m.ball([-.094,-.016,.002],[.003,.003,.003],"6beeff","flat",6,spec=52)
            m.tube([[-.082,-.024,-.006],[-.086,-.043,-.021],[-.077,-.054,-.057],[-.049,-.098,-.084],[-.045,-.145,-.097]],.0033,'302c35','metal',5,spec=42)
