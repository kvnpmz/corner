"""Synthetic unit test for the cyan-grid camera solver.

Known camera -> projected grid -> solve -> compare. Proves the solver
recovers focal length and rotation from the two line families alone.

  /workspace/rea-video/.venv/bin/python shorts/kit3d/test_grid_camera.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_camera as gc  # noqa: E402


def angle_between(a, b) -> float:
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    a /= np.linalg.norm(a)
    b /= np.linalg.norm(b)
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


def check(case):
    image, shallow, steep, truth = gc.synthetic(
        yaw=case["yaw"], pitch=case["pitch"], focal=case["focal"])
    out = gc.solve_from_segments(shallow, steep, (720, 1280))
    f_err = abs(out["focal_px"] - truth["focal_px"]) / truth["focal_px"]
    assert f_err < 0.005, "focal error %.4f" % f_err
    assert abs(out["pitch_deg"] - truth["pitch_deg"]) < 0.2, out["pitch_deg"]
    assert out["fit_px"]["shallow"] < 1.0 and out["fit_px"]["steep"] < 1.0
    assert out["up"][2] > 0.0, "camera is upside down"
    truth_r = np.array(truth["rotation_world_to_camera"])
    f = truth["focal_px"]
    truth_vps = {}
    for axis, name in ((0, "x"), (1, "y")):
        d = truth_r @ np.eye(3)[axis]
        truth_vps[name] = [f * d[0] / d[2] + 360.0, f * d[1] / d[2] + 640.0]
    got = np.array(list(out["vanishing_points"].values()))
    want = np.array(list(truth_vps.values()))
    for w in want:
        assert np.min(np.linalg.norm(got - w, axis=1)) < 1.0, "vp mismatch"
    detected = gc.solve_image(image, top_frac=1.0, min_len=25.0)
    d_f = abs(detected["focal_px"] - truth["focal_px"]) / truth["focal_px"]
    assert d_f < 0.03, "detected focal error %.4f" % d_f
    assert abs(detected["pitch_deg"] - truth["pitch_deg"]) < 1.5
    print("ok yaw=%6.1f pitch=%6.1f f=%6.0f | solve pitch=%6.2f "
          "f=%7.1f fit=%.2f/%.2f | detect f_err=%.3f"
          % (case["yaw"], case["pitch"], case["focal"], out["pitch_deg"],
             out["focal_px"], out["fit_px"]["shallow"],
             out["fit_px"]["steep"], d_f))


def main() -> int:
    for case in (
        {"yaw": 24.0, "pitch": 41.0, "focal": 900.0},
        {"yaw": -35.0, "pitch": -28.0, "focal": 1100.0},
        {"yaw": 40.0, "pitch": -40.0, "focal": 800.0},
    ):
        check(case)
    print("STEP ok test_grid_camera 3 synthetic cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
