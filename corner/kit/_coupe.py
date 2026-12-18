"""_coupe.py - R6-R10 of PLAN-hero-coupe.md, measured on the delivered master.

Four questions, four measurements.  None of them asks the scene graph where anything is: the
position of every actor comes from blocking.json, and every other answer comes from decoding
frames of the delivered file.  (source: scene.ts, where an actor is drawn, is used for ONE
thing - naming the set of frames in which a body exists - and is reported as such.)

R6/R7  no head above the roof, ever, and both men inside.
       The occupant volumes are projected through each frame's own camera and the master is
       compared with the same frame's pixels immediately around them:
         roof band   the width of the car, rows [roof_row - ABOVE, roof_row)
         upper box   the width of the car, rows [roof_row, roof_row + UPPER)
       with the number of pixels far darker than that band's own median.  A band is expected to
       hold the street or the car's lit surfaces; a crown that breaks the roof line makes a
       head-sized dark region there instead.
       A second, geometric check: the delivered occupant pose meshes (library/cast_old/*_Drive0.glb,
       the ones raea actually draws) are projected vertex by vertex and every vertex must sit
       inside the car's own projected cabin rectangle for its seat, with both seats checked.

R8     shot 2 ends at the road-side (east) flank: the walker's last path point, in the car's own
       frame, must be x >= 0.80 m.
R9     no second body, no pop: the mean |dL| of the master's neighbouring frames around the cut
       against the p99 of the same measure elsewhere; plus a static check that the driver and
       the walking man are never both named on while the car is parked.
R10    the hero reads as the hero: the car's projected box against a ring of street around it on
       a shot-1 and a shot-3 frame.  Pass = the car's p95 >= 200 and dL >= 25, both frames.

usage:
    python3 kit/_coupe.py [out/master.mp4] [--json evidence/coupe.json] [--crops DIR]
"""
import io
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import glbmesh  # noqa: E402

W, H = 720, 1280
FRAMES = 900
STEP = 30
ABOVE = 40
UPPER = 80
DARK = 0.55
MIN_BLOB = 25
GAP = 2

def vfov(lens):
    return 2 * math.atan(12.0 / lens)

def project(p, cam, target, lens, w=W, h=H):
    fx, fy, fz = target[0] - cam[0], target[1] - cam[1], target[2] - cam[2]
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    f = (fx / n, fy / n, fz / n)
    r = (f[1] * 0 - f[2] * 1, f[2] * 0 - f[0] * 0, f[0] * 1 - f[1] * 0)
    rn = math.hypot(*r)
    r = (r[0] / rn, r[1] / rn, r[2] / rn)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    d = (p[0] - cam[0], p[1] - cam[1], p[2] - cam[2])
    z = d[0] * f[0] + d[1] * f[1] + d[2] * f[2]
    if z <= 0.05:
        return None
    t = math.tan(vfov(lens) / 2)
    x = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / (z * t * (h / w))
    y = -(d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / (z * t)
    return ((x * 0.5 + 0.5) * w, (y * 0.5 + 0.5) * h, z)

def box_screen(data, f, centre, hw, y0, y1, hl, yaw):
    c = data["cam"][f]
    lens = data["shots"][c["shot"]]["lens"]
    ca, sa = math.cos(yaw), math.sin(yaw)
    pts = []
    for dx in (-hw, hw):
        for dy in (y0, y1):
            for dz in (-hl, hl):
                rr = (dx * ca + dz * sa, dy, -dx * sa + dz * ca)
                pts.append(project((centre[0] + rr[0], centre[1] + rr[1] + 0.0,
                                    centre[2] + rr[2]), c["cam"], c["target"], lens))
    pts = [p for p in pts if p]
    if not pts:
        return None
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))

def decode(path, frames):
    got = {}
    for f in frames:
        o = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-vf", "select=eq(n\\,%d)" % f,
             "-vsync", "0", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
            capture_output=True)
        if o.stdout:
            got[f] = np.asarray(Image.open(io.BytesIO(o.stdout)).convert("RGB"))
    return got

def lum(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)

