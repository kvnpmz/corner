"""Deterministic camera solve from a cyan wireframe grid.

The reference set hangs a wireframe grid on a horizontal plane above the
camera. Two orthogonal in-plane line families project to two vanishing points;
their image positions give the focal length and the camera rotation:

    u_i = vp_i - principal_point
    f^2 = -(u1 . u2)
    n_i = normalize([u_i.x, u_i.y, f])

Rows of the world->camera rotation are the three orthonormal world axes
expressed in camera coordinates. The solve never guesses angles: it detects
line segments, fits each family's vanishing point by RANSAC over the segment
supporting lines, and reports the residual fit error in pixels.

Run on the reference frame at 2.15 s:

  /workspace/rea-video/.venv/bin/python shorts/kit3d/grid_camera.py \
      --ref /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 --t 2.15 \
      --out shorts/kit3d/out/camera_2p15.json
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess

import cv2
import numpy as np

SENSOR_MM = 36.0
MIN_SPLIT_DEG = 5.0


def _angle(p, q) -> float:
    a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    if a < -90.0:
        a += 180.0
    if a > 90.0:
        a -= 180.0
    return a


def split_families(segments):
    """Split segments into two families at the largest angular gap."""
    if len(segments) < 8:
        raise ValueError("too few segments: %d" % len(segments))
    angles = sorted((_angle(p, q), i) for i, (p, q) in enumerate(segments))
    gap, at = -1.0, 0
    for i in range(len(angles) - 1):
        d = angles[i + 1][0] - angles[i][0]
        if d > gap:
            gap, at = d, i
    if gap < MIN_SPLIT_DEG:
        raise ValueError("line families not separated (gap %.2f deg)" % gap)
    first = {i for _, i in angles[: at + 1]}
    one = [seg for i, seg in enumerate(segments) if i in first]
    two = [seg for i, seg in enumerate(segments) if i not in first]
    return one, two


def _segments(frame_bgr: np.ndarray, top_frac: float, min_len: float):
    h = frame_bgr.shape[0]
    crop = frame_bgr[: int(top_frac * h)]
    grey = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    found = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD).detect(grey)[0]
    segments = []
    if found is None:
        return [], []
    for x0, y0, x1, y1 in found[:, 0]:
        if math.hypot(x1 - x0, y1 - y0) < min_len:
            continue
        segments.append((np.array([x0, y0, 1.0]), np.array([x1, y1, 1.0])))
    return split_families(segments)


def fit_vp(segments, threshold: float = 3.0, iters: int = 600, seed: int = 1):
    if len(segments) < 4:
        raise ValueError("need at least 4 segments for a vanishing point")
    lines = np.array([np.cross(p, q) for p, q in segments])
    lines = np.atleast_2d(lines)
    lines /= np.linalg.norm(lines[:, :2], axis=1, keepdims=True)
    rng = np.random.RandomState(seed)
    best = None
    for _ in range(iters):
        pick = rng.choice(len(lines), 4, replace=False)
        _, _, vt = np.linalg.svd(lines[pick])
        v = vt[-1]
        if abs(v[2]) < 1e-9:
            continue
        v = v / v[2]
        if not (-50000.0 < v[0] < 50000.0):
            continue
        score = int((np.abs(lines @ v) < threshold).sum())
        if best is None or score > best[0]:
            best = (score, v)
    if best is None:
        raise ValueError("no vanishing point consensus")
    inliers = lines[np.abs(lines @ best[1]) < threshold]
    _, _, vt = np.linalg.svd(inliers)
    v = vt[-1]
    v = v / v[2] if abs(v[2]) > 1e-12 else v
    residual = np.abs(inliers @ v)
    return {
        "vp": [float(v[0]), float(v[1])],
        "rms_px": float(np.sqrt((residual ** 2).mean())),
        "inliers": int(len(inliers)),
        "segments": int(len(segments)),
    }


def _rotation(yaw_deg: float, pitch_deg: float, roll_deg: float = 0.0) -> np.ndarray:
    yaw, pitch, roll = (math.radians(v) for v in (yaw_deg, pitch_deg, roll_deg))
    forward = np.array([math.sin(yaw) * math.cos(pitch),
                        math.cos(yaw) * math.cos(pitch),
                        math.sin(pitch)])
    right = np.array([math.cos(yaw), -math.sin(yaw), 0.0])
    down = np.cross(forward, right)
    right_r = right * math.cos(roll) - down * math.sin(roll)
    down_r = right * math.sin(roll) + down * math.cos(roll)
    return np.vstack([right_r, down_r, forward])


def solve_from_segments(shallow, steep, size, sensor_mm: float = SENSOR_MM):
    w, h = size
    cx, cy = w / 2.0, h / 2.0
    a = fit_vp(shallow)
    b = fit_vp(steep)
    u1 = np.array(a["vp"]) - (cx, cy)
    u2 = np.array(b["vp"]) - (cx, cy)
    f2 = -(u1 @ u2)
    if f2 <= 0:
        raise ValueError("vanishing points are not orthogonal for a real focal")
    f = math.sqrt(f2)
    n1 = np.array([u1[0], u1[1], f])
    n1 /= np.linalg.norm(n1)
    n2 = np.array([u2[0], u2[1], f])
    n2 /= np.linalg.norm(n2)
    r_cw = None
    for c1, c2 in ((n1, n2), (n2, n1)):
        trial = np.column_stack([c1, c2, np.cross(c1, c2)])
        up = -trial[1, :]
        if np.linalg.det(trial) > 0.0 and up[2] > 0.0:
            r_cw = trial
            break
    if r_cw is None:
        raise ValueError("cannot orient the grid plane upright")
    forward = r_cw[2, :]
    right = r_cw[0, :]
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, forward[2]))))
    yaw = math.degrees(math.atan2(forward[0], forward[1]))
    roll = math.degrees(math.asin(max(-1.0, min(1.0, -right[2]))))
    fov_v = math.degrees(2.0 * math.atan((h / 2.0) / f))
    return {
        "size": [w, h],
        "principal_point": [cx, cy],
        "vanishing_points": {"shallow": a["vp"], "steep": b["vp"]},
        "fit_px": {"shallow": a["rms_px"], "steep": b["rms_px"]},
        "inliers": {"shallow": a["inliers"], "steep": b["inliers"],
                    "segments": {"shallow": a["segments"], "steep": b["segments"]}},
        "focal_px": f,
        "sensor_mm": sensor_mm,
        "lens_mm": f * sensor_mm / max(w, h),
        "fov_vertical_deg": fov_v,
        "forward": [float(v) for v in forward],
        "right": [float(v) for v in right],
        "up": [float(v) for v in -r_cw[1, :]],
        "yaw_deg": yaw,
        "pitch_deg": pitch,
        "roll_deg": roll,
        "rotation_world_to_camera": [[float(v) for v in row] for row in r_cw],
    }


def solve_image(frame_bgr, top_frac: float = 0.22, min_len: float = 45.0,
                sensor_mm: float = SENSOR_MM):
    shallow, steep = _segments(frame_bgr, top_frac, min_len)
    if len(shallow) < 6 or len(steep) < 6:
        raise ValueError("grid families too small: %d shallow, %d steep"
                         % (len(shallow), len(steep)))
    out = solve_from_segments(shallow, steep, frame_bgr.shape[1::-1], sensor_mm)
    out["top_frac"] = top_frac
    out["min_len_px"] = min_len
    return out


def frame_at(video: str, t: float, width: int = 720, height: int = 1280):
    cmd = ["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", video,
           "-frames:v", "1", "-vf", "scale=%d:%d" % (width, height),
           "-f", "image2pipe", "-vcodec", "png", "-"]
    run = subprocess.run(cmd, capture_output=True)
    if run.returncode != 0 or not run.stdout:
        raise SystemExit("cannot read reference frame at %.2fs" % t)
    return cv2.imdecode(np.frombuffer(run.stdout, np.uint8), cv2.IMREAD_COLOR)


def synthetic(size=(720, 1280), yaw=24.0, pitch=41.0, focal=900.0,
              plane_z=6.0, count=22, span=9.0):
    w, h = size
    r_cw = _rotation(yaw, pitch)
    cam = np.array([0.0, 0.0, 0.0])
    forward = r_cw[2, :]
    z = plane_z if forward[2] >= 0 else -plane_z
    centre = cam + forward * (z / forward[2])
    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, 1.0, 0.0])
    segs = []
    for i in range(count + 1):
        u = span * (i / count - 0.5)
        p0 = centre + e1 * u + e2 * (-span / 2)
        p1 = centre + e1 * u + e2 * (span / 2)
        q0 = centre + e2 * u + e1 * (-span / 2)
        q1 = centre + e2 * u + e1 * (span / 2)
        for p, q in ((p0, p1), (q0, q1)):
            a = r_cw @ (p - cam)
            b = r_cw @ (q - cam)
            if a[2] < 0.2 or b[2] < 0.2:
                continue
            pa = (focal * a[0] / a[2] + w / 2, focal * a[1] / a[2] + h / 2, 1.0)
            pb = (focal * b[0] / b[2] + w / 2, focal * b[1] / b[2] + h / 2, 1.0)
            if max(abs(pa[0] - w / 2), abs(pb[0] - w / 2)) > 1.6 * w:
                continue
            if max(abs(pa[1] - h / 2), abs(pb[1] - h / 2)) > 1.6 * h:
                continue
            segs.append((np.array(pa), np.array(pb)))
    shallow, steep = split_families(segs)
    image = np.full((h, w, 3), (60, 70, 90), np.uint8)
    for p, q in segs:
        cv2.line(image, (int(round(p[0])), int(round(p[1]))),
                 (int(round(q[0])), int(round(q[1]))), (255, 216, 127), 1,
                 cv2.LINE_AA)
    truth = {"yaw_deg": yaw, "pitch_deg": pitch, "focal_px": focal,
             "rotation_world_to_camera": r_cw.tolist(),
             "segments": len(segs)}
    return image, shallow, steep, truth


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image")
    ap.add_argument("--ref")
    ap.add_argument("--t", type=float, default=2.15)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--top", type=float, default=0.22)
    ap.add_argument("--out", required=True)
    arg = ap.parse_args()
    if arg.image:
        img = cv2.imread(arg.image)
    elif arg.ref:
        img = frame_at(arg.ref, arg.t, arg.width, arg.height)
    else:
        ap.error("need --image or --ref")
    solved = solve_image(img, top_frac=arg.top)
    solved.update({"source": arg.image or arg.ref, "t": arg.t})
    with open(arg.out, "w", encoding="utf-8") as fh:
        json.dump(solved, fh, indent=1)
    print("STEP ok grid camera f=%.2fpx lens=%.2fmm yaw=%.2f pitch=%.2f roll=%.2f "
          "fit=%.2f/%.2fpx" % (solved["focal_px"], solved["lens_mm"],
                               solved["yaw_deg"], solved["pitch_deg"],
                               solved["roll_deg"], solved["fit_px"]["shallow"],
                               solved["fit_px"]["steep"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
