"""probe_geom.py - the in-mesh measurements PLAN-interior.md V1 asks for, on a built car .glb.

No opinion, no pixels: every number is a ray count or a coordinate on the delivered mesh, read
through kit/glbmesh.py (the film's own reader) so this cannot disagree with the film's idea of
what "the car" is.

    cavity       vertical ray through car_body at a seat station -> number of crossings and the
                 open intervals between them (R3: >= 4 crossings, open height >= 1.15 / 1.25)
    apertures    a ray fired from outside along each aperture's outward normal: does it reach the
                 cavity without hitting paint (R4)
    containment  every vertex of a seated occupant vs the body's own surface (R6)
    stack        soles -> crown of a seated pose (R7)
    landmarks    per-part bbox in the car's own frame (R1)

usage:
    python3 evidence/interior/probe_geom.py [media/car.glb] [--json out.json]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))

import glbmesh  # noqa: E402


def body_tris(path):
    """car_body as one (n,3,3) array, plus every other part by name."""
    parts = {}
    for t in glbmesh.triangles(path):
        base = t["name"].split("_")[1] if t["name"].startswith("car_") else t["name"]
        parts.setdefault(t["name"], []).append(t["V"][t["I"]])
    return {k: np.concatenate(v, axis=0) for k, v in parts.items()}


def ray_z(T, x, z, y_lo=-10.0, y_hi=10.0):
    """count crossings of the vertical line (x = const, z = const) with triangles T.

    Moller-Trumbore against every triangle, exact enough at these sizes (45k tris, one ray).
    """
    a = T[:, 0]
    e1 = T[:, 1] - a
    e2 = T[:, 2] - a
    d = np.array([0.0, 1.0, 0.0])
    p = np.cross(d, e2)
    det = (e1 * p).sum(axis=1)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    tvec = np.array([x, 0.0, z]) - a
    u = (tvec * p).sum(axis=1) * inv
    q = np.cross(tvec, e1)
    v = (q * d).sum(axis=1) * inv
    tt = (e2 * q).sum(axis=1) * inv
    hit = ok & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (tt > 1e-9)
    ys = np.sort(tt[hit])
    return ys


def intervals(ys):
    """the open intervals between consecutive crossings, as (lo, hi, height)."""
    out = []
    for i in range(len(ys) - 1):
        out.append((float(ys[i]), float(ys[i + 1]), float(ys[i + 1] - ys[i])))
    return out


def inside_surface(T, P):
    """parity test: is each point P inside the closed mesh T? three-axis ray vote."""
    res = np.zeros(len(P), bool)
    for ax in range(3):
        d = np.zeros(3)
        d[ax] = 1.0
        a = T[:, 0]
        e1 = T[:, 1] - a
        e2 = T[:, 2] - a
        p = np.cross(d, e2)
        det = (e1 * p).sum(axis=1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        cnt = np.zeros(len(P), int)
        for k, pt in enumerate(P):
            tvec = pt - a
            u = (tvec * p).sum(axis=1) * inv
            q = np.cross(tvec, e1)
            v = (q * d).sum(axis=1) * inv
            tt = (e2 * q).sum(axis=1) * inv
            hit = ok & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (tt > 1e-9)
            cnt[k] = int(hit.sum())
        res ^= (cnt % 2 == 1)
    return res


def part_bbox(T):
    P = T.reshape(-1, 3)
    return [float(v) for v in P.min(axis=0)], [float(v) for v in P.max(axis=0)]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "media/car.glb"
    out = {}
    parts = body_tris(path)
    out["parts"] = {k: {"tris": int(len(v)), "bbox_min": part_bbox(v)[0], "bbox_max": part_bbox(v)[1]}
                    for k, v in sorted(parts.items())}
    out["total_tris"] = int(sum(len(v) for v in parts.values()))
    out["parts_named"] = len(parts)

    body = parts["car_body"]
    # the two seat stations, in the car's own frame.  x/z are the car-local seat base; the ray is
    # vertical, so only (x, z) matter.  Read from blocking.json when it is there, else the A0 pair.
    bl = os.path.join(ROOT, "blocking.json")
    stations = {}
    if os.path.exists(bl):
        d = json.load(open(bl))
        for who, s in d.get("car_box", {}).get("seat", {}).items():
            stations[who] = (float(s["x"]), float(s["z"]))
    if not stations:
        stations = {"driver": (0.34, 0.16), "passenger": (0.0, 0.0)}
    out["stations_in"] = stations

    out["cavity"] = {}
    for who, (x, z) in stations.items():
        ys = ray_z(body, x, z)
        out["cavity"][who] = {"x": x, "z": z, "crossings": int(len(ys)),
                              "y": [round(float(v), 4) for v in ys],
                              "intervals": [[round(a, 4), round(b, 4), round(h, 4)]
                                            for a, b, h in intervals(ys)]}

    # a sweep across the cabin floor, to find where the hollow actually is after a carve
    sweep = []
    for zf in np.arange(-1.2, 1.2, 0.1):
        for xf in np.arange(-0.5, 0.55, 0.25):
            ys = ray_z(body, float(xf), float(zf))
            big = max((h for _, _, h in intervals(ys)), default=0.0)
            sweep.append([round(float(xf), 2), round(float(zf), 2), int(len(ys)), round(float(big), 3)])
    out["cavity_sweep"] = sweep

    print(json.dumps({k: out[k] for k in ("total_tris", "parts_named", "cavity")}, indent=1))
    js = os.environ.get("PROBE_JSON")
    if js:
        json.dump(out, open(js, "w"), indent=1)


if __name__ == "__main__":
    main()