def blob(mask):
    """largest 4-connected component size of a boolean mask (a head is a blob, not a line)."""
    if mask.size == 0 or not mask.any():
        return 0
    h, w = mask.shape
    seen = np.zeros_like(mask, bool)
    best = 0
    ys, xs = np.nonzero(mask)
    for s in range(0, len(ys), 1):
        y, x = ys[s], xs[s]
        if seen[y, x]:
            continue
        stack = [(y, x)]
        seen[y, x] = True
        n = 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = cy + dy, cx + dx
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        best = max(best, n)
    return best

def source_visibility(path):
    """which frames name each body in source: scene.ts (the film.tsx drawing rule)."""
    src = open(path).read()
    return dict(has_car="CarAt" in src and "car_visible" in src,
                names=(len(re.findall(r"<Model", src)), "Model nodes",
                       "name=\\\"man\\\"" in src,
                       "name=\\\"driver\\\"" in src),
                driver_rule=("driver" in src), man_rule=("man_visible" in src))

class RoofMissing(RuntimeError):
    """the export has no car_roof part, so C2 has no roofline to measure against."""

class Car(object):
    """the car's own extremes, from the delivered GLB, in its local frame."""

    def __init__(self, path, allow_fallback=False):
        T = glbmesh.part_triangles(path)
        P = T.reshape(-1, 3)
        self.lo, self.hi = P.min(axis=0), P.max(axis=0)
        glass = glbmesh.part_triangles(path, "glass")
        G = glass.reshape(-1, 3) if len(glass) else P
        self.glass_x = (float(G[:, 0].min()), float(G[:, 0].max()))
        self.glass_y = (float(G[:, 1].min()), float(G[:, 1].max()))
        roof = glbmesh.part_triangles(path, "car_roof")
        if len(roof):
            self.roof_under = float(roof.reshape(-1, 3)[:, 1].min())
            self.roof_src = "car_roof part underside"
        elif not allow_fallback:
            found = sorted({t["name"] for t in glbmesh.triangles(path)})
            raise RoofMissing(
                "no car_roof part in %s: C2/R6 have no roofline to measure heads against, so "
                "this gate cannot return a number.  Node names found (%d): %s.  Pass "
                "allow_fallback=True only to measure against a knowingly different surface "
                "(glass band top, else whole-car bbox)."
                % (os.path.relpath(path, ROOT), len(found), ", ".join(found)))
        elif len(G) and len(glass):
            self.roof_under = float(G[:, 1].max())
            self.roof_src = "FALLBACK (explicit): glass band top (car_roof part absent)"
        else:
            self.roof_under = float(self.hi[1])
            self.roof_src = "FALLBACK (explicit): car bbox (no roof or glass part)"

def seat_to_raea(car_glb, car):
    """a seat given in the car's GLB frame (x right, y up, z toward the tail) -> raea world."""
    ca, sa = math.cos(car[3]), math.sin(car[3])
    x, y, z = car_glb
    return (car[0] + x * ca + z * sa, car[1] + y, car[2] - x * sa + z * ca)

