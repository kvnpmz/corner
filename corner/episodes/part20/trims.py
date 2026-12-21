import numpy as np
from model import A
def earpiece(m, p):
    """Marv's earpiece, in his right ear, and its coiled lead down into the collar."""
    with m.at(p["H"], p["R"]["head"]):
        m.ball([-0.082, -0.02, -0.003], [0.01, 0.021, 0.015], "1b1b2b", "metal", 8, spec=42)
        m.ball([-0.091, -0.019, -0.002], [0.004, 0.012, 0.008], "b8b3a5", "metal", 6, spec=44)
        m.ball([-0.094, -0.016, 0.002], [0.003, 0.003, 0.003], "6beeff", "flat", 6, spec=52)
        m.tube([[-0.082, -0.024, -0.006], [-0.086, -0.043, -0.021], [-0.077, -0.054, -0.057],
                [-0.049, -0.098, -0.084], [-0.045, -0.145, -0.097]], 0.0033, "302c35", "metal", 5, spec=42)


EAR = A([-0.0903, -0.015, 0.001])  # between the two finger pads on the receiver, head space


def belt(m, p, side):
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
    import blocking
    origin,R=blocking.coupe(p["frame"])
    pts = np.vstack((origin+R@[.174*side,.42,-.07],pts,origin+R@[side*.522,.975,-.21],origin+R@[side*.54,.98,-.31],
                     origin+R@[side * 0.805, 1.067, -0.52]))
    p["strap"] = pts
    for a, b in zip(pts, pts[1:]):
        for ofs, w, tint in [(0, 0.026, "202335"), (-0.022, 0.0011, "595056"), (0.022, 0.0011, "524757")]:
            def v(q, dx):
                return q + A([side * (dx + ofs) * 0.83, -(dx + ofs) * 0.57, 0.0008 if ofs else 0])
            m.quad([v(a, -w), v(a, w), v(b, w), v(b, -w)], tint, "cloth", tile=(0.5, 2), spec=56)
    m.box(pts[0], [0.052, 0.07, 0.065], "5e3937", "metal", spec=57)
    m.box(pts[-1], [0.06, 0.08, 0.08], "272939", spec=42)


def chest_point(p, x, y, lift=0.0):
    """A point on the front of the jacket, from chest coordinates (x to his left, y up from the collar)."""
    from ensemble.suit import cast_on

    surface, _ = p["coat"]
    z = cast_on(A([[x, y]]), surface, p["chest_faces"])[0]
    if not np.isfinite(z):
        z = 0.12
    return A([x, y, z + lift]) @ p["C"].T + p["S"]


def breast_pocket(m, p, filled):
    """A welt over the bottom half of the phone, following the checked coat."""
    from ensemble.suit import cast_on

    x = np.linspace(.050, .118, 9)
    u = (x - .084) / .034
    y = -.133 + .005*u
    layers = ((-.034, .002), (-.016, .004), (-.014, .006), (-.002, .006), (0, .007))
    xy = np.vstack([np.column_stack((x, y+dy)) for dy,_ in layers])
    z = cast_on(xy, p["coat"][0], p["chest_faces"])
    z = z.reshape(len(layers), len(x))
    for depth in z:
        ok = np.isfinite(depth)
        assert ok.sum() >= 6
        depth[~ok] = np.interp(x[~ok], x[ok], depth[ok])
    z = z.ravel()
    # The welt bows over the case. The lower edge blends back into the suit.
    z += np.concatenate([dz + filled * .023 * (1-u*u) * min(1., (dy+.034)/.018) for dy,dz in layers])
    rows = (np.column_stack((xy,z)) @ p["C"].T + p["S"]).reshape(len(layers),len(x),3)
    for low,high,tint in zip(rows,rows[1:],("502f2e","321a1b","603b39","976865")):
        for i in range(len(x)-1):
            m.quad([low[i],low[i+1],high[i+1],high[i]],tint,"cloth",tile=(.2,.2),spec=2)
