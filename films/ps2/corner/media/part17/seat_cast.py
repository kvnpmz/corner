"""Build-time adapter for the latest men's rigs. No episode entry point, cache or frozen engine."""

import numpy as np
from cabin import FLOOR, HIP, HUB, RADIUS, TILT
from characters.bones import SIDES
from model import A, Mesh, Y, norm, rx, ry

from characters import formal, gus, marv, perform

rig = perform.rig


def pose(key, frame=0, **action):
    """Seat the full bodies with a forward footwell and a wheel-relative grip."""
    driver = key == "G"
    base = HIP.copy()
    if not driver:
        base[0] *= -1
    r = perform.row(
        x=base[0],
        y=base[1],
        z=base[2],
        bx=-13,
        pitch=2,
        yaw=0 if driver else 14,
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
            radial = rx(TILT) @ [s * np.cos(0.22), np.sin(0.22), 0]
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


def build():
    actors = {}
    for key, module in [("G", gus), ("M", marv)]:
        man = module.cast(key, module.paint(key))
        formal.fit(man)
        p = pose(key)
        batch = Mesh()
        module.build(batch, man, p)
        module.dress(batch, man, p)
        actors[key] = (batch, man.bind, p)
    return actors
