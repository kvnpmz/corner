"""seat_margin.py - the seated body's honest numbers (plan C1/C2, as amended).

C1 (amended): the car is SILHOUETTE ONLY (owner, `_87` 17:38, confirmed 18:05 -
PLAN-hero-coupe §0).  There is no floor pan, no seat, no dash, no wheel, so there is no 0.69 m
pan and no 0.27 m hip-over-pan to aim at.  The seat height is the RIG's: measured on cast_rig,
a seated body puts the hip joint 0.45 m above its soles and the crown 0.892 m above the hip
(1.82 m man).  That is what this file measures, on the very pose the film bakes
(kit/animate.py `sit_key` / `drive_key`), skinned by the exporter's own `cast_export.skin_world`
- and also read back from library/cast_old/<name>_Sit0.glb.

C2 (amended) is an IN-SHOT check, not a world-height comparison: the cabin is silhouette only,
so there is no ceiling to compare against, and `car_glb.hi[1]` is the whole car's bounding box.
The in-shot check is ../archive/corner/early/kit/_coupe.py `cabin_check`, whose roof reference is now the roof part's
underside.  `--roof` here is only the car session's published figure, for a cross-check.

usage: python3 kit/seat_margin.py [--json evidence/seat-margin.json] [--roof 0.72] [--glb]
exit 0 = the crown clears the given roof figure (>= 0.0026 of margin), 1 = not, 2 = could not
measure.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

PAN = 0.24
HIP_ABOVE_PAN = 0.03
FLOOR_PAN = 0.69
ROOF_DEFAULT = 1.35
MARGIN_MIN = 0.0026

SPECS = {
    "carl": dict(name="carl", height=1.82, build="average", skin="dark",
                 shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3),
    "driver": dict(name="driver", height=1.76, build="heavy", skin="dark",
                   shirt="#5A5F63", trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11),
}

def roof_from_blocking(path):
    try:
        with open(path) as f:
            b = json.load(f)
        box = b.get("car_box", {})
        ry = box.get("roof_y")
        return (float(ry) if ry is not None else None), box
    except Exception:      # noqa: BLE001 - a missing/unreadable file is just "no field"
        return None, {}

def measure_inmemory(who):
    import animate as A
    import cast_export as CE
    import cast_rig as R
    from cast import Figure
    fig = Figure(**SPECS[who])
    fig.assemble()
    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    lift = 0.0
    hip = float(W[R.NAMES.index("hips")][1, 3])
    torso = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
    crown = float(V[torso, 1].max())
    head = V[:fig.head_verts]
    own = np.argmax(fig.W, axis=1)
    sh = own == R.NAMES.index("shin.L")
    shoe = np.isin(own, [R.NAMES.index("foot.L"), R.NAMES.index("foot.R")])
    soles = float(V[shoe, 1].min())
    print("    [seat] soles %.3f (the shoe treads); hips %.3f (%.3f over the soles); crown %.3f"
          % (soles, hip, hip - soles, crown))
    return dict(actor=who, height=fig.h, source="kinematics",
                hip=hip, crown=crown, crown_seat=crown - (hip - (PAN + HIP_ABOVE_PAN)),
                head_bottom=float(head[:, 1].min()),
                soles=soles, knee_front=float(-V[sh, 2].max()),
                head_back=float(head[:, 2].max()))

def measure_glb(who):
    """the baked Sit0.glb, by parts: the exporter names each primitive's material (skin, shirt,
    trousers, hair, shoe); a build that wrote them all as one skin is read as a whole instead"""
    import glbmesh
    p = os.path.join(ROOT, "library", "cast_old", "%s_Sit0.glb" % who)
    tris = glbmesh.triangles(p)
    parts = {}
    for t in tris:
        parts.setdefault(t["material"], []).append(t["V"])
    allv = np.concatenate([t["V"] for t in tris]).reshape(-1, 3)
    out = dict(actor=who, source="glb:" + os.path.relpath(p, ROOT),
               crown_glb=float(allv[:, 1].max()), sole_glb=float(allv[:, 1].min()),
               parts_glb=",".join(sorted(parts)))
    if "hair" in parts:
        crown = np.concatenate(parts["hair"])[:, 1].max()
        trou = np.concatenate(parts["trousers"])
        out.update(crown_glb=float(crown), hip_glb=float(trou[:, 1].max()),
                   crown_above_hip_glb=float(crown) - float(trou[:, 1].max()))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    ap.add_argument("--roof", type=float, default=None)
    ap.add_argument("--glb", action="store_true", help="also read library/cast_old/*_Sit0.glb")
    a = ap.parse_args()

    roof_b, box = roof_from_blocking(os.path.join(ROOT, "blocking.json"))
    roof = a.roof if a.roof is not None else (roof_b if roof_b is not None else ROOF_DEFAULT)
    src = ("--roof" if a.roof is not None else
           ("blocking.json car_box.roof_y" if roof_b is not None else "plan §1 default"))

    rows = []
    for who in ("carl", "driver"):
        try:
            m = measure_inmemory(who)
        except Exception as e:      # noqa: BLE001
            print("seat_margin: could not measure %s: %s" % (who, e), file=sys.stderr)
            return 2
        if a.glb:
            try:
                m.update(measure_glb(who))
            except Exception as e:  # noqa: BLE001
                m["glb_error"] = str(e)
        m["crown_above_hip"] = m["crown"] - m["hip"]
        m["margin_as_exported"] = roof - m["crown"]
        m["hip_over_soles"] = m["hip"] - float(m["soles"])
        m["margin_hip_at_plan"] = roof - m["crown"]
        m["pass"] = bool(m["margin_as_exported"] >= MARGIN_MIN)
        rows.append(m)

    print("seat_margin: seat = animate.sit_key, skinned by cast_export.skin_world")
    print("  roof %.3f (%s) - the car session's figure; C2 is checked in shot by ../archive/corner/early/kit/_coupe.py"
          "  margin_min %.4f" % (roof, src, MARGIN_MIN))
    for m in rows:
        print("  %-6s h %.2f  hip %.3f  crown %.3f (crown-hip %.3f)  soles %.3f  head back "
              "z %+.3f  |  margin as exported %+.4f   hip put at %.2f: %+.4f  %s"
              % (m["actor"], m["height"], m["hip"], m["crown"], m["crown_above_hip"],
                 m["soles"], m["head_back"], m["margin_as_exported"],
                 PAN + HIP_ABOVE_PAN, m["margin_hip_at_plan"],
                 "PASS" if m["pass"] else "FAIL"))
        if "crown_glb" in m:
            print("         %s: crown %.3f  sole %.3f  crown-hip %s  (parts %s)"
                  % (m["source"], m["crown_glb"], m["sole_glb"],
                     ("%.3f" % m["crown_above_hip_glb"]) if "crown_above_hip_glb" in m else "-",
                     m["parts_glb"]))
        if "glb_error" in m:
            print("         glb: %s" % m["glb_error"])
    out = {"roof": roof, "roof_source": src, "pan": PAN, "hip_plan": PAN + HIP_ABOVE_PAN,
           "margin_min": MARGIN_MIN, "rows": rows,
           "car_box": {k: box.get(k) for k in ("height", "roof_y", "seat", "half_len",
                                               "half_w") if k in box}}
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)
    ok = all(m["pass"] for m in rows)
    print("seat_margin: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
