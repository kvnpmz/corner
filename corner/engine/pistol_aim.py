"""Place and check the animated pistol insert. All frames are local to the take."""

import marv_pistol as pistol
import numpy as np
from mesh_checks import triangles
from model import ease, ry, rz


def place(local, shoulder, target, *, reach=0.96, plate=0.0, rise=0.0, push=0.0, swing=5.0, level=True):
    """Origin and rotation for Mesh.at. At the flash, the muzzle is reach + plate
    metres along the line. Optional rise (degrees) and push (metres) ease in
    over swing frames, settling one frame early. level=False keeps the take's roll.
    """
    shoulder = np.asarray(shoulder, float)
    delta = np.asarray(target, float) - shoulder
    distance = np.linalg.norm(delta)
    if not (0 < reach + plate < distance and swing > 0 and np.isfinite(distance)):
        raise ValueError("place the muzzle between shoulder and target and use a positive swing")
    direction = delta / distance
    peak = pistol.muzzle(pistol.PEAK)
    barrel = peak[:3, 0]
    heading = ry(np.degrees(np.arctan2(direction[0], direction[2])) - 90)
    pitch = np.degrees(np.arcsin(direction[1]))
    trim = peak[:3, :3].T
    if not level:
        pitch -= np.degrees(np.arcsin(barrel[1]))
        trim = ry(np.degrees(np.arctan2(barrel[2], barrel[0])))
    turn = heading @ rz(pitch) @ trim
    pivot = peak[:3, 3] - reach * (turn.T @ direction)
    still = ease((pistol.PEAK - 1 - local) / swing)
    turn = heading @ rz(pitch - rise * still) @ trim
    return shoulder - turn @ pivot + direction * (plate - push * still), turn


def ray(local, shoulder, target, **options):
    """World muzzle and unit direction of the drawn barrel, including recoil."""
    at, turn = place(local, shoulder, target, **options)
    track = pistol.muzzle(local)
    d = turn @ track[:3, 0]
    return at + turn @ track[:3, 3], d / np.linalg.norm(d)


def ray_gap(at, d, point):
    delta = point - at
    return np.linalg.norm(delta - max(0, delta @ d) * d)


def separation(at, d, mesh):
    """Conservative lower bound in metres for a forward ray and a mesh.

    Each projection bounds the entire triangle. Use the best separating
    plane per triangle. A zero means clearance could not be proven.
    """
    t = triangles(mesh) - at
    if not len(t):
        raise ValueError("empty obstacle")
    # Triangles entirely behind the muzzle.
    gap = -(t @ d).max(axis=1)
    # Project onto the plane perpendicular to the ray. The closest
    # point on a projected edge gives a candidate separating normal.
    q = t - (t @ d)[:, :, None] * d
    for i in range(3):
        a = q[:, i]
        edge = q[:, i - 1] - a
        size = (edge * edge).sum(1)
        frac = np.divide(-(a * edge).sum(1), size, out=np.zeros_like(size), where=size > 0)
        normal = a + edge * np.clip(frac, 0, 1)[:, None]
        length = np.linalg.norm(normal, axis=1, keepdims=True)
        normal /= np.where(length > 1e-12, length, 1.0)
        gap = np.maximum(gap, np.einsum("ijk,ik->ij", q, normal).min(1))
    return max(0.0, float(gap.min()))


def check_insert(
    shoulder, target, obstacles, *, frames=(pistol.PEAK,), margin=0.0, tolerance=0.001, **options
):
    """Verify the flash and clear every requested ray through open space.

    Supply a mapping of names to meshes or lens points, or a function
    of the local frame returning one. Return the smallest proven gaps.
    """
    at, d = ray(pistol.PEAK, shoulder, target, **options)
    if not ray_gap(at, d, target) < tolerance or (target - at) @ d <= 0:
        raise AssertionError("missed target")
    if margin < 0:
        raise ValueError("negative clearance")
    closest = {}
    for f in dict.fromkeys([pistol.PEAK, *frames]):
        at, d = ray(f, shoulder, target, **options)
        scene = obstacles(f) if callable(obstacles) else obstacles
        for name, obj in scene.items():
            if isinstance(obj, (np.ndarray, list, tuple)) and len(obj) == 3 and np.isscalar(obj[0]):
                gap = ray_gap(at, d, np.asarray(obj))
            else:
                gap = separation(at, d, obj)
            if not gap > max(margin, 1e-9):
                raise AssertionError((name, f, gap, margin))
            closest[name] = min(closest.get(name, np.inf), gap)
    return closest
