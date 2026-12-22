"""Live riders in world space and windscreen fittings in car space."""

from itertools import pairwise

import numpy as np
from ensemble import hands, perform
from model import A, O, Y, norm, rx, ry

from . import Controls
from .cabin import FLOOR, HIP, HUB, RADIUS, TILT

STRAIGHT = Controls()


def ride(frame, *, driver, controls=STRAIGHT, pos=O, rot=None, channels=None):
    """Build a seated pose. Supply performance channels in car space.

    Pass the same controls, pos and rot to coupe.layers with cast="".
    Draw the belt after dress. For a custom seated pose use in_car directly.
    """
    x, y, z = HIP if driver else HIP * [-1, 1, 1]
    values = {
        "x": x,
        "y": y,
        "z": z,
        "bx": -13.0,
        "lx": x + 0.2,
        "rx": x - 0.2,
        "ly": 0.74,
        "ry": 0.74,
        "lz": 0.13,
        "rz": 0.13,
    }
    values.update(channels or {})
    values["seat"] = 1.0
    row = perform.row(**values)
    p = hands.body(dict(zip(perform.COLUMNS, row)), frame)
    return in_car(p, driver=driver, controls=controls, pos=pos, rot=rot)


def in_car(p, *, driver, controls=STRAIGHT, pos=O, rot=None):
    """Solve arms and feet on a car-space pose, then move it into the world. Reject unreachable wheel grips."""
    arms, ankles = {}, {}
    wheel = controls.rotation("steering") @ rx(TILT)
    for s, side in hands.SIDES:
        outside = (s > 0) == driver
        x = HIP[0] * (1 if driver else -1) + s * (0.101 if outside else 0.138)
        foot = [x, FLOOR + perform.ANKLE, 0.534 if outside else 0.586]
        ankles[side] = foot, ry(s * 4), rx(-90)
        if driver:
            radial = wheel @ [s * np.cos(0.22), np.sin(0.22), 0]
            point = HUB + RADIUS * radial
            fingers = norm(A([0.0, 0.29, 1.0]))
            arms[side] = hands.spec(
                point - fingers * 0.084 + radial * 0.037, [s * 0.39, -1, -0.39], fingers, -radial, "wheel"
            )
        else:
            arms[side] = hands.spec(
                p["P"]["root"] + [s * 0.173, 0.304, 0.279],
                [s * 0.255, -1, -0.39],
                [-s * 0.31, -0.04, 1],
                -Y,
                "lap",
            )
    hands.repose(p, arms, ankles)
    if driver:
        for side, arm in arms.items():
            error = np.linalg.norm(p["P"]["wrist." + side] - arm["wrist"])
            if error > 0.001:
                raise ValueError(f"wheel grip {side} out of reach by {error:.4f} m")
    R = np.eye(3) if rot is None else A(rot)
    for k in ("S", "H", "origin"):
        if k in p:
            p[k] = pos + R @ p[k]
    for k in ("C", "seat"):
        if k in p:
            p[k] = R @ p[k]
    p["P"] = {k: pos + R @ v for k, v in p["P"].items()}
    p["R"] = {k: R @ v for k, v in p["R"].items()}
    return p


def belt(m, p, side, *, pos=O, rot=None):
    """A woven shoulder strap flat along the chest and back to the pillar. side +1 is the car's left."""
    from ensemble.suit import cast_on

    surface, _ = p["coat"]
    y = np.linspace(-0.345, 0.01, 17)
    xy = np.stack((side * (0.106 + 0.708 * y), y), axis=1)
    z = cast_on(xy, surface, p["chest_faces"])
    # When he leans, the lowest point can fall past the hem: carry the nearest part of the chest down.
    found = np.isfinite(z)
    assert found.sum() > len(z) // 2, z
    z = np.interp(np.arange(len(z)), np.flatnonzero(found), z[found])
    pts = np.column_stack((xy, z + 0.014)) @ p["C"].T + p["S"]
    origin = A(pos)
    R = np.eye(3) if rot is None else A(rot)
    pts = np.vstack(
        (
            origin + R @ [0.174 * side, 0.42, -0.07],
            pts,
            origin + R @ [side * 0.522, 0.975, -0.21],
            origin + R @ [side * 0.54, 0.98, -0.31],
            origin + R @ [side * 0.805, 1.067, -0.52],
        )
    )
    p["strap"] = pts
    for a, b in pairwise(pts):
        for ofs, w, tint in [(0, 0.026, "202335"), (-0.022, 0.0011, "595056"), (0.022, 0.0011, "524757")]:

            def v(q, dx, ofs=ofs):
                return q + R @ A([side * (dx + ofs) * 0.83, -(dx + ofs) * 0.57, 0.0008 if ofs else 0])

            m.quad([v(a, -w), v(a, w), v(b, w), v(b, -w)], tint, "cloth", tile=(0.5, 2), spec=56)
    m.box(pts[0], [0.052, 0.07, 0.065], "5e3937", "metal", spec=57, rot=R)
    m.box(pts[-1], [0.06, 0.08, 0.08], "272939", spec=42, rot=R)


PROP = -28
GLASS_UP = norm(A([0.0, 0.484, -0.875]))
GLASS_OUT = norm(A([0.0, 0.875, 0.484]))


def ticket(m, base, up, out, flutter=0.0):
    """A parking ticket under a wiper: a pale slip with an orange head and three grey lines."""
    side = norm(np.cross(up, out))
    w, h = 0.115, 0.24

    def point(u, v):
        bend = flutter * 0.03 * (v / h) ** 2
        return A(base) + side * u + up * v + out * (0.0015 + bend)

    def slip(u0, u1, v0, v1, colour, lift=0.0):
        m.quad(
            [
                point(u0, v0) + out * lift,
                point(u1, v0) + out * lift,
                point(u1, v1) + out * lift,
                point(u0, v1) + out * lift,
            ],
            colour,
            "flat",
            spec=PROP,
        )

    for v0, v1 in ((-0.03, 0.06), (0.06, 0.13), (0.13, h - 0.03)):
        slip(-w / 2, w / 2, v0, v1, "fffdf2")
    slip(-w / 2, w / 2, h - 0.075, h - 0.03, "f2792a", 0.0007)
    for v in (0.035, 0.07, 0.105):
        slip(-w / 2 + 0.014, w / 2 - 0.024, v, v + 0.011, "8c8478", 0.0007)


def glass(x, s=0.0, lift=0.0):
    """A point on the coupe's windscreen: `x` across, `s` metres up the glass from its foot."""
    foot = A([x, 0.995 - 0.02 * x * x, 0.922 - 0.42 * x * x])
    return foot + GLASS_UP * s + GLASS_OUT * lift


def wipers(m, with_ticket=True, flutter=0.0):
    """Two parked wipers on the coupe, in car space, and the ticket under the kerb-side blade."""
    for pivot, tip in ((0.52, 0.03), (-0.03, -0.52)):
        xs = np.linspace(pivot, tip, 7)
        blade = [glass(x, 0.045 + 0.012 * abs(x - pivot), 0.014) for x in xs]
        m.tube(blade, 0.006, "15161a", "flat", 5, spec=PROP)
        arm = [glass(pivot + 0.02 * np.sign(pivot), -0.012, 0.012), glass((pivot + tip) / 2, 0.05, 0.024)]
        m.tube(arm, 0.0045, "2b2d33", "metal", 5, spec=PROP)
    if with_ticket:
        ticket(m, glass(-0.33, 0.035, 0.006), GLASS_UP, GLASS_OUT, flutter)
