#!/workspace/venv/bin/python
"""The camera path, exactly as raea/render/src/camera/path.ts samples it, plus clearance and framing maths.

Keys are mirrored from src/camera.ts (same numbers, same order). Bunker boxes mirror src/bunker.ts.
"""
import math

FPS = 30
TOTAL = 900
FOV = 42.0
TAN_HALF = math.tan(math.radians(FOV / 2))
HERO_HEIGHT = 1.8231
ASPECT = 720 / 1280

# --- keys: (at, pos, look) -----------------------------------------------------------------------------------
KEYS = [
    (0, (8.4, 2.15, -9.4), (-0.3, 1.18, 0.06)),
    (150, (7.55, 2.05, -8.3), (-0.3, 1.16, 0.06)),
    (300, (6.2, 1.9, -6.3), (-0.3, 1.16, 0.06)),
    (450, (5.3, 1.8, -3.6), (-0.3, 1.15, 0.1)),
    (525, (6.30, 1.92, -0.60), (2.30, 1.30, 5.00)),
    (600, (4.70, 1.82, 2.20), (2.30, 1.35, 4.90)),
    (665, (2.90, 1.72, 4.75), (0.20, 1.28, 2.60)),
    (750, (1.40, 1.60, 4.20), (-0.30, 1.15, 1.10)),
    (899, (0.90, 1.50, 3.55), (-0.30, 1.10, 0.60)),
]

# --- bunker boxes (mirror of src/bunker.ts) -----------------------------------------------------------------
outerW, outerH, depth, wallT = 4.6, 2.9, 12.0, 0.40
slitW, slitH, sillY, slitX = 0.55, 0.14, 1.02, -0.30
slitOuterT, slitInnerW, slitInnerH = 0.16, 0.95, 0.42
halfW, halfWIn = outerW / 2, outerW / 2 - wallT
roofY, floorY, floorSlabY = 2.50, -0.32, -0.42
doorZ0, doorZ1, doorTopY = 3.60, 5.20, 2.20
slitY0, slitY1 = sillY, sillY + slitH
slitYMid = (slitY0 + slitY1) / 2
slitX0, slitX1 = slitX - slitW / 2, slitX + slitW / 2
bX0, bX1 = slitX - slitInnerW / 2, slitX + slitInnerW / 2
bY0, bY1 = slitYMid - slitInnerH / 2, slitYMid + slitInnerH / 2


def box(name, lo, hi):
    return (name, min(lo[0], hi[0]), min(lo[1], hi[1]), min(lo[2], hi[2]),
            max(lo[0], hi[0]), max(lo[1], hi[1]), max(lo[2], hi[2]))


