#!/workspace/venv/bin/python
"""The camera path, sampled as raea/render does, plus clearance and framing maths.

The keys are parsed from src/camera.ts (one source of truth) and the boxes from a scene export
(`raea scene export edit.tsx --frame 0 -o DIR`), so the clearance gate tests the geometry that is actually drawn,
including rotated boxes (their eight corners are transformed and boxed). If the export is missing, the bunker's
axis-aligned box specs are parsed from src/bunker.ts by evaluating the exported constants.
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
TOTAL = 900
ASPECT = 720 / 1280
HERO_HEIGHT = 1.8231
HERO = (-0.30, 0.58, 0.78)  # the soldier's chest


def parse_keys():
    text = (ROOT / "src/camera.ts").read_text()
    keys = []
    for m in re.finditer(
        r"\{ at: (\d+), pos: \[([-\d.,\s]+)\](?: as Vec3)?, look: \[([-\d.,\s]+)\]", text
    ):
        at = int(m.group(1))
        pos = tuple(float(v) for v in m.group(2).split(","))
        look = tuple(float(v) for v in m.group(3).split(","))
        keys.append((at, pos, look))
    if not keys:
        raise SystemExit("camera_path: no keys parsed from src/camera.ts")
    fov = re.search(r"FOV_DEG = ([\d.]+)", text)
    return keys, float(fov.group(1)) if fov else 42.0


KEYS, FOV = parse_keys()
TAN_HALF = math.tan(math.radians(FOV / 2))


def _eval_ts(expr, consts):
    expr = expr.strip()
    for name, v in sorted(consts.items(), key=lambda kv: -len(kv[0])):
        expr = re.sub(rf"\b{name}\b", repr(v), expr)
    return float(eval(expr, {"__builtins__": {}}, {}))


def parse_bunker_boxes():
    text = (ROOT / "src/bunker.ts").read_text()
    head = text.split("export const BUNKER_BOXES")[0]
    consts = {}
    # simple numeric exports, in file order (some derive from earlier ones)
    for m in re.finditer(r"export const (\w+) = ([^;]+);", head):
        name, expr = m.group(1), m.group(2)
        if name in consts:
            continue
        try:
            consts[name] = _eval_ts(expr, consts)
        except Exception:
            pass
    body = text.split("export const BUNKER_BOXES")[1]
    boxes = []
    for m in re.finditer(
        r'box\(\s*"([\w-]+)",\s*\[([^\]]+)\],\s*\[([^\]]+)\]', body
    ):
        name = m.group(1)
        lo = [_eval_ts(v, consts) for v in m.group(2).split(",")]
        hi = [_eval_ts(v, consts) for v in m.group(3).split(",")]
        if len(lo) != 3 or len(hi) != 3:
            continue
        boxes.append(
            (name, min(lo[0], hi[0]), min(lo[1], hi[1]), min(lo[2], hi[2]),
             max(lo[0], hi[0]), max(lo[1], hi[1]), max(lo[2], hi[2]))
        )
    return boxes


def scene_boxes():
    """Boxes from the scene export, if it exists: the geometry actually drawn, rotations included."""
    path = ROOT / "workprint/scene/scene.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    parts = data.get("parts") or data.get("nodes") or []
    boxes = []
    for p in parts:
        if p.get("shape") not in ("Cuboid", "box") and p.get("kind") not in ("Cuboid", "box"):
            continue
        size = p.get("half") or p.get("half_size") or p.get("halfSize")
        pos = p.get("position") or p.get("translation") or (p.get("transform") or {}).get("translation")
        if not size or not pos:
            continue
        rot = p.get("rotation") or (p.get("transform") or {}).get("rotation") or [0, 0, 0]
        if len(rot) == 4:
            rot = quat_to_euler(rot)
        cx, cy, cz = pos
        hx, hy, hz = size
        pts = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    x, y, z = sx * hx, sy * hy, sz * hz
                    x, y, z = rotate_xyz(x, y, z, rot)
                    pts.append((cx + x, cy + y, cz + z))
        lo = [min(pt[i] for pt in pts) for i in range(3)]
        hi = [max(pt[i] for pt in pts) for i in range(3)]
        boxes.append((p.get("name", "part"), lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]))
    return boxes or None


def quat_to_euler(q):
    x, y, z, w = q
    m02 = 2 * (x * z + w * y)
    m12 = 2 * (y * z - w * x)
    m22 = 1 - 2 * (x * x + y * y)
    m01 = 2 * (x * y - w * z)
    m00 = 1 - 2 * (y * y + z * z)
    ay = math.asin(max(-1, min(1, m02)))
    if math.hypot(m12, m22) < 1e-7:
        return (math.atan2(2 * (y * z + w * x), 1 - 2 * (x * x + z * z)), ay, 0.0)
    return (math.atan2(-m12, m22), ay, math.atan2(-m01, m00))


def rotate_xyz(x, y, z, r):
    rx, ry, rz = r
    cx, sx = math.cos(rx), math.sin(rx)
    y, z = y * cx - z * sx, y * sx + z * cx
    cy, sy = math.cos(ry), math.sin(ry)
    x, z = x * cy + z * sy, -x * sy + z * cy
    cz, sz = math.cos(rz), math.sin(rz)
    return x * cz - y * sz, x * sz + y * cz, z


BOXES = scene_boxes() or parse_bunker_boxes()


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


def project(p, cam_pos, look, fov=FOV):
    """Where a world point lands in a 720x1280 frame: (x_px, y_px, depth_m)."""
    fx, fy, fz = look[0] - cam_pos[0], look[1] - cam_pos[1], look[2] - cam_pos[2]
    fl = math.hypot(fx, fy, fz)
    f = (fx / fl, fy / fl, fz / fl)
    # right = f x up(0,1,0)
    r = (f[2] * 1 - 0, 0 - 0, -(f[0] * 1))  # (fz, 0, -fx)
    rl = math.hypot(*r)
    r = (r[0] / rl, r[1] / rl, r[2] / rl)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    d = (p[0] - cam_pos[0], p[1] - cam_pos[1], p[2] - cam_pos[2])
    z = d[0] * f[0] + d[1] * f[1] + d[2] * f[2]
    x = d[0] * r[0] + d[1] * r[1] + d[2] * r[2]
    y = d[0] * u[0] + d[1] * u[1] + d[2] * u[2]
    tanv = math.tan(math.radians(fov) / 2)
    xp = 360 + (x / (z * tanv * ASPECT)) * 360
    yp = 640 - (y / (z * tanv)) * 640
    return xp, yp, z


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
        print(f"boxes: {len(BOXES)}")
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