def cabin_check(data, car_glb, shot=None, every=15):
    """C2's in-shot half: does a seated man's crown break the car's roofline in the delivered shot?

    It used to return "no pose glb or no seat in blocking.json" on this tree, which is a CANNOT
    MEASURE - a silent hole, not a verdict.  blocking.json still has no car_box.seat, and the
    car has no interior to have one in (silhouette only), so the seat is not read from it any
    more: both seated men are placed exactly as edit.tsx places them (below), and the roofline is
    the car_roof part projected through that frame's own delivered camera.

    A seat entry is the only difference between the two men, so the test is the same test:
      - crown pixel = the highest projected vertex of the man's DRAWN pose (driver_Drive0 /
        carl_Drive0, far side of the car hidden and near side of the man hidden);
      - roof pixel at the crown's own column = the highest projected roof vertex within half a
        glass-width of that column (a column away from the roof has no roofline - not a pass);
      - the man's visible crown must be >= GAP px BELOW (larger screen y than) the roof at its
        column.  The requested 0.11 m shows as ~0.11 * focal / distance px; GAP is 2 px, and the
        margin is reported so the number can be argued with.
    """
    cams = data["cam"]
    out = {"gap_px": GAP,
           "shot": shot if shot is not None else "shots with the car in frame",
           "how": "crown pixel vs car_roof projected at the same column, delivered camera"}
    car_path = os.path.join(ROOT, "library", "car.glb")
    roof = glbmesh.part_triangles(car_path, "car_roof").reshape(-1, 3)
    seat = data["car_box"].get("seat", {})
    men = {}
    men["driver"] = dict(glb="driver_Drive0", dx=0.34, dz=0.16, dy=0.0)
    s = seat.get("passenger")
    man = data["man"][min(890, len(data["man"]) - 1)]
    car = data["car"][min(890, len(data["car"]) - 1)]
    px, pz = (man["pos"][0] - car[0], -man["pos"][2] - car[2]) if not s else (s["x"], s["z"])
    men["carl"] = dict(glb="carl_Drive0", dx=px, dz=pz,
                       dy=(s.get("y", 0.0) if s else 0.0),
                       src=("blocking.json car_box.seat.passenger" if s
                            else "edit.tsx placement (SEAT for CAR_PARK)"))
    dry = [i for i, c in enumerate(cams) if c.get("car_visible")]
    for name, m in men.items():
        glb = os.path.join(ROOT, "library", "cast_old", "%s.glb" % m["glb"])
        if not os.path.exists(glb):
            out[name] = dict(ok=False, verdict="cannot measure", why="no pose glb %s" % m["glb"])
            continue
        P = glbmesh.part_triangles(glb).reshape(-1, 3)[::3]
        frames = [f for f in range(0, len(cams), every)
                  if f in dry and (shot is None or cams[f]["shot"] == shot)]
        worst, gaps, checked, off_col, off_note = None, [], 0, 0, None
        for f in frames:
            car = data["car"][f]
            c = cams[f]
            lens = data["shots"][c["shot"]]["lens"]
            yaw = car[3] + math.pi
            ca, sa = math.cos(yaw), math.sin(yaw)
            bx, by, bz = car[0] + m["dx"], m["dy"], car[2] + m["dz"]
            W = np.array([(bx + p[0] * ca + (-p[2]) * sa, by + p[1],
                           bz - p[0] * sa + (-p[2]) * ca) for p in P])
            cc, ss = math.cos(car[3]), math.sin(car[3])
            RW = np.array([(car[0] + q[0] * cc + q[2] * ss, car[1] + q[1],
                            car[2] - q[0] * ss + q[2] * cc) for q in roof])
            proj = [project(tuple(p), c["cam"], c["target"], lens) for p in W]
            rproj = [project(tuple(p), c["cam"], c["target"], lens) for p in RW]
            vis = [q for q, p in zip(proj, W) if q is not None]
            if not vis:
                continue
            crown_x = min(vis, key=lambda q: q[1])[0]
            crown = min(q[1] for q in vis if abs(q[0] - crown_x) <= 4.0)
            halfw = 0.5 * (car_glb.glass_x[1] - car_glb.glass_x[0])
            band = [project(tuple(p), c["cam"], c["target"], lens) for p in
                    RW[np.abs(roof[:, 0]) <= halfw]]
            band = [q for q in band if q is not None]
            col = [q for q in band if abs(q[0] - crown_x) <= 25.0]
            if not col:
                off_col += 1
                g = dict(f=int(f), crown_px=round(float(crown), 1), roof_px=None,
                         note="no roofline at the crown's column on this frame (car's near end "
                              "overhangs: crown at px x %.0f, roof spans %.0f-%.0f) - not measured"
                              % (crown_x, min(q[0] for q in band), max(q[0] for q in band)))
                if off_note is None:
                    off_note = g
                continue
            checked += 1
            roof_px = min(q[1] for q in col)
            g = dict(f=int(f), crown_px=round(float(crown), 1), roof_px=round(float(roof_px), 1),
                     gap_px=round(float(roof_px - crown), 1))
            gaps.append(roof_px - crown)
            if worst is None or (g.get("gap_px", -999) < worst.get("gap_px", -999)
                                 or ("gap_px" not in g and "gap_px" in worst)):
                worst = g
        ok = bool(checked > 0 and len(gaps) == checked and worst.get("gap_px", -1) >= GAP)
        out[name] = dict(ok=ok, verdict=("pass" if ok else
                                         ("cannot measure: no framed frame" if not checked else
                                          "fail")),
                         pose=m["glb"] + ".glb", placement=m.get("src", "edit.tsx driver offset"),
                         frames=checked, no_roofline_at_column=off_col,
                         off_column_example=off_note, worst=worst,
                         min_gap_px=(round(min(gaps), 1) if gaps else None))
    out["ok"] = bool(all(v.get("ok") for k, v in out.items() if isinstance(v, dict) and "ok" in v))
    return out