BOXES = [
    box("front-jamb-left", (-halfW, floorSlabY, 0), (-0.70, outerH, slitOuterT)),
    box("front-jamb-right", (0.10, floorSlabY, 0), (halfW, outerH, slitOuterT)),
    box("front-sill", (-0.70, floorSlabY, 0), (0.10, 0.94, slitOuterT)),
    box("front-lintel", (-0.70, 1.24, 0), (0.10, outerH, slitOuterT)),
    box("slit-plate-left", (-0.70, 0.94, slitOuterT), (slitX0, 1.24, 0.24)),
    box("slit-plate-right", (slitX1, 0.94, slitOuterT), (0.10, 1.24, 0.24)),
    box("slit-plate-top", (slitX0, slitY1, slitOuterT), (slitX1, 1.24, 0.24)),
    box("slit-plate-bottom", (slitX0, 0.94, slitOuterT), (slitX1, slitY0, 0.24)),
    box("front-inner-jamb-left", (-halfW, floorSlabY, 0.24), (bX0, outerH, wallT)),
    box("front-inner-jamb-right", (bX1, floorSlabY, 0.24), (halfW, outerH, wallT)),
    box("front-inner-sill", (bX0, floorSlabY, 0.24), (bX1, bY0, wallT)),
    box("front-inner-lintel", (bX0, bY1, 0.24), (bX1, outerH, wallT)),
    box("wall-left", (-halfW, floorSlabY, 0), (-halfWIn, outerH, depth)),
    box("wall-right-front", (halfWIn, floorSlabY, 0), (halfW, outerH, doorZ0)),
    box("wall-right-rear", (halfWIn, floorSlabY, doorZ1), (halfW, outerH, depth)),
    box("wall-right-door-lintel", (halfWIn, doorTopY, doorZ0), (halfW, outerH, doorZ1)),
    box("wall-rear-left", (-halfW, floorSlabY, depth - wallT), (-0.90, outerH, depth)),
    box("wall-rear-right", (0.90, floorSlabY, depth - wallT), (halfW, outerH, depth)),
    box("wall-rear-sill", (-0.90, floorSlabY, depth - wallT), (0.90, 1.96, depth)),
    box("wall-rear-lintel", (-0.90, 2.60, depth - wallT), (0.90, outerH, depth)),
    box("vent-rear", (-0.90, 1.96, depth - wallT - 0.02), (0.90, 2.60, depth - wallT + 0.02)),
    box("roof", (-halfW, roofY, 0), (halfW, outerH, depth)),
    box("coping-front", (-halfW - 0.06, outerH, -0.10), (halfW + 0.06, outerH + 0.10, 0.10)),
    box("floor", (-halfWIn, floorSlabY, wallT), (halfWIn, floorY, depth - wallT)),
    box("entry-step", (halfWIn, floorY, doorZ0), (halfW, 0, doorZ1)),
    box("door-frame-front", (halfWIn, floorSlabY, doorZ0 - 0.07), (halfW + 0.03, doorTopY, doorZ0)),
    box("door-frame-rear", (halfWIn, floorSlabY, doorZ1), (halfW + 0.03, doorTopY, doorZ1 + 0.07)),
    box("door-frame-head", (halfWIn, doorTopY, doorZ0), (halfW + 0.03, doorTopY + 0.08, doorZ1)),
    box("inner-joint-1", (-halfWIn, 0.60, 0.402), (halfWIn, 0.608, 0.412)),
    box("inner-joint-2", (-halfWIn, 1.62, 0.402), (halfWIn, 1.628, 0.412)),
    box("inner-joint-3", (-halfWIn, 2.24, 0.402), (halfWIn, 2.248, 0.412)),
    box("inner-joint-v1", (-1.55, floorY, 0.402), (-1.542, roofY, 0.412)),
    box("inner-joint-v2", (1.15, floorY, 0.402), (1.158, roofY, 0.412)),
    box("rib-left-1", (-halfWIn, 0, 2.90), (-halfWIn + 0.12, roofY, 3.10)),
    box("rib-left-2", (-halfWIn, 0, 6.40), (-halfWIn + 0.12, roofY, 6.60)),
    box("rib-left-3", (-halfWIn, 0, 9.80), (-halfWIn + 0.12, roofY, 10.00)),
    box("rib-right-1", (halfWIn - 0.12, 0, 5.60), (halfWIn, roofY, 5.80)),
    box("rib-right-2", (halfWIn - 0.12, 0, 7.90), (halfWIn, roofY, 8.10)),
    box("rib-right-3", (halfWIn - 0.12, 0, 10.60), (halfWIn, roofY, 10.80)),
    box("beam-1", (-halfWIn, roofY - 0.16, 3.55), (halfWIn, roofY, 3.80)),
    box("beam-2", (-halfWIn, roofY - 0.16, 6.55), (halfWIn, roofY, 6.80)),
    box("beam-3", (-halfWIn, roofY - 0.16, 9.35), (halfWIn, roofY, 9.60)),
    box("joint-front-1", (-2.05, 0.02, -0.012), (-2.03, outerH - 0.02, 0.0)),
    box("joint-front-2", (1.55, 0.02, -0.012), (1.57, outerH - 0.02, 0.0)),
    box("joint-front-3", (-halfWIn, 1.55, -0.012), (halfW, 1.57, 0.0)),
    box("joint-side-1", (halfW, 0.02, 5.20), (halfW + 0.012, outerH - 0.02, 5.22)),
    box("joint-side-2", (halfW, 0.02, 8.90), (halfW + 0.012, outerH - 0.02, 8.92)),
]

HERO = (-0.30, 0.58, 0.78)  # the soldier's chest


