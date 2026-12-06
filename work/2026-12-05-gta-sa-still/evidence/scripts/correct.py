"""One measured correction: new_albedo = old_albedo * target_lin / predicted_lin.

measured is the rendered colour of a lit patch of the material in the current frame;
the lighting change (ambient 1470 -> 1200) is folded in as a per-surface factor before
the division, so the correction holds for the next render.
"""
GRADE = (255.0, 210.0, 160.0)


def lin1(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb1(c):
    c = max(0.0, min(1.0, c))
    return (c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055) * 255


def h2r(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def r2h(rgb):
    return "#%02X%02X%02X" % tuple(int(round(max(0, min(255, c)))) for c in rgb)


def pre_grade(rgb):
    return tuple((c - 0.1 * g) / 0.9 for c, g in zip(rgb, GRADE))


# material: (current albedo, measured rendered hex, target tone, lighting factor next render)
ROWS = {
    "asphalt": ("#212221", "#746D65", "#55524B", 0.93),
    "pavement": ("#4F4C46", "#B7AA9A", "#9C9384", 0.93),
    "stucco": ("#7F7663", "#CEBB9A", "#D8C7A6", 0.98),  # a wall facing the sun barely feels the fill cut
    "skin": ("#54321E", "#815234", "#8A5A3B", 0.97),
    "shirt": ("#92928C", "#E9DEC7", "#E4DFD2", 0.97),
    "denim": ("#192E4A", "#354559", "#3F5675", 0.97),
}

print("%-10s %-8s %-8s %-8s -> new albedo" % ("material", "albedo", "rendered", "target"))
for name, (alb, meas, tgt, f) in ROWS.items():
    a = h2r(alb)
    m = pre_grade(h2r(meas))
    t = pre_grade(h2r(tgt))
    new = []
    for i in range(3):
        pred = lin1(m[i]) * f
        want = lin1(t[i])
        cur = lin1(a[i])
        v = cur * (want / pred if pred > 1e-6 else 1.0)
        new.append(srgb1(v))
    print("%-10s #%02X%02X%02X   %-8s %-8s -> %s  (%.3f %.3f %.3f)" % (name, *a, meas, tgt, r2h(new), *[c / 255 for c in new]))

# unlit sky cards: exact pre-grade colours, no lighting in the way
for name, h in (("skyUp", "#5C8FC4"), ("skyMid", "#7E9FC4"), ("skyMid2", "#A6BEC9"), ("skyHorizon", "#C6D3D6")):
    print("%-11s %s -> card %s" % (name, h, r2h(pre_grade(h2r(h)))))
