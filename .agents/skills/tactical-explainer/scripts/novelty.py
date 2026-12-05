#!/usr/bin/env python3
"""Fail the run if this film is the previous film with a new label.

Compares AUTHORED SCENE STRUCTURE, not pixels: the wall footprint, the cover footprint, the camera
keys and the blocking diagram, each normalised into the set's own bounding box. Pixels are a bad
judge — 008 vs 007 scored 0.18 RMSE while being the same film with the camera nudged. Structure is
what makes a film a different place.

Usage:
  python3 scripts/novelty.py PROJECT --vs REFERENCE [--min-camera 0.10] [--min-blocking 0.12]

PROJECT is a film project (reads its film.json -> structure file, e.g. scene.json).
REFERENCE is another film project, or a structure .json directly.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

GRID = 48  # occupancy cells per side, over the union footprint


def fail(msg: str) -> None:
    raise SystemExit(f"novelty: {msg}")


def load_structure(path: Path) -> dict:
    path = path.resolve()
    if path.is_dir():
        film = json.loads((path / "film.json").read_text())
        rel = film.get("structure") or "scene.json"
        path = path / rel
    if not path.exists():
        fail(f"no structure file at {path}")
    s = json.loads(path.read_text())
    for key in ("walls", "crates", "cameraKeys", "blocking"):
        if key not in s:
            fail(f"{path} has no '{key}'")
    return s


def boxes(s: dict) -> list[dict]:
    return [b for b in (s.get("walls") or []) + (s.get("crates") or [])]


def bounds(a: dict, b: dict):
    xs, zs = [], []
    for s in (a, b):
        for box in boxes(s):
            c, h = box["center"], box["half"]
            xs += [c[0] - h[0], c[0] + h[0]]
            zs += [c[2] - h[2], c[2] + h[2]]
    if not xs:
        fail("a structure has no walls or crates")
    pad = 0.5
    return min(xs) - pad, min(zs) - pad, max(xs) + pad, max(zs) + pad


def occupancy(items: list[dict], bb, grid: int = GRID):
    x0, z0, x1, z1 = bb
    sx, sz = (x1 - x0) / grid, (z1 - z0) / grid
    cells = [[0.0] * grid for _ in range(grid)]
    for box in items:
        c, h = box["center"], box["half"]
        for j in range(grid):
            z = z0 + (j + 0.5) * sz
            if not (c[2] - h[2] <= z <= c[2] + h[2]):
                continue
            for i in range(grid):
                x = x0 + (i + 0.5) * sx
                if c[0] - h[0] <= x <= c[0] + h[0]:
                    cells[j][i] = 1.0
    return cells


def overlap(a, b) -> float:
    """Footprint IoU: 1 = the same shape in the same place, 0 = nothing shared."""
    inter = union = 0.0
    for ra, rb in zip(a, b):
        for va, vb in zip(ra, rb):
            inter += min(va, vb)
            union += max(va, vb)
    return inter / union if union else 0.0


def keyed(points: list[dict], at: float):
    pts = sorted(points, key=lambda p: p["at"])
    if at <= pts[0]["at"]:
        return pts[0]
    for p, q in zip(pts, pts[1:]):
        if at <= q["at"]:
            t = (at - p["at"]) / (q["at"] - p["at"]) if q["at"] > p["at"] else 0.0
            return {"at": at,
                    "pos": [p["pos"][k] + (q["pos"][k] - p["pos"][k]) * t for k in range(3)],
                    "look": [p["look"][k] + (q["look"][k] - p["look"][k]) * t for k in range(3)]}
    return pts[-1]


def camera_distance(a: dict, b: dict) -> float:
    ta = max(p["at"] for p in a["cameraKeys"])
    tb = max(p["at"] for p in b["cameraKeys"])
    total = 0.0
    n = 17
    for i in range(n):
        f = i / (n - 1)
        pa = keyed(a["cameraKeys"], f * ta)
        pb = keyed(b["cameraKeys"], f * tb)
        total += sum((pa["pos"][k] - pb["pos"][k]) ** 2 for k in range(3)) ** 0.5
        total += 0.5 * sum((pa["look"][k] - pb["look"][k]) ** 2 for k in range(3)) ** 0.5
    return total / n


def path_points(points: list) -> list[tuple[float, float]]:
    """Blocking keys are [frame, x, z] and may be given at irregular frames."""
    pts = sorted(points, key=lambda p: p[0])
    return [(p[1], p[2]) for p in pts]


def sample_path(points: list, n: int = 33) -> list[tuple[float, float]]:
    pts = sorted(points, key=lambda p: p[0])
    f0, f1 = pts[0][0], pts[-1][0]
    out = []
    for i in range(n):
        f = f0 + (f1 - f0) * i / (n - 1)
        if f <= pts[0][0]:
            out.append((pts[0][1], pts[0][2]))
            continue
        for p, q in zip(pts, pts[1:]):
            if f <= q[0]:
                t = (f - p[0]) / (q[0] - p[0]) if q[0] > p[0] else 0.0
                out.append((p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t))
                break
        else:
            out.append((pts[-1][1], pts[-1][2]))
    return out


def blocking_distance(a: dict, b: dict) -> float:
    total = 0.0
    count = 0
    for actor in ("blue", "red"):
        pa = sample_path(a["blocking"].get(actor, []))
        pb = sample_path(b["blocking"].get(actor, []))
        if not pa or not pb:
            continue
        for x, z in pa:
            total += min(((x - u) ** 2 + (z - v) ** 2) ** 0.5 for u, v in pb)
            count += 1
    return total / count if count else 0.0


def main() -> None:
    args = sys.argv[1:]
    if "--vs" not in args:
        raise SystemExit(__doc__)
    root = Path(args[0]).resolve()
    ref = Path(args[args.index("--vs") + 1]).resolve()
    min_camera = float(args[args.index("--min-camera") + 1]) if "--min-camera" in args else 0.10
    min_blocking = float(args[args.index("--min-blocking") + 1]) if "--min-blocking" in args else 0.12

    here, there = load_structure(root), load_structure(ref)
    bb = bounds(here, there)
    scale = max(bb[2] - bb[0], bb[3] - bb[1])

    wall_iou = overlap(occupancy(here["walls"], bb), occupancy(there["walls"], bb))
    crate_iou = overlap(occupancy(here["crates"], bb), occupancy(there["crates"], bb))
    cam = camera_distance(here, there) / scale
    block = blocking_distance(here, there) / scale

    beats_here = here.get("beats")
    beats_there = there.get("beats")
    rows = [
        ("wall footprint", "iou", wall_iou, 0.55, "room silhouette"),
        ("cover footprint", "iou", crate_iou, 0.55, "crate arrangement"),
        ("camera keys", "far", cam, min_camera, "camera path"),
        ("blocking", "far", block, min_blocking, "actor routes"),
    ]
    failures = []
    print(f"comparing {root.name}  vs  {ref.name}")
    for name, kind, value, limit, what in rows:
        if kind == "iou":
            ok = value <= limit
            detail = f"footprint overlap {value:.2f}"
            rule = f"<= {limit:.2f}"
        else:
            ok = value >= limit
            detail = f"mean separation {value:.3f}"
            rule = f">= {limit:.2f}"
        print(f"  {name:16s} {detail:26s} {rule:10s} {'ok' if ok else 'TOO SIMILAR'}  ({what})")
        if not ok:
            failures.append(f"{name} too similar: {detail} ({what})")
    print(f"  beats            {beats_here} vs {beats_there}  (free, reported only)")
    if failures:
        print("FAIL")
        for f in failures:
            print(f"  {f}")
        print("  fix: author a different set and a different blocking; moving the camera is not enough.")
        raise SystemExit(1)
    print("PASS  (different room, different cover, different camera, different blocking)")


if __name__ == "__main__":
    main()
