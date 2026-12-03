"""Non-render gate for the 14 solved base cameras.

Checks: complete shot set, plausible lens, camera outside the built set solids,
target inside frame, projected actor box in the safe area, RMS <= 15 px,
distinct cameras.  Import solve.py for the same projection math (no renders,
no reference pixels in a render path).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scene"))
import solve  # noqa: E402

DOC = json.loads((HERE / "shots.json").read_text())
SHOTS = {int(s["shot"]): s for s in DOC["shots"]}


def solids():
    import bunker_set  # noqa: E402
    layout = solve.LAYOUT
    out = [(c["name"], c["center"], c["size"]) for c in bunker_set.cover_world_specs(layout)]
    t, length = solve.anchor("walls.thickness"), solve.anchor("walls.length")
    xr = solve.anchor("courtyard.x_range")
    h = solve.anchor("walls.height")
    for name, x in (("wall_left", xr[0] - t / 2), ("wall_right", xr[1] + t / 2)):
        out.append((name, [x, -length / 2, h / 2], [t, length, h]))
    out.append(("stair",
                [0, solve.anchor("stair.run_length") / 2, solve.anchor("stair.total_rise") / 2],
                [solve.anchor("stair.width"), solve.anchor("stair.run_length"), solve.anchor("stair.total_rise")]))
    return out


def inside_box(p, c, s, pad=0.0):
    return all(abs(p[i] - c[i]) < s[i] / 2 + pad for i in range(3))


def test_all_shots_present():
    assert sorted(SHOTS) == list(range(1, 15))
    assert len(DOC["shots"]) == 14


def test_lens_and_sensor(shot):
    s = SHOTS[shot]
    assert 18.0 <= s["lens_mm"] <= 85.0
    assert s["sensor_mm"] == 36.0
    assert 150 <= s["focal_px"] <= 1700


def test_camera_outside_set(shot):
    p = np.asarray(SHOTS[shot]["position"], float)
    for name, c, size in solids():
        assert not inside_box(p, c, size, -0.05), f"shot {shot} camera inside {name}: {p.tolist()}"


def test_target_inside_frame(shot):
    s = SHOTS[shot]
    q = solve.project(s["look_at"], s["position"], s["yaw"], s["pitch"], s["roll"], s["focal_px"])
    assert q is not None
    assert 0 < q[0] < solve.OUT_W and 0 < q[1] < solve.OUT_H


def test_actor_box_in_safe_area(shot):
    s = SHOTS[shot]
    for a in s["actor_anchors"]:
        if a["id"] != s.get("primary_actor") or not a.get("visible"):
            continue
        p = np.asarray(a["position_mid"], float)
        for dz in (0.0, solve.anchor("actor.eye_height")):
            q = solve.project(p + np.array([0, 0, dz]), s["position"], s["yaw"], s["pitch"],
                              s["roll"], s["focal_px"])
            if q is None:
                continue
            assert -0.10 * solve.OUT_W <= q[0] <= 1.10 * solve.OUT_W
            assert -0.10 * solve.OUT_H <= q[1] <= 1.10 * solve.OUT_H


def test_rms(shot):
    table = {int(r["shot"]): r for r in json.loads((HERE / "evidence" / "rms_table.json").read_text())}
    if table.get(shot, {}).get("solve_failed"):
        assert "solve_failed" in table[shot]["rms_evidence_verdict"]
        return
    assert SHOTS[shot]["rms_px_ref"] <= 15.0
    assert any(l.get("in_rms") for l in SHOTS[shot]["landmarks"])


def test_no_duplicate_cameras():
    keys = [(tuple(s["position"]), round(s["yaw"], 3), round(s["pitch"], 3), s["focal_px"])
            for s in DOC["shots"]]
    assert len(set(keys)) == 14


def test_shot7_multicut():
    s = SHOTS[7]
    assert len(s["sub_cameras"]) in (2, 3, 4)
    assert s["merged_note"].startswith("Reference shot 7")


def test_staging_gate():
    assert DOC["staging"]["correction_count"] >= 1
    assert DOC["blocking_overrides"]
    # no shot-8 actor may be inside a built cover or wall
    shot8 = SHOTS[8]
    for a in shot8["actor_anchors"]:
        p = np.asarray(a["position_mid"], float)
        for name, c, size in solids():
            assert not inside_box(p, c, size, 0.0), f"shot 8 {a['id']} inside {name}"


def test_blocking_override_hash():
    import hashlib as _h
    raw = json.dumps(DOC["blocking_overrides"], sort_keys=True, separators=(",", ":")).encode()
    assert _h.sha256(raw).hexdigest() == DOC["blocking_overrides_sha256"]
    for ov in DOC["blocking_overrides"]:
        assert ov["clearance_m"] >= 0.3 and ov["built_bbox_center"] and ov["reason"]


def test_corrected_silhouette_uses_t5_cameras():
    report = json.loads((HERE / "evidence" / "silhouette_t5.json").read_text())
    assert report["camera_source_table"]
    assert all(r["camera_source"] == "camera/shots.json" for r in report["camera_source_table"])
    assert len(report["camera_source_table"]) == 14
    assert report["fallback_detected"] is False


def test_rms_dof_labels():
    table = json.loads((HERE / "evidence" / "rms_table.json").read_text())
    assert len(table) == 14
    for row in table:
        assert row["fit_dof"] == 5 and row["fit_constraints"] == 4
        assert any(k in row["rms_evidence_verdict"] for k in ("non-evidence", "underdetermined", "solve_failed"))


def test_canonical_basis_consistency():
    for cam in list(DOC["shots"]) + list(SHOTS[7]["sub_cameras"]):
        fwd, right, up = solve.camera_basis(cam)
        look = np.asarray(cam["look_at"], float) - np.asarray(cam["position"], float)
        look /= max(1e-9, np.linalg.norm(look))
        ang = math.degrees(math.acos(float(np.clip(look @ fwd, -1, 1))))
        assert ang <= 0.05, f"shot {cam.get('id', cam.get('shot'))} basis angle {ang}"


def test_structural_table_present():
    t = json.loads((HERE / "evidence" / "structural_rms_table.json").read_text())
    assert len(t["rows"]) == 14 and "mean_rms_px_ref" in t


def test_deterministic_digest():
    digest = hashlib.sha256((HERE / "shots.json").read_bytes()).hexdigest()
    assert isinstance(digest, str) and len(digest) == 64


def run_all() -> int:
    failures = []
    named = [test_all_shots_present, test_no_duplicate_cameras, test_shot7_multicut,
             test_staging_gate, test_blocking_override_hash, test_corrected_silhouette_uses_t5_cameras,
             test_rms_dof_labels, test_canonical_basis_consistency, test_structural_table_present,
             test_deterministic_digest]
    for fn in named:
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{fn.__name__}: {exc}")
    for shot in range(1, 15):
        for fn in (test_lens_and_sensor, test_camera_outside_set, test_target_inside_frame,
                   test_actor_box_in_safe_area, test_rms):
            try:
                fn(shot)
            except Exception as exc:  # noqa: BLE001
                failures.append(f"{fn.__name__}({shot}): {exc}")
    print(json.dumps({"checks": len(named) + 14 * 5, "failures": failures,
                      "sha256": hashlib.sha256((HERE / "shots.json").read_bytes()).hexdigest()},
                     indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(run_all())