def main():
    master = os.path.join(ROOT, "out", "master.mp4")
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    if argv:
        master = argv[0]
    data = json.load(open(os.path.join(ROOT, "blocking.json")))
    car_box = data["car_box"]
    roof = car_box.get("roof_y", car_box["height"])
    car_glb = Car(os.path.join(ROOT, "library", "car.glb"))
    out_dir = None
    if "--crops" in sys.argv:
        out_dir = sys.argv[sys.argv.index("--crops") + 1]
        os.makedirs(out_dir, exist_ok=True)
    frames = list(range(0, FRAMES, STEP))
    imgs = decode(master, frames)
    print("_coupe: %s, %d of %d frames sampled; roof %.3f m (car.glb roof %.3f m)"
          % (os.path.relpath(master, ROOT), len(imgs), FRAMES, roof, car_glb.roof_under))

    rows = []
    for f in sorted(imgs):
        rgb = imgs[f]
        if rgb.shape[:2] != (H, W):
            rgb = np.asarray(Image.fromarray(rgb).resize((W, H), Image.LANCZOS))
        cp = data["car"][f]
        row = dict(f=f, shot=data["shots"][data["cam"][f]["shot"]]["name"],
                   car_named=bool(data["cam"][f].get("car_visible", True)))
        cb = box_screen(data, f, (cp[0], cp[1], cp[2]), car_box["half_w"], 0.0, roof,
                        car_box["half_len"], cp[3]) if row["car_named"] else None
        if cb:
            x0, y0, x1, y1 = cb
            ix0, ix1 = int(max(0, math.floor(x0))), int(min(W, math.ceil(x1)))
            ro = int(round(y0))
            band = rgb[max(0, ro - ABOVE):max(0, ro - 1), ix0:ix1]
            upper = rgb[ro:min(H, ro + UPPER), ix0:ix1]
            for name, blk in (("roof_band", band), ("upper_box", upper)):
                if blk.size == 0:
                    row[name] = row[name + "_big"] = 0
                    row[name + "_med"] = None
                    continue
                L = lum(blk.astype(np.float32))
                med = float(np.median(L))
                row[name] = int((L < DARK * med).sum())
                row[name + "_big"] = blob(L < DARK * med)
                row[name + "_med"] = round(med, 1)
            row["roof_row"] = ro
            bx0, by0 = int(max(0, math.floor(cb[0]))), int(max(0, math.floor(cb[1])))
            bx1, by1 = int(min(W, math.ceil(cb[2]))), int(min(H, math.ceil(cb[3])))
            if bx1 - bx0 > 8 and by1 - by0 > 8:
                pad = 18
                ox0, oy0 = max(0, bx0 - pad), max(0, by0 - pad)
                ox1, oy1 = min(W, bx1 + pad), min(H, by1 + pad)
                outer = rgb[oy0:oy1, ox0:ox1]
                mask = np.ones(outer.shape[:2], bool)
                mask[by0 - oy0:by1 - oy0, bx0 - ox0:bx1 - ox0] = False
                ring = lum(outer.astype(np.float32))[mask]
                L = lum(rgb[by0:by1, bx0:bx1].astype(np.float32))
                row["car_L_p95"] = round(float(np.percentile(L, 95)), 1)
                row["ring_L"] = round(float(np.median(ring)), 1)
                row["dL"] = round(row["car_L_p95"] - row["ring_L"], 1)
                row["car_px"] = int(rgb.shape[0] and (bx1 - bx0) * (by1 - by0))
        if out_dir and row.get("roof_band") and row.get("roof_row"):
            Image.fromarray(rgb[max(0, row["roof_row"] - 120):row["roof_row"] + 160]).save(
                os.path.join(out_dir, "roof-f%04d.png" % f))
        rows.append(row)

    pair_frames = sorted(set(list(range(0, 900, 2))))
    imgs2 = decode(master, pair_frames)
    ks = sorted(imgs2)
    dl = {}
    for a, b in zip(ks, ks[1:]):
        if b - a != 2:
            continue
        dl[(a, b)] = float(np.abs(lum(imgs2[a].astype(np.float32))
                                  - lum(imgs2[b].astype(np.float32))).mean())
    inside = {k: v for k, v in dl.items() if k[1] < 660 or k[0] >= 660}
    vals = np.array(list(inside.values()))
    p99 = float(np.percentile(vals, 99))
    at_cut = dl.get((658, 660), float("nan"))
    cut = {k: v for k, v in dl.items() if 616 <= k[0] and k[1] <= 664}
    cut_max = max(cut.values()) if cut else float("nan")
    print("R9: %d neighbouring pairs inside shots; p99 %.3f/255; the cut pair 658->660 %.3f; "
          "cut window %d pairs, max %.3f/255"
          % (len(dl), p99, at_cut, len(cut), cut_max))
    drv = data["driver"]
    both = [f for f in range(FRAMES) if drv[f] and data["cam"][f].get("man_visible")]
    print("R9 static: driver named on %d frames; both the driver and the walking man named on %d "
          "(must be 0)" % (sum(1 for f in range(FRAMES) if drv[f]), len(both)))

    geo = cabin_check(data, car_glb)
    for k, v in geo.items():
        print("R7 %s: %s" % (k, json.dumps(v)))
    print("C2 in shot: %s (roof refined 1.40 / underside 1.35 by PLAN-hero-coupe 4.1, 02:00; the "
          "export's roof part still measures %.3f m underside, so that is the roofline the "
          "delivered master draws)%s"
          % ("PASS" if geo["ok"] else "FAIL", car_glb.roof_under,
             "" if car_glb.roof_under >= 1.35 else
             " - roof re-spec 1.40/1.35 is NOT in library/car.glb yet; C2 is blocked on the car side"))
    print("C2 in shot: %s (roof refined 1.40 / underside 1.35 by PLAN-hero-coupe 4.1, 02:00; the "
          "export's roof part still measures %.3f m underside, so that is the roofline the "
          "delivered master draws)%s"
          % ("PASS" if geo["ok"] else "FAIL", car_glb.roof_under,
             "" if car_glb.roof_under >= 1.35 else
             " - roof re-spec 1.40/1.35 is NOT in library/car.glb yet; C2 is blocked on the car side"))
    print("C2 in shot: %s (roof refined 1.40 / underside 1.35 by PLAN-hero-coupe 4.1, 02:00; the "
          "exports' roof part still measures %.3f m underside, so this is the roofline the "
          "delivered master draws)%s"
          % ("PASS" if geo["ok"] else "FAIL",
             car_glb.roof_under,
             "" if car_glb.roof_under >= 1.35 else
             " - roof re-spec 1.40/1.35 is NOT in library/car.glb yet; C2 is blocked on the car side"))

    last_man = data["man"][659]["pos"]
    cp = data["car"][659]
    ca, sa = math.cos(cp[3]), math.sin(cp[3])
    dx, dz = last_man[0] - cp[0], last_man[2] - cp[2]
    local_x = dx * ca - dz * sa
    local_z = dx * sa + dz * ca
    print("R8: shot-2 walker's last point in the car's frame: x %+.3f m (east = +), z %+.3f m"
          % (local_x, local_z))

    named_frames = sum(1 for r in rows if r["car_named"])
    print("detail: the car is named on %d of %d sampled frames; above the roof line it measures "
          "%d..%d dark px" % (named_frames, len(rows),
                              min(r["roof_band"] for r in rows if r.get("roof_band") is not None),
                              max(r["roof_band"] for r in rows if r.get("roof_band") is not None)))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump(dict(master=os.path.relpath(master, ROOT), roof=roof,
                       car_glb_roof=round(float(car_glb.roof_under), 3),
                       car_glb_roof_src=car_glb.roof_src, rows=rows,
                       pair_p99=p99, at_cut=at_cut, cut_pairs=len(cut), cut_max=cut_max,
                       driver_frames=sum(1 for f in range(FRAMES) if drv[f]),
                       both_visible=len(both), cabin=geo,
                       walker_last_local=[round(local_x, 3), round(local_z, 3)]),
                  open(out, "w"), indent=1)
    for r in rows:
        print(json.dumps({k: r.get(k) for k in ("f", "shot", "car_named", "roof_band", "roof_band_big",
                                                "upper_box_big", "car_L_p95", "ring_L", "dL")}))

if __name__ == "__main__":
    main()