def knots():
    ks = []
    for (at, pos, look) in KEYS:
        ks.append({"t": at, "v": [pos[0], pos[1], pos[2], look[0], look[1], look[2], FOV], "still": False})
    ks[0]["still"] = True
    ks[-1]["still"] = True
    vel = []
    for i, k in enumerate(ks):
        if k["still"] or i == 0 or i == len(ks) - 1:
            vel.append([0.0] * 7)
            continue
        a, b, n = ks[i - 1], ks[i], ks[i + 1]
        h0, h1 = b["t"] - a["t"], n["t"] - b["t"]
        row = []
        for c in range(7):
            d0 = (b["v"][c] - a["v"][c]) / h0
            d1 = (n["v"][c] - b["v"][c]) / h1
            if d0 * d1 <= 0:
                row.append(0.0)
                continue
            m = (h1 * d0 + h0 * d1) / (h0 + h1)
            cap = 3 * min(abs(d0), abs(d1))
            row.append(math.copysign(min(abs(m), cap), m))
        vel.append(row)
    return ks, vel


def at(frame, ks, vel):
    if frame <= ks[0]["t"]:
        return ks[0]["v"][:3], ks[0]["v"][3:6]
    if frame >= ks[-1]["t"]:
        return ks[-1]["v"][:3], ks[-1]["v"][3:6]
    lo, hi = 0, len(ks) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ks[mid]["t"] <= frame:
            lo = mid
        else:
            hi = mid
    a, b = ks[lo], ks[hi]
    h = b["t"] - a["t"]
    s = (frame - a["t"]) / h
    s2, s3 = s * s, s * s * s
    h00 = 2 * s3 - 3 * s2 + 1
    h10 = s3 - 2 * s2 + s
    h01 = -2 * s3 + 3 * s2
    h11 = s3 - s2
    out = [h00 * a["v"][c] + h10 * h * vel[lo][c] + h01 * b["v"][c] + h11 * h * vel[hi][c] for c in range(7)]
    return tuple(out[:3]), tuple(out[3:6])


def aabb_distance(p, b):
    total = 0.0
    for i in range(3):
        v, lo, hi = p[i], b[1 + i], b[4 + i]
        if v < lo:
            total += (lo - v) ** 2
        elif v > hi:
            total += (v - hi) ** 2
    return math.sqrt(total)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])


def analyse(verbose=True):
    ks, vel = knots()
    pos, hero, clear = [], [], []
    for f in range(TOTAL):
        p, look = at(f, ks, vel)
        pos.append(p)
        hero.append(HERO_HEIGHT / (2 * dist(p, HERO) * TAN_HALF))
        best = (1e9, "")
        for b in BOXES:
            d = aabb_distance(p, b)
            if d < best[0]:
                best = (d, b[0])
        clear.append(best)

    steps = [dist(pos[i + 1], pos[i]) for i in range(TOTAL - 1)]
    min_clear = min(clear)
    min_clear_f = clear.index(min_clear)
    beat_hero = []
    for f in (15, 165, 315, 465, 615, 885):
        beat_hero.append((f, hero[f], dist(pos[f], HERO)))

    # raea's own lurch rule: speed 3 frames either side of each inner key
    lurch = []
    for i, (k, _) in enumerate(zip(KEYS, vel)):
        if i == 0 or i == len(KEYS) - 1:
            continue
        a = dist(pos[k[0] - 3], pos[k[0] - 2]) if k[0] >= 4 else 0
        b = dist(pos[k[0] + 3], pos[k[0] + 4]) if k[0] < TOTAL - 5 else 0
        peak = max(steps)
        if min(a, b) > 0 and max(a, b) / min(a, b) >= 2 and max(a, b) > 0.01 * peak:
            lurch.append((k[0], round(a, 4), round(b, 4), round(max(a, b) / min(a, b), 2)))

    if verbose:
        print(f"min clearance {min_clear[0]:.3f} m ({min_clear[1]}) at frame {min_clear_f}")
        print(f"max step {max(steps):.4f} m/frame, mean {sum(steps)/len(steps):.4f}")
        print("hero fractions:", [(f, round(h * 100, 1), round(d, 1)) for f, h, d in beat_hero])
        print("hero range", round(min(hero) * 100, 1), round(max(hero) * 100, 1))
        print("lurch at keys:", lurch)
        print("clearance under 0.40:", [(f, round(c[0], 3), c[1]) for f, c in enumerate(clear) if c[0] < 0.40][:8])
        print("closest to hero:", round(min(dist(p, HERO) for p in pos), 2))
    return {"min_clear": min_clear, "steps": steps, "hero": hero, "lurch": lurch, "clear": clear, "pos": pos}


if __name__ == "__main__":
    analyse()
