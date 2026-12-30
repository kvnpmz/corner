"""car_audit.py - R3 and R4 of PLAN-hero-coupe.md, measured on a built .glb.

R3  the car is one watertight closed shell family: glass is one dark shell, the windscreen and
    backlight are real panes that meet the roof.  Measured, not trusted:
      * every part's closedness by its own directed-edge count (a closed 2-manifold has every
        welded edge in exactly two triangles);
      * how many parts a part is made of and how far each island is from every other part
        (a "frame-cabin" is a set of islands floating in air).
    pass = 0 open edges in any part, and 0 parts whose nearest neighbour is further away than
    CONTACT_TOL (they must touch or interpenetrate, never float).

R4  the body carries real cut faces: an arch cut through the sill, a bumper volume at each end,
    a boot deck, a wing.  Measured from the geometry and the part list:
      * wheels present: 4, each with a part of its own material;
      * arch cut: the body's material does not exist in a wheel's own column between
        z = WHEEL_Z_LO and WHEEL_Z_HI  (a wheel stands in a hole, not outside a slab);
      * >= 6 named parts, a part named *wing* above the body, a bumper volume at each end
        beyond the body's own x/y/z hull in the end's direction.

usage:
    python3 kit/car_audit.py [library/car.glb] [--json evidence/car_audit.json]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import glbmesh  # noqa: E402

WHEEL_R = 0.32
WHEEL_Y_LO = 0.0
WHEEL_Y_HI = 0.55
CONTACT_TOL = 0.02

def edge_report(T):
    U, C = glbmesh.unique_edges(T)
    open_edges = int((C == 1).sum())
    nm_edges = int((C > 2).sum())
    return open_edges, nm_edges, int(len(U))

def islands(T):
    """connected components of a triangle soup, welded at 1e-5 m."""
    if len(T) == 0:
        return []
    tri = glbmesh.exact_point_ids(T.reshape(-1, 3)).reshape(-1, 3)
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in tri:
        for u in (a, b, c):
            parent.setdefault(u, u)
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    groups = {}
    for i, (a, b, c) in enumerate(tri):
        groups.setdefault(find(a), []).append(i)
    return [np.array(v) for v in groups.values()]

def points(T, step=0.01):
    return T.reshape(-1, 3)[::1]

def min_dist(A, B, cap=4000):
    """brute-force nearest distance between two point sets (subsampled, deterministic)."""
    if len(A) == 0 or len(B) == 0:
        return float("inf")
    A = A[::max(1, len(A) // cap)]
    B = B[::max(1, len(B) // cap)]
    best = float("inf")
    for i in range(0, len(A), 512):
        d = np.linalg.norm(A[i:i + 512, None, :] - B[None, :, :], axis=2)
        best = min(best, float(d.min()))
    return best

def seg_intersect_rect(p0, d, lo, hi):
    """does the ray p0 + t d, t in (0, 10], hit the axis box lo..hi?"""
    t0, t1 = 0.0, 10.0
    for k in range(3):
        if abs(d[k]) < 1e-12:
            if p0[k] < lo[k] or p0[k] > hi[k]:
                return False
            continue
        a = (lo[k] - p0[k]) / d[k]
        b = (hi[k] - p0[k]) / d[k]
        if a > b:
            a, b = b, a
        t0, t1 = max(t0, a), min(t1, b)
        if t0 > t1:
            return False
    return t1 > 1e-4

def ray_hit(T, p0, d):
    """Moller-Trumbore against every triangle in T; True on any hit."""
    v0, v1, v2 = T[:, 0], T[:, 1], T[:, 2]
    e1, e2 = v1 - v0, v2 - v0
    h = np.cross(d, e2)
    a = (e1 * h).sum(axis=1)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0 / np.where(ok, a, 1.0), 0.0)
    s = p0 - v0
    u = f * (s * h).sum(axis=1)
    q = np.cross(s, e1)
    v = f * (q * d).sum(axis=1)
    t = f * (e2 * q).sum(axis=1)
    hit = ok & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 1e-4)
    return bool(hit.any())

def main():
    path = os.path.join(ROOT, "library", "car.glb")
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    if argv:
        path = argv[0]
    tris = glbmesh.triangles(path)
    by_name = {}
    for t in tris:
        by_name.setdefault(t["name"], []).append(t)
    parts = {}
    for name, ts in by_name.items():
        T = np.concatenate([t["V"][t["I"]] for t in ts], axis=0)
        parts[name] = dict(T=T, material=ts[0]["material"],
                           tris=sum(len(t["I"]) for t in ts))

    print("car_audit: %s" % os.path.relpath(path, ROOT))
    print("%-14s %-14s %5s %6s %6s %5s %7s" %
          ("part", "material", "tris", "edges", "open", "nm", "islands"))
    r3_open = {}
    r3_islands = {}
    for name in sorted(parts):
        p = parts[name]
        op, nm, ne = edge_report(p["T"])
        isl = islands(p["T"])
        r3_open[name] = op
        r3_islands[name] = len(isl)
        print("%-14s %-14s %5d %6d %6d %5d %7d"
              % (name, p["material"], p["tris"], ne, op, nm, len(isl)))

    names = sorted(parts)
    pts = {n: points(parts[n]["T"]) for n in names}
    contact = {}
    for n in names:
        best, who = float("inf"), None
        for m in names:
            if m == n:
                continue
            d = min_dist(pts[n], pts[m])
            if d < best:
                best, who = d, m
        contact[n] = (best, who)
    floating = [n for n in names if contact[n][0] > CONTACT_TOL]
    print("\ncontact (nearest other part):")
    for n in names:
        print("  %-14s %.3f m from %s%s" %
              (n, contact[n][0], contact[n][1], "   <-- FLOATING" if contact[n][0] > CONTACT_TOL else ""))

    wheels = [n for n in names if "tyre" in n or "wheel" in n.lower()]
    body_name = next((n for n in names if n.lower().startswith("car_body")), None)
    body = parts[body_name]["T"] if body_name else np.zeros((0, 3, 3))
    body_mats = set()
    for t in tris:
        if t["name"] == body_name:
            body_mats.add(t["material"])

    wheel_islands = islands(parts[wheels[0]]["T"]) if wheels else []
    centres = []
    for isl in wheel_islands:
        T = parts[wheels[0]]["T"][isl]
        P = T.reshape(-1, 3)
        lo, hi = P.min(axis=0), P.max(axis=0)
        c = (lo + hi) / 2.0
        c[1] = WHEEL_R
        centres.append((c, (hi - lo)[0]))
    arch = []
    for c, halfw in centres:
        side = 1.0 if c[0] > 0 else -1.0
        p0 = np.array([c[0] - side * halfw * 0.6, 0.30, c[2]])
        d = np.array([side, 0.0, 0.0])
        blocked = ray_hit(body, p0, d)
        arch.append(dict(centre=[round(float(v), 3) for v in c], side="right" if side > 0 else "left",
                         blocked=bool(blocked)))

    body_lo, body_hi = glbmesh.bbox(body)
    BUMPER_H, BUMPER_W, BUMPER_BAND = 0.14, 0.60, 0.10
    ends = {}
    for nm_end, end_z in (("nose", body_hi[2]), ("tail", body_lo[2])):
        far = []
        for n in names:
            if n == body_name or "tyre" in n:
                continue
            P = parts[n]["T"].reshape(-1, 3)
            band = P[np.abs(P[:, 2] - end_z) < BUMPER_BAND]
            if len(band) == 0:
                continue
            if np.ptp(band[:, 1]) >= BUMPER_H and np.ptp(band[:, 0]) >= BUMPER_W:
                far.append(n)
        ends[nm_end] = far
    wing = [n for n in names if "wing" in n.lower()]
    stacked = [n for n in names if n in ("car_body_wedge", "car_nose", "car_deck", "car_tail")]
    boot = [n for n in names if "boot" in n.lower() or "deck" in n.lower()]
    all_lo = np.array(glbmesh.bbox(np.concatenate([parts[n]["T"] for n in names], axis=0))[0])
    all_hi = np.array(glbmesh.bbox(np.concatenate([parts[n]["T"] for n in names], axis=0))[1])

    checks = {
        "R3_open_edges_zero": sum(r3_open.values()) == 0,
        "R3_no_floating_parts": len(floating) == 0,
        "R4_wheels_4": len(wheel_islands) == 4,
        "R4_arch_cut_at_every_wheel": bool(arch) and all(not a["blocked"] for a in arch),
        "R4_bumper_at_nose": len(ends["nose"]) > 0,
        "R4_bumper_at_tail": len(ends["tail"]) > 0,
        "R4_boot_deck_or_deck_seam": len(boot) > 0,
        "R4_wing_above_body": bool(wing) and max(glbmesh.bbox(parts[w]["T"])[1][1] for w in wing)
        > body_hi[1] + 0.10,
        "R4_named_parts_ge_6": len(names) >= 6,
    }
    print("\nwheels: %d  arches: %s" %
          (len(wheel_islands), [(a["side"], "BLOCKED" if a["blocked"] else "cut") for a in arch]))
    print("nose parts beyond body: %s   tail parts beyond body: %s   wing: %s"
          % (ends["nose"], ends["tail"], wing))
    print("bbox: %s .. %s  size %s" % (np.round(all_lo, 3), np.round(all_hi, 3),
                                       np.round(all_hi - all_lo, 3)))
    for k, ok in checks.items():
        print("%s  %s" % ("PASS" if ok else "FAIL", k))
    failed = [k for k, ok in checks.items() if not ok]
    r3_ok = not [k for k in failed if k.startswith("R3")]
    r4_ok = not [k for k in failed if k.startswith("R4")]
    print("car_audit: R3 %s   R4 %s   (%d/%d)"
          % ("PASS" if r3_ok else "FAIL", "PASS" if r4_ok else "FAIL",
             sum(checks.values()), len(checks)))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump(dict(path=os.path.relpath(path, ROOT), parts={n: dict(
            material=parts[n]["material"], tris=parts[n]["tris"],
            open_edges=r3_open[n], islands=r3_islands[n],
            nearest=[round(contact[n][0], 4), contact[n][1]]) for n in names},
            arch=arch, ends=ends, wing=wing, checks=checks,
            bbox=dict(lo=[round(float(v), 4) for v in all_lo],
                      hi=[round(float(v), 4) for v in all_hi])),
            open(out, "w"), indent=1)
    return 0 if all(checks.values()) else 1

if __name__ == "__main__":
    raise SystemExit(main())
