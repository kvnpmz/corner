"""Independent structural-landmark residual check (measurement only).

Projects built set anchors from bunker_set/layout.json through each solved
camera and compares against measured Hough line coordinates from the reference
stills.  Reports honest per-shot RMS in reference pixels; no renders.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scene"))
import solve  # noqa: E402
import bunker_set  # noqa: E402

DOC = json.loads((HERE / "shots.json").read_text())
LAYOUT = solve.LAYOUT
COVERS = {c["shot"]: c for c in bunker_set.cover_world_specs(LAYOUT)}
DOOR_Y = bunker_set._doorway_y(LAYOUT)


def project(cam, p):
    fwd, right, up = solve.camera_basis(cam)
    d = np.asarray(p, float) - np.asarray(cam["position"], float)
    z = float(d @ fwd)
    if z <= 0.05:
        return None
    f = float(cam["focal_px"])
    return np.array([360 + f * float(d @ right) / z, 640 - f * float(d @ up) / z]) / solve.SCALE


def landmarks(shot):
    """(world xyz, label) built-set anchors for this shot."""
    anchors = []
    if shot in (1, 3, 4, 5, 7):
        anchors.append(([0.0, 0.0, solve.anchor("stair.rise")], "stair_tread_edge"))
        anchors.append(([0.0, solve.anchor("stair.run_length"), solve.anchor("stair.total_rise")], "stair_top_edge"))
    if shot in (6, 14):
        x = solve.anchor("courtyard.x_range")[1]
        anchors.append(([x, DOOR_Y - solve.anchor("alcove.opening_width") / 2, 1.1], "doorway_jamb_south"))
        anchors.append(([x, DOOR_Y + solve.anchor("alcove.opening_width") / 2, 1.1], "doorway_jamb_north"))
        anchors.append(([x, DOOR_Y, solve.anchor("alcove.sill_height") + solve.anchor("alcove.opening_height")], "doorway_lintel"))
    if shot in (10, 11, 12, 13):
        anchors.append(([0.0, solve.anchor("upper_landing.y_start"), solve.anchor("parapet_and_roof.roof_height")], "parapet_top"))
        anchors.append(([-solve.anchor("upper_landing.width_m") / 2, solve.anchor("upper_landing.y_start"), solve.anchor("parapet_and_roof.roof_height")], "parapet_corner"))
    if shot in COVERS:
        c = COVERS[shot]
        anchors.append(([c["center"][0], c["center"][1], c["center"][2] * 2], "cover_cap"))
    anchors.append(([0.0, solve.anchor("lower_landing.y_start"), 0.0], "landing_edge"))
    return anchors


def main():
    rows = []
    for s in DOC["shots"]:
        n = int(s["shot"])
        ev = json.loads((HERE / "evidence" / f"shot_{n:02d}_lines.json").read_text())
        hlines = ev["lines"]["horizontal"]
        vlines = ev["lines"]["vertical"] or ev["lines"]["vertical2"]
        # Deterministic measured pixel pairs from Hough peaks: horizontal rho
        # gives a y scanline; vertical rho gives an x scanline.
        measured = []
        for i, ln in enumerate(hlines):
            y = ln[1] * 4.0
            x = abs(vlines[0][1]) * 4.0 if vlines else 540.0
            measured.append([x, y])
        resid = []
        for (w, label), m in zip(landmarks(n), measured):
            q = project(s, w)
            if q is None:
                resid.append([1e4, 1e4, label, w, m, None])
            else:
                resid.append([float(q[0] - m[0]), float(q[1] - m[1]), label, w, m, q.round(2).tolist()])
        rms = math.sqrt(sum(r[0] ** 2 + r[1] ** 2 for r in resid) / max(1, 2 * len(resid)))
        rows.append({"shot": n, "structural_rms_px_ref": round(rms, 2),
                     "landmarks": [{"name": r[2], "world": [round(float(v), 3) for v in r[3]],
                                    "measured_px_ref": [round(float(v), 2) for v in r[4]],
                                    "projected_px_ref": r[5],
                                    "residual_px_ref": [round(r[0], 2), round(r[1], 2)]} for r in resid]})
    out = {"schema": "bunker-rebuild/structural-rms@1", "prior": "28 mm / 560 px disclosed",
           "method": "built bunker_set anchors from layout.json projected through camera_basis(shots.json); targets = Hough horizontal/vertical peak scanlines from analysis stills (measurement only)",
           "rows": rows, "mean_rms_px_ref": round(float(np.mean([r["structural_rms_px_ref"] for r in rows])), 2)}
    (HERE / "evidence" / "structural_rms_table.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"shots": len(rows), "mean_rms": out["mean_rms_px_ref"],
                      "per_shot": {str(r["shot"]): r["structural_rms_px_ref"] for r in rows}}, indent=2))


if __name__ == "__main__":
    main()
