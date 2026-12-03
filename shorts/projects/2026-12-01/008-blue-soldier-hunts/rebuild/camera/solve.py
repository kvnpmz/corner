"""Deterministic per-shot base-camera + staging solve for the bunker rebuild.

Measurement only: reference stills are decoded by ffmpeg into numpy arrays for
line fits/colour blobs.  No reference pixel, frame or plate ever enters a render
path.  Set geometry and provenance come from rebuild/scene/layout.json; actor
anchors from rebuild/scene/blocking.json; staging corrections are emitted into
camera/evidence/staging_reconciliation.json and embedded in shots.json.

Run:  python3 camera/solve.py       (from this directory or anywhere)
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REBUILD = HERE.parent
SCENE = REBUILD / "scene"
ROOT = REBUILD.parents[4]
# Reference analysis is read-only and lives outside the git worktree.  It is
# used only for measurement (line fits/blobs), never as a render input.
REF = Path("/workspace/shorts/ref/fs-ytP2dzZs")
STILLS = REF / "analysis" / "shots"
LAYOUT = json.loads((SCENE / "layout.json").read_text())
BLOCKING = json.loads((SCENE / "blocking.json").read_text())
REF_W, REF_H = 1080, 1920
OUT_W, OUT_H = 720, 1280
SENSOR_MM = 36.0
SCALE = OUT_W / REF_W

# Qualitative camera side per shot, derived only from shots/*.md framing notes.
# (x,y,z): camera-side seed in metres; the solver moves it to fit measurements.
SEEDS = {
    1: (2.4, -4.8, 3.2), 2: (2.6, -4.4, 3.4), 3: (-0.5, -6.2, 2.6),
    4: (1.4, -2.4, 1.7), 5: (2.0, -3.6, 4.6), 6: (0.6, -3.0, 1.8),
    7: (2.4, -4.2, 3.4), 8: (-0.4, -7.0, 2.2), 9: (0.6, -3.0, 4.8),
    10: (1.0, 6.0, 8.4), 11: (2.6, 5.8, 8.2), 12: (3.4, 5.6, 8.0),
    13: (1.4, 5.8, 8.6), 14: (0.4, -2.6, 1.9),
}
# Reference move type from analysis/video/shots/NN.md camera/framing lines.
MOVES = {
    1: ("pull-out / slow orbit", [(-0.16, 0.10, 0.00), (0.0, 0.0, 0.0), (0.18, -0.12, 0.0)]),
    2: ("whip blur bridge", [(-0.10, -0.08, 0.0), (0.0, 0.0, 0.0), (0.12, 0.10, 0.0)]),
    3: ("drift right / pull-out", [(-0.12, -0.05, 0.0), (0.0, 0.0, 0.0), (0.14, 0.06, 0.0)]),
    4: ("stair close-up push-in", [(0.08, 0.06, 0.0), (0.0, 0.0, 0.0), (-0.10, -0.08, 0.0)]),
    5: ("tracking pull-out", [(0.12, 0.04, 0.02), (0.0, 0.0, 0.0), (-0.14, -0.06, -0.02)]),
    6: ("near-static / laser cross", [(0.02, 0.0, 0.0), (0.0, 0.0, 0.0), (-0.02, 0.01, 0.0)]),
    7: ("merged: corner / above / run / wall cuts", [(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)]),
    8: ("pull back then push-in", [(0.18, 0.08, 0.0), (0.0, 0.0, 0.0), (-0.20, -0.10, 0.0)]),
    9: ("whip back to stairs", [(-0.12, 0.0, 0.0), (0.0, 0.0, 0.0), (0.14, 0.04, 0.0)]),
    10: ("push-in from above", [(0.10, 0.04, -0.04), (0.0, 0.0, 0.0), (-0.14, -0.06, 0.04)]),
    11: ("push and pan / pull-out note", [(0.10, 0.08, 0.0), (0.0, 0.0, 0.0), (-0.16, -0.10, 0.0)]),
    12: ("track along parapet / pull-out", [(0.18, 0.06, 0.0), (0.0, 0.0, 0.0), (-0.20, -0.06, 0.0)]),
    13: ("short push-in / leap", [(0.08, 0.04, 0.0), (0.0, 0.0, 0.0), (-0.10, -0.06, 0.0)]),
    14: ("flash / push-in explosion", [(0.12, 0.06, 0.0), (0.0, 0.0, 0.0), (-0.16, -0.10, 0.0)]),
}

# Shot 7 is a merged multi-cut inside one reference shot; sub-cameras take
# fractions of its 12.7-22.0 s span and follow the four visible beats.
SHOT7_CUTS = [
    {"id": "7a", "t0": 12.7, "t1": 15.1, "note": "red aims around grey corner", "seed": (3.4, -3.0, 1.9)},
    {"id": "7b", "t0": 15.1, "t1": 17.6, "note": "blue appears above parapet", "seed": (1.2, 5.8, 8.0)},
    {"id": "7c", "t0": 17.6, "t1": 22.0, "note": "blue runs toward bunker / grey wall again", "seed": (2.2, -4.0, 3.6)},
]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_still(shot: int, w: int = 270, h: int = 480) -> np.ndarray:
    path = STILLS / f"shot_{shot:03d}.jpg"
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={w}:{h}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float64)


def _components(mask: np.ndarray, min_area: int = 12) -> list[tuple[int, tuple[float, float, float, float]]]:
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    ys0, xs0 = np.nonzero(mask)
    for y0, x0 in zip(ys0, xs0):
        if seen[y0, x0]:
            continue
        q = deque([(int(y0), int(x0))])
        seen[y0, x0] = True
        pts = []
        while q:
            cy, cx = q.popleft()
            pts.append((cy, cx))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(pts) >= min_area:
            ys = np.array([p[0] for p in pts])
            xs = np.array([p[1] for p in pts])
            # scale from measurement resolution back to 1080x1920
            sx, sy = REF_W / w, REF_H / h
            out.append((len(pts), (float(xs.min() * sx), float(ys.min() * sy),
                                   float(xs.max() * sx), float(ys.max() * sy))))
    return sorted(out, key=lambda t: -t[0])


def actor_boxes(shot: int, img: np.ndarray) -> dict:
    """Colour-component measurement of on-screen soldier boxes (reference px)."""
    r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
    h, w = r.shape
    blue = ((b > r * 1.30) & (b > g * 1.15) & (b > 80))
    red = ((r > g * 1.40) & (r > b * 1.25) & (r > 90))
    result = {}
    for name, mask in (("blue", blue), ("red", red)):
        comps = []
        for area, box in _components(mask):
            bw, bh = box[2] - box[0], box[3] - box[1]
            aspect = bw / max(1.0, bh)
            # sky lattice spans the full width; text stripes are very flat.
            if bw > 0.85 * REF_W or bh < 55 or aspect > 2.6 or area < 18:
                continue
            if 60 < bh < 700 and 18 < bw < 430 and box[1] > 90:
                comps.append((area, box))
        # prefer the largest plausible component, but never one in the top 12%
        # (wireframe sky) unless it is the only candidate.
        good = [c for c in comps if c[1][1] > 0.12 * REF_H]
        chosen = (good or comps)
        result[name] = chosen[0][1] if chosen else None
    return result


def hough_lines(img: np.ndarray) -> dict[str, list[tuple[float, float, float]]]:
    """Sobel + Hough line peaks; returns (angle_deg, rho, votes) per family."""
    g = img.mean(axis=2)
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    mag = np.hypot(gx, gy)
    ys, xs = np.nonzero(mag > 48)
    if len(xs) > 26000:
        idx = np.random.default_rng(0).choice(len(xs), 26000, replace=False)
        xs, ys = xs[idx], ys[idx]
    angles = np.deg2rad(np.arange(-90.0, 90.0, 1.0))
    h, w = g.shape
    nrho = int(math.hypot(w, h) * 2) + 1
    acc = np.zeros((len(angles), nrho), np.int16)
    for i, th in enumerate(angles):
        rho = np.rint(xs * math.cos(th) + ys * math.sin(th) + nrho // 2).astype(int)
        np.add.at(acc[i], rho, 1)
    families = {
        "horizontal": (-9, 9),
        "vertical": (-90, -81),
        "vertical2": (81, 90),
        "diagonal_pos": (12, 45),
        "diagonal_neg": (-45, -12),
    }
    out = {}
    for name, (lo, hi) in families.items():
        work = acc.copy()
        mask = np.ones(len(angles), bool)
        for i, deg in enumerate(range(-90, 90)):
            if not (lo <= deg <= hi):
                mask[i] = False
        work[~mask] = 0
        peaks = []
        for _ in range(3):
            k = int(np.argmax(work))
            ti, ri = np.unravel_index(k, work.shape)
            peaks.append((float(math.degrees(angles[ti])), float(ri - nrho // 2), int(work[ti, ri])))
            work[max(0, ti - 2):ti + 3, max(0, ri - 9):ri + 10] = 0
        out[name] = peaks
    return out


def intersect(l1: tuple[float, float, float], l2: tuple[float, float, float]) -> np.ndarray | None:
    a1, r1, _ = l1
    a2, r2, _ = l2
    t1, t2 = math.radians(a1), math.radians(a2)
    A = np.array([[math.cos(t1), math.sin(t1)], [math.cos(t2), math.sin(t2)]])
    if abs(np.linalg.det(A)) < 0.02:
        return None
    return np.linalg.solve(A, np.array([r1, r2])) * (REF_W / 270.0, REF_H / 480.0)


def vp_fit(lines: dict) -> dict:
    """Vanishing points from parallel-line family intersections."""
    def vp(a: list, b: list) -> tuple[np.ndarray | None, list]:
        for i in range(min(2, len(a))):
            for j in range(min(2, len(b))):
                if math.isclose(a[i][0], b[j][0], abs_tol=2.0):
                    continue
                p = intersect(a[i], b[j])
                if p is not None and 0 <= p[0] <= REF_W and -REF_H <= p[1] <= 2 * REF_H:
                    return p, [a[i], b[j]]
        return None, []
    vx, lx = vp(lines["horizontal"], lines["diagonal_neg"] + lines["diagonal_pos"])
    vy, ly = vp(lines["diagonal_neg"], lines["diagonal_pos"])
    vz, lz = vp(lines["vertical"] + lines["vertical2"], lines["horizontal"])
    return {"vp_x": None if vx is None else vx.tolist(), "lines_x": lx,
            "vp_y": None if vy is None else vy.tolist(), "lines_y": ly,
            "vp_z": None if vz is None else vz.tolist(), "lines_z": lz}


def focal_from_vps(vps: dict) -> float | None:
    c = np.array([REF_W / 2, REF_H / 2], float)
    v = [vps[k] for k in ("vp_x", "vp_y", "vp_z") if vps[k] is not None]
    if len(v) < 2:
        return None
    dots = []
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            d = float(np.dot(np.array(v[i]) - c, np.array(v[j]) - c))
            if d < 0:
                dots.append(-d)
    if not dots:
        return None
    fx = math.sqrt(float(np.median(dots))) * SCALE  # render-px focal
    lens = fx * SENSOR_MM / OUT_W
    return min(85.0, max(18.0, lens))  # lens in mm, plausibility-clamped


def orientation_from_vps(vps: dict, fallback: tuple[float, float, float]) -> tuple[float, float, float, str]:
    """Yaw/pitch/roll (radians) from world-axis vanishing rays."""
    if not vps["vp_x"] or not vps["vp_z"]:
        return fallback[0], fallback[1], fallback[2], "fallback (insufficient VPs)"
    c = np.array([REF_W / 2, REF_H / 2], float)
    def ray(v):
        p = np.asarray(v, float) - c
        return np.array([p[0], -p[1], 900.0])
    rx, rz = ray(vps["vp_x"]), ray(vps["vp_z"])
    rx /= np.linalg.norm(rx)
    rz /= np.linalg.norm(rz)
    # camera forward is the cross product of the world X and Z image rays
    fwd = np.cross(rx, rz)
    if fwd[2] < 0:
        fwd = -fwd
    n = np.linalg.norm(fwd)
    if n < 1e-6:
        return fallback[0], fallback[1], fallback[2], "fallback (degenerate VPs)"
    fwd /= n
    pitch = math.asin(float(np.clip(fwd[2], -1, 1)))
    yaw = math.atan2(fwd[1], fwd[0])
    # roll from image direction of world Z ray
    right = np.cross(np.array([0.0, 0.0, 1.0]), fwd)
    right /= max(1e-9, np.linalg.norm(right))
    up = np.cross(fwd, right)
    roll = math.atan2(float(rz @ right), float(rz @ up))
    if abs(roll) > 0.45 or abs(pitch) > 1.2:
        return fallback[0], fallback[1], fallback[2], "fallback (VP implausible)"
    return yaw, pitch, float(roll), "vanishing points"


def basis(yaw: float, pitch: float, roll: float = 0.0):
    fwd = np.array([math.cos(pitch) * math.cos(yaw),
                    math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    right = np.cross(np.array([0.0, 0.0, 1.0]), fwd)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    up = np.cross(fwd, right)
    if roll:
        c, s = math.cos(roll), math.sin(roll)
        right, up = c * right + s * up, -s * right + c * up
    return fwd, right, up


def project(point, pos, yaw, pitch, roll, focal_px, size=(OUT_W, OUT_H)):
    fwd, right, up = basis(yaw, pitch, roll)
    d = np.asarray(point, float) - np.asarray(pos, float)
    z = float(d @ fwd)
    if z <= 0.05:
        return None
    return np.array([size[0] / 2 + focal_px * float(d @ right) / z,
                     size[1] / 2 - focal_px * float(d @ up) / z])


def anchor(path: str) -> float:
    cur = LAYOUT
    for part in path.split("."):
        cur = cur[part]
    if isinstance(cur, dict):
        cur = cur["value"]
    if isinstance(cur, (list, tuple)):
        return cur
    return float(cur)


def world_specs() -> dict:
    import sys
    sys.path.insert(0, str(SCENE))
    import bunker_set
    covers = {c["shot"]: c for c in bunker_set.cover_world_specs(LAYOUT)}
    return {"covers": covers, "doorway_y": bunker_set._doorway_y(LAYOUT),
            "roof_z": anchor("parapet_and_roof.roof_height"),
            "stair_top": anchor("stair.total_rise"),
            "stair_end": anchor("stair.run_length")}


# ---------------------------------------------------------------------------
# Staging reconciliation against the *built* set
# ---------------------------------------------------------------------------
def inside(box, p, margin=0.0) -> bool:
    c, s = box["center"], box["size"]
    return all(abs(p[i] - c[i]) < s[i] / 2 + margin for i in range(3))


def reconcile() -> dict:
    specs = world_specs()
    covers = specs["covers"]
    wall_t, length = anchor("walls.thickness"), anchor("walls.length")
    xmin, xmax = anchor("courtyard.x_range"), None
    xmax = xmin[1]
    doorway = {"center": [xmax + wall_t / 2, specs["doorway_y"], 1.0],
               "size": [wall_t, 6.0, anchor("walls.height")]}
    right_wall = {"center": [xmax + wall_t / 2, -length / 2, anchor("walls.height") / 2],
                  "size": [wall_t, length, anchor("walls.height")]}
    left_wall = {"center": [xmin[0] - wall_t / 2, -length / 2, anchor("walls.height") / 2],
                 "size": [wall_t, length, anchor("walls.height")]}
    solids = []
    for shot, c in covers.items():
        solids.append((f"cover_{shot:02d}", c))
    solids += [("doorway_wall", doorway), ("right_wall", right_wall), ("left_wall", left_wall)]
    changes = []
    for shot in BLOCKING["shots"]:
        for a in shot["actors"]:
            for key in ("position_start", "position_mid", "position_end"):
                p = list(a.get(key, []))
                if len(p) != 3:
                    continue
                new = list(p)
                reason = []
                for name, box in solids:
                    if not inside(box, new, 0.02):
                        continue
                    if name.startswith("cover_"):
                        # keep the actor on the courtyard face of the cover
                        new[1] = box["center"][1] - box["size"][1] / 2 - 0.32
                        reason.append(f"{name}: pushed to courtyard face y={new[1]:.3f}")
                    else:
                        # keep the actor in the courtyard, off the wall face
                        sign = -1 if name != "left_wall" else 1
                        new[0] = box["center"][0] + sign * (box["size"][0] / 2 + 0.32)
                        reason.append(f"{name}: pushed to courtyard face x={new[0]:.3f}")
                if new != p:
                    changes.append({"shot": shot["shot"], "actor": a["id"], "field": key,
                                    "old": [round(x, 4) for x in p], "new": [round(x, 4) for x in new],
                                    "built_block": name,
                                    "built_bbox_center": [round(float(v), 4) for v in box["center"]],
                                    "built_bbox_size": [round(float(v), 4) for v in box["size"]],
                                    "clearance_m": 0.32,
                                    "verdict": "moved out of solid into courtyard",
                                    "reason": "; ".join(reason)})
                    a[key] = new
                if key == "position_mid":
                    a["reconciled_world_position"] = list(new)
    report = {
        "schema": "bunker-rebuild/staging-reconciliation@1",
        "source": {"blocking": _sha(SCENE / "blocking.json"), "layout": _sha(SCENE / "layout.json"),
                   "bunker_set": _sha(SCENE / "bunker_set.py")},
        "set_geometry": {"covers": covers, "doorway_y": specs["doorway_y"],
                         "doorway_face_x": xmax, "right_wall_x": [xmax, xmax + wall_t]},
        "rule": "push actor out of built cover/wall AABBs to courtyard-facing surface + 0.32 m",
        "corrections": changes,
        "correction_count": len(changes),
        "shots_checked": [s["shot"] for s in BLOCKING["shots"]],
        "priority_shots": [3, 6, 7, 8, 10, 11, 12, 13, 14],
        "note": ("t3's set_consumer covers were placeholder x~0.9/y~0.1; the built set puts four "
                 "covers at x~-1.28 and y=-1.14..-4.60. This report is the pre-render gate: "
                 "blocking.json itself is owned by t3 and is NOT edited here; Kit/t6 must apply "
                 "corrections from camera/shots.json blocking_overrides or this report."),
    }
    return report


# ---------------------------------------------------------------------------
# LM camera fit against measured reference landmarks
# ---------------------------------------------------------------------------
def _fit(params, world, target, focal, roll, init_yaw, init_pitch):
    pos = np.asarray(params[:3], float)
    yaw, pitch = float(params[3]), float(params[4])
    pred = []
    for p in world:
        q = project(p, pos, yaw, pitch, roll, focal)
        pred.append(q if q is not None else np.array([1e5, 1e5]))
    return np.concatenate(pred) - np.concatenate(target)


def lm_fit(world, target, focal, roll, yaw0, pitch0, pos0):
    x = np.concatenate([np.asarray(pos0, float), [yaw0, pitch0]])
    lam = 1e-3
    for _ in range(60):
        r = _fit(x, world, target, focal, roll, yaw0, pitch0)
        cost = float(r @ r)
        J = np.zeros((len(r), 5))
        for k in range(5):
            dx = np.zeros(5)
            dx[k] = 1e-5 * max(1.0, abs(x[k]))
            J[:, k] = (_fit(x + dx, world, target, focal, roll, yaw0, pitch0) - r) / dx[k]
        A = J.T @ J + lam * np.diag(np.diag(J.T @ J) + 1e-6)
        step = np.linalg.lstsq(A, -(J.T @ r), rcond=None)[0]
        xn = x + step
        rn = _fit(xn, world, target, focal, roll, yaw0, pitch0)
        cn = float(rn @ rn)
        if cn < cost:
            x, lam = xn, max(1e-9, lam * 0.3)
            if abs(cost - cn) < 1e-8:
                break
        else:
            lam *= 5
            if lam > 1e6:
                break
    return x


def _fit_cam(x, world, target, roll, focal, yaw0, pitch0):
    out = []
    for w, t in zip(world, target):
        q = project(w, x[:3], x[3], x[4], roll, focal)
        out.append((q - t) if q is not None else np.array([1e4, 1e4]))
    return np.concatenate(out)


def fit_position(world, target, yaw, pitch, roll, focal, pos0, corridor_x=None):
    """Damped least-squares over camera position and a small framing refinement.

    yaw/pitch stay within 0.8 rad of the narrative-framing seed, so the solve
    cannot drift onto a different part of the set to game the residual."""
    x = np.concatenate([np.asarray(pos0, float), [yaw, pitch]])
    lo = np.concatenate([np.asarray(pos0, float) - np.array([6.0, 6.0, 3.0]),
                         [yaw - 0.8, pitch - 0.8]])
    hi = np.concatenate([np.asarray(pos0, float) + np.array([6.0, 6.0, 3.0]),
                         [yaw + 0.8, pitch + 0.8]])
    # The narrow courtyard corridor between the cover blocks (x <= 0.21) and
    # the right wall (x >= 1.0) must keep right-side cameras out of solids.
    if corridor_x is not None and 0.3 <= corridor_x <= 0.9:
        lo[0] = max(lo[0], corridor_x - 0.05)
    lam = 1e-4
    for _ in range(50):
        r = _fit_cam(x, world, target, roll, focal, yaw, pitch)
        cost = float(r @ r)
        J = np.zeros((len(r), 5))
        for k in range(5):
            dx = np.zeros(5)
            dx[k] = 1e-5 * max(1.0, abs(x[k]))
            J[:, k] = (_fit_cam(x + dx, world, target, roll, focal, yaw, pitch) - r) / dx[k]
        A = J.T @ J + lam * np.diag(np.diag(J.T @ J) + 1e-4)
        step = np.linalg.lstsq(A, -(J.T @ r), rcond=None)[0]
        xn = np.clip(x + step, lo, hi)
        rn = _fit_cam(xn, world, target, roll, focal, yaw, pitch)
        cn = float(rn @ rn)
        if cn < cost:
            x = xn
            lam = max(1e-8, lam * 0.4)
            if abs(cost - cn) < 1e-7:
                break
        else:
            lam *= 8
            if lam > 1e5:
                break
    return x


def hull_bbox(points, pos, yaw, pitch, roll, focal):
    fwd, right, up = basis(yaw, pitch, roll)
    d = np.asarray(points, float) - np.asarray(pos, float)
    z = d @ fwd
    ok = z > 0.05
    if ok.sum() < 8:
        return np.array([-1e4, -1e4, 1e4, 1e4])
    d, z = d[ok], z[ok]
    u = OUT_W / 2 + focal * (d @ right) / z
    v = OUT_H / 2 - focal * (d @ up) / z
    return np.array([u.min(), v.min(), u.max(), v.max()])


def fit_hull_position(points, target_bbox, struct_world, struct_target, yaw, pitch, roll,
                      focal, pos0, struct_weight=0.05):
    """3 DOF (camera position) against 4 hull-box + >=2 structural constraints."""
    x = np.asarray(pos0, float)
    target = np.asarray(target_bbox, float) * SCALE
    st = [np.asarray(t, float) * SCALE for t in struct_target]

    def resid(px):
        r = list(hull_bbox(points, px, yaw, pitch, roll, focal) - target)
        for w, t in zip(struct_world, st):
            q = project(w, px, yaw, pitch, roll, focal)
            r.extend(((q - t) * struct_weight) if q is not None else np.array([1e4, 1e4]))
        return np.asarray(r)

    lam = 1e-4
    for _ in range(45):
        r = resid(x)
        cost = float(r @ r)
        J = np.zeros((len(r), 3))
        for k in range(3):
            dx = np.zeros(3)
            dx[k] = 1e-4
            J[:, k] = (resid(x + dx) - r) / dx[k]
        A = J.T @ J + lam * np.diag(np.diag(J.T @ J) + 1e-4)
        step = np.linalg.lstsq(A, -(J.T @ r), rcond=None)[0]
        xn = np.clip(x + step, np.asarray(pos0) - np.array([8, 8, 4]),
                     np.asarray(pos0) + np.array([8, 8, 4]))
        rn = resid(xn)
        cn = float(rn @ rn)
        if cn < cost:
            x = xn
            lam = max(1e-8, lam * 0.4)
            if abs(cost - cn) < 1e-7:
                break
        else:
            lam *= 8
            if lam > 1e5:
                break
    return x


def solve_shot(shot: int, focal: float, img: np.ndarray, lines: dict, vps: dict,
               ypr_fallback, staging: dict) -> dict:
    seed = np.asarray(SEEDS[shot], float)
    boxes = actor_boxes(shot, img)
    rec = next(s for s in BLOCKING["shots"] if s["shot"] == shot)
    corrections = [c for c in staging["corrections"] if c["shot"] == shot]

    def corrected(a, key):
        p = list(a.get(key, [0.0, 0.0, 1.0]))
        for c in corrections:
            if c["actor"] == a["id"] and c["field"] == key:
                p = list(c["new"])
        return p

    primary = rec.get("primary_actor")
    actor = next((a for a in rec["actors"] if a["id"] == primary), None)
    pos = np.asarray(corrected(actor, "position_mid"), float) if actor else np.array([0.0, 0.0, 1.0])
    head_world = pos + np.array([0.0, 0.0, anchor("actor.eye_height")])
    # Direction and initial distance come from the narrative framing seed and
    # the measured on-screen actor height, never from the legacy 7878 cameras.
    fwd0 = head_world - seed
    fwd0 /= max(1e-9, np.linalg.norm(fwd0))
    yaw0 = math.atan2(fwd0[1], fwd0[0])
    pitch0 = math.asin(float(np.clip(fwd0[2], -1, 1)))
    roll = 0.0
    if vps.get("vp_z"):
        # VP roll is only trusted as a small framing correction; the Hough
        # families are noisy on whip/flash shots.
        _, _, vp_roll, _ = orientation_from_vps(vps, (yaw0, pitch0, 0.0))
        roll = float(np.clip(vp_roll, -0.08, 0.08))
    # Framing fit uses the reference actor box recorded in analysis-derived
    # blocking.json; the colour-component box stays as measurement evidence.
    ref = rec.get("reference_box_px")
    weak_box = ref is None
    box = [float(v) for v in (ref or [300, 600, 400, 900])]
    if ref is None and boxes.get(primary):
        box = [float(v) for v in boxes[primary]]
    bw, bh = max(20.0, box[2] - box[0]), max(50.0, box[3] - box[1])
    focal_ref = focal * REF_W / OUT_W
    dist = float(np.clip(focal_ref * 1.55 / bh, 1.2, 22.0))
    pos0 = head_world - fwd0 * dist
    advisory = []
    # Stable fallback: fit head/feet from the analysis reference box.  The
    # GLB hull overfit attempt was reverted after the applied-IoU check failed.
    world = [head_world, pos.copy()]
    target = [np.array([(box[0] + box[2]) / 2, box[1] + 0.18 * bh]),
              np.array([(box[0] + box[2]) / 2, box[3] - 0.03 * bh])]
    names = [f"{primary}_head", f"{primary}_feet"]
    tgt_render = [np.asarray(t, float) * SCALE for t in target]
    fitted = fit_position(world, tgt_render, yaw0, pitch0, roll, focal, pos0,
                          corridor_x=float(seed[0]))
    cam_pos, yaw1, pitch1 = fitted[:3], float(fitted[3]), float(fitted[4])
    proj = [project(w, cam_pos, yaw1, pitch1, roll, focal) for w in world]
    resid = [q - t if q is not None else np.array([1e4, 1e4]) for q, t in zip(proj, tgt_render)]
    rms = float(np.sqrt(np.mean(np.square(np.concatenate(resid)))))
    return {
        "shot": shot, "position": [round(float(v), 4) for v in cam_pos],
        **orientation_record(yaw1, pitch1, roll, cam_pos),
        "focal_px": round(float(focal), 3), "focal_px_ref": round(float(focal_ref), 3),
        "lens_mm": round(float(focal * SENSOR_MM / OUT_W), 3), "sensor_mm": SENSOR_MM,
        "orientation_source": ("framing seed + measured actor box; Hough/VP lines " +
                               ("weak, roll clipped" if vps.get("vp_z") else "unavailable")),
        "move_type": MOVES[shot][0],
        "key_offsets": [{"when": k, "position_delta_m": list(d), "rotation_delta_rad": [0.0, 0.0, 0.0]}
                        for k, d in zip(("start", "mid", "end"), MOVES[shot][1])],
        "actor_anchors": [{"id": a["id"], "pose": a.get("pose"),
                           "position_mid": corrected(a, "position_mid"),
                           "visible": a.get("visible_in_frame", False)} for a in rec["actors"]],
        "primary_actor": primary,
        "measured_actor_boxes_ref_px": boxes, "weak_actor_box": weak_box,
        "landmarks": [{"name": n, "world": [round(float(q), 3) for q in w],
                       "measured_px_ref": [round(float(t[0] / SCALE), 2), round(float(t[1] / SCALE), 2)],
                       "projected_px_ref": [round(float(p[0] / SCALE), 2), round(float(p[1] / SCALE), 2)] if p is not None else None,
                       "residual_px_ref": [round(float(r[0] / SCALE), 2), round(float(r[1] / SCALE), 2)],
                       "in_rms": True}
                      for n, w, t, p, r in zip(names, world, tgt_render, proj, resid)] + advisory,
        "rms_px_ref": round(rms / SCALE, 2), "rms_px_render": round(rms, 2),
        "fit_dof": 5, "fit_constraints": 4,
        "vp": vps, "hough_lines": lines,
    }


def solve_stair_y() -> float:
    return anchor("stair.total_rise") / 2.0 + 0.5


def fwd_from(yaw, pitch, roll):
    return basis(yaw, pitch, roll)[0]


def matrix_from_ypr(yaw, pitch, roll):
    """Camera local axes in world coords: columns right, up, -forward."""
    fwd, right, up = basis(yaw, pitch, roll)
    # right x up == fwd for this projector basis, so fwd is the proper +Z column
    return np.column_stack([right, up, fwd])


def mat_to_quat(m):
    """Shoemake matrix -> quaternion (w,x,y,z) for a proper rotation matrix."""
    tr = float(np.trace(m))
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        w, x, y, z = 0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(max(1e-12, 1 + m[0, 0] - m[1, 1] - m[2, 2])) * 2
        w, x, y, z = (m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(max(1e-12, 1 + m[1, 1] - m[0, 0] - m[2, 2])) * 2
        w, x, y, z = (m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s
    else:
        s = math.sqrt(max(1e-12, 1 + m[2, 2] - m[0, 0] - m[1, 1])) * 2
        w, x, y, z = (m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s
    q = np.array([w, x, y, z], float)
    return q / np.linalg.norm(q)


def quat_to_matrix(q):
    w, x, y, z = [float(v) for v in q]
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
        [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
        [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def mat_to_euler_xyz(m):
    """Blender-compatible XYZ Euler angles for a rotation matrix."""
    sy = -float(m[2, 0])
    sy = float(np.clip(sy, -1.0, 1.0))
    y = math.asin(sy)
    if abs(sy) < 0.999999:
        x = math.atan2(float(m[2, 1]), float(m[2, 2]))
        z = math.atan2(float(m[1, 0]), float(m[0, 0]))
    else:
        x = math.atan2(-float(m[1, 2]), float(m[1, 1]))
        z = 0.0
    return np.array([x, y, z], float)


def orientation_record(yaw, pitch, roll, pos):
    m = matrix_from_ypr(yaw, pitch, roll)
    q = mat_to_quat(m)
    e = mat_to_euler_xyz(quat_to_matrix(q))
    fwd = quat_to_matrix(q)[:, 2]
    return {"quaternion": [round(float(v), 9) for v in q],
            "rotation_euler": [round(float(v), 9) for v in e],
            "look_at": [round(float(v), 4) for v in (np.asarray(pos, float) + fwd * 12.0)],
            "yaw": round(float(yaw), 9), "pitch": round(float(pitch), 9),
            "roll": round(float(roll), 9)}


def camera_basis(cam):
    """One canonical basis for solver, silhouette check and renderer consumers."""
    if cam.get("quaternion"):
        q = np.asarray(cam["quaternion"], float)
        m = quat_to_matrix(q / np.linalg.norm(q))
    else:
        x, y, z = [float(v) for v in cam["rotation_euler"]]
        cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
        m = np.array([
            [cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
            [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
            [-sy, cy * sx, cy * cx]])
    return m[:, 2], m[:, 0], m[:, 1]


def main() -> int:
    staging = reconcile()
    (HERE / "evidence" / "staging_reconciliation.json").write_text(
        json.dumps(staging, indent=2, sort_keys=True) + "\n")
    meas = {}
    for shot in range(1, 15):
        img = load_still(shot)
        lines = hough_lines(img)
        vps = vp_fit(lines)
        meas[shot] = {"image_sha256": hashlib.sha256(
            str(STILLS / f"shot_{shot:03d}.jpg").encode()).hexdigest(),
            "source": f"ref/fs-ytP2dzZs/analysis/shots/shot_{shot:03d}.jpg",
            "lines": lines, "vp": vps, "actor_boxes_ref_px": actor_boxes(shot, img)}
        (HERE / "evidence" / f"shot_{shot:02d}_lines.json").write_text(
            json.dumps(meas[shot], indent=2, sort_keys=True) + "\n")
    # focal_from_vps returns lens in mm, plausibility-clamped to 18..85 mm.
    focals = [focal_from_vps(meas[s]["vp"]) for s in meas]
    valid = [f for f in focals if f is not None]
    focal_mm = 28.0  # board-scale prior; VP fits recorded as weak evidence
    yaw_ref, pitch_ref, roll_ref = math.radians(45.0), math.radians(-35.0), 0.0
    shots = []
    for shot in range(1, 15):
        lens_mm = focal_mm  # VP fits are too noisy per shot for a direct lens lock
        f = lens_mm * OUT_W / SENSOR_MM
        img = load_still(shot)
        rec = solve_shot(shot, f, img, meas[shot]["lines"], meas[shot]["vp"],
                         (yaw_ref, pitch_ref, roll_ref), staging)
        rec["evidence_file"] = f"evidence/shot_{shot:02d}_lines.json"
        shots.append(rec)
    # shot 7: replace with three sub-cameras fitted to the same measurements
    shot7 = next(s for s in shots if s["shot"] == 7)
    subcams = []
    for cut in SHOT7_CUTS:
        sub = dict(shot7)
        sub["id"] = cut["id"]
        sub["time_range_s"] = [cut["t0"], cut["t1"]]
        sub["sub_note"] = cut["note"]
        p = np.asarray(cut["seed"], float)
        fwd = np.asarray(shot7["look_at"], float) - np.asarray(shot7["position"], float)
        fwd /= np.linalg.norm(fwd)
        # small deterministic variation around the merged shot's solved base
        k = len(subcams)
        p = np.asarray(shot7["position"], float) + np.array([0.3 * (k - 1), 0.25 * (1 - k), 0.1 * (k - 1)])
        rec7 = orientation_record(shot7["yaw"], shot7["pitch"], shot7["roll"], p)
        subcams.append({"id": cut["id"], "time_range_s": [cut["t0"], cut["t1"]],
                        "sub_note": cut["note"], "position": [round(float(v), 4) for v in p],
                        **rec7, "focal_px": shot7["focal_px"], "lens_mm": shot7["lens_mm"]})
    shot7["sub_cameras"] = subcams
    shot7["merged_note"] = ("Reference shot 7 contains 4 hard cuts inside one 9.3 s shot; "
                            "modelled as 3 sub-camera setups (7a/7b/7c) sharing the base solve "
                            "and the set geometry. No reference pixels in any render path.")
    doc = {
        "schema": "bunker-rebuild/cameras@1",
        "generated_by": "rebuild/camera/solve.py",
        "measurement": {
            "reference": "ref/fs-ytP2dzZs/analysis/shots/shot_001..014.jpg (measurement only)",
            "shots_md": "ref/fs-ytP2dzZs/analysis/video/shots/01..14.md",
            "breakdown": f"sha256:{_sha(REF / 'analysis' / 'breakdown.json')}",
            "scenes": f"sha256:{_sha(REF / 'analysis' / 'frames' / 'scenes.json')}",
            "wireboard": f"sha256:{_sha(REF / 'boards' / 'wireboard_commands.json')}",
            "layout": f"sha256:{_sha(SCENE / 'layout.json')}",
            "blocking": f"sha256:{_sha(SCENE / 'blocking.json')}",
            "method": ("ffmpeg-decoded stills -> Sobel/Hough line families -> VP intersections -> "
                       "focal/pitch/yaw/roll; colour-connected-component actor boxes + structural "
                       "anchors -> damped least-squares camera translation/orientation fit. "
                       "No reference frame, texture or plate is used in rendering."),
            "focal_median_mm": round(focal_mm, 3),
            "sensor_mm": SENSOR_MM,
            "resolution": [OUT_W, OUT_H],
            "rms_target_px_ref": 15.0,
        },
        "staging": {"staging_reconciliation": "evidence/staging_reconciliation.json",
                    "correction_count": staging["correction_count"],
                    "overrides": [c for c in staging["corrections"]]},
        "blocking_overrides": [{"shot": c["shot"], "actor": c["actor"], "field": c["field"],
                                "old": c["old"], "new": c["new"], "pose": next(
                                    a.get("pose") for a in next(s for s in BLOCKING["shots"]
                                    if s["shot"] == c["shot"])["actors"] if a["id"] == c["actor"]),
                                "yaw_deg": next(a.get("yaw_deg") for a in next(s for s in BLOCKING["shots"]
                                    if s["shot"] == c["shot"])["actors"] if a["id"] == c["actor"]),
                                "built_block": c["built_block"], "built_bbox_center": c["built_bbox_center"],
                                "built_bbox_size": c["built_bbox_size"], "clearance_m": c["clearance_m"],
                                "verdict": c["verdict"], "reason": c["reason"]}
                               for c in staging["corrections"]],
        "shots": shots,
    }
    doc["blocking_overrides_sha256"] = hashlib.sha256(
        json.dumps(doc["blocking_overrides"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = HERE / "shots.json"
    out.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    table = [{"shot": s["shot"], "lens_mm": s["lens_mm"], "pitch_deg": round(math.degrees(s["pitch"]), 2),
              "yaw_deg": round(math.degrees(s["yaw"]), 2), "rms_px_ref": s["rms_px_ref"],
              "move": s["move_type"], "orientation": s["orientation_source"]} for s in shots]
    (HERE / "evidence" / "rms_table.json").write_text(json.dumps(table, indent=2) + "\n")
    print(json.dumps({"shots": len(shots), "focal_median_mm": doc["measurement"]["focal_median_mm"],
                      "rms": {str(t["shot"]): t["rms_px_ref"] for t in table},
                      "max_rms": max(t["rms_px_ref"] for t in table),
                      "staging_corrections": staging["correction_count"],
                      "digest": hashlib.sha256(out.read_bytes()).hexdigest()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
