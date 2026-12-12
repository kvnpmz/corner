#!/usr/bin/env python3
"""Numeric geometry checks for Sculta, ported from blender-modeler/check_geometry.py.

The rule is unchanged: findings are numbers with tolerances, never "looks wrong".
Every finding carries a machine code, a severity, measured / expected / delta and
the tolerance used to decide. Sculta answers mesh health and contact questions in
`sculta eval --json --critique`; this script parses that single observation plus
the scene GLB (for per-part vertex samples) instead of reimplementing a BVH.

Pure Python 3 + numpy. No Blender, no network.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

EXIT_CLEAN = 0
EXIT_TOOL = 1
EXIT_USAGE = 2
EXIT_FINDINGS = 3
EXIT_NO_CHANGE = 4
EXIT_STRICT = 5

# Exit precedence (highest first): strict/invariant failure 5 > tool/IO error 1
# > failed expect-change gate 4 > geometry findings 3 > clean 0. Tool/IO errors
# return before a report exists; the other four are selected in main().

DEFAULT_SCULTA = "/workspace/tools/sculta/target/release/sculta"
RAY_DIRS = np.array(
    [(0.0123, 0.0071, 1.0), (-0.0093, 0.0157, -1.0), (0.577, 0.5953, 0.5587)]
)
RAY_DIRS /= np.linalg.norm(RAY_DIRS, axis=1, keepdims=True)
SAMPLE_CAP = 64          # vertices per part used for distance / inside queries
CONTACT_SAMPLE_MAX = 512  # adaptive cap for contact distance (large parts need more than 64)
CONTACT_SAMPLE_STEP = 0.5  # target metres per sampled vertex along a part's bbox diagonal
DEPTH_PAIR_CAP = 60      # default for --depth-pairs: first N embedded pairs get a depth estimate
TRI_CHUNK = 2048         # ray/triangle batching, keeps memory bounded


class ToolError(Exception):
    """External tool failed or returned unreadable data -> exit 1."""


class DependencyError(ToolError):
    """An optional runtime dependency is unavailable (blocked install, broken env)."""


def _require(module, purpose):
    """Import a third-party module, or raise DependencyError with an actionable message.

    Contact sampling needs trimesh + scipy. They are normally installed; if the
    environment blocks them the caller must see exit 1 and a reason, never a bare
    traceback from inside a hot loop.
    """
    try:
        return __import__(module, fromlist=["_"])
    except ImportError as ex:  # noqa: BLE001 - re-raised as a typed tool error
        raise DependencyError(
            f"missing optional dependency '{module}' needed for {purpose}. "
            f"Install it (pip install {module.split('.')[0]}) or run without contact sampling."
        ) from ex


# --------------------------------------------------------------------------
# Small numeric helpers
# --------------------------------------------------------------------------

def _fmt_num(v):
    if v is None:
        return "n/a"
    if isinstance(v, (bool, np.bool_)):
        return str(int(v))
    return f"{float(v):.6g}"


def _fmt_val(v):
    if isinstance(v, (list, tuple, np.ndarray)):
        return "[" + ", ".join(_fmt_num(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}: {_fmt_num(x)}" for k, x in sorted(v.items(), key=lambda kv: str(kv[0]))) + "}"
    return _fmt_num(v)


def _delta(measured, expected):
    if measured is None or expected is None:
        return None
    try:
        m = np.asarray(measured, dtype=float)
        e = np.asarray(expected, dtype=float)
    except (TypeError, ValueError):
        return None  # categorical values (e.g. tag dicts) carry an explicit delta
    return (m - e).tolist() if m.ndim else float(m - e)


def _finding(code, severity, subject, measured, expected, tol, message, **extra):
    """Every finding has measured / expected / delta / tolerance, even counts."""
    f = {
        "code": code,
        "severity": severity,
        "subject": subject,
        "measured": measured,
        "expected": expected,
        "delta": _delta(measured, expected),
        "tolerance": tol,
        "message": message,
    }
    f.update(extra)
    return f


def _bbox_gap(a, b):
    a_min, a_max = np.asarray(a["bbox_min"]), np.asarray(a["bbox_max"])
    b_min, b_max = np.asarray(b["bbox_min"]), np.asarray(b["bbox_max"])
    g = np.maximum.reduce([b_min - a_max, a_min - b_max, np.zeros(3)])
    return float(np.linalg.norm(g))


def _sample(coords, cap=SAMPLE_CAP):
    if len(coords) == 0:
        return coords
    return coords[:: max(1, len(coords) // cap)][:cap]


def _point_distance(a, b):
    """Minimum distance between two small point clouds (numpy, no BVH)."""
    if len(a) == 0 or len(b) == 0:
        return math.inf
    d2 = ((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2)
    return float(np.sqrt(d2.min()))


def _contact_sample(name, g, cache):
    """Build one unprocessed trimesh for a part, cached for the whole check.

    `process=False` is essential: the GLB reader already applies node transforms
    and fixes primitive index offsets, and trimesh must not merge, repair or
    re-index the triangles. Also cache the world-space vertices and a vertex
    k-d tree (used only as a sound short-circuit: a vertex pair within tol
    proves surface proximity without a full mesh query) and per-triangle AABB
    bounds for the exact kernel's broad phase.
    """
    if name in cache:
        return cache[name]
    coords = np.asarray(g["coords"], dtype=float) if g is not None else np.empty((0, 3))
    tris = np.asarray(g.get("tris", []), dtype=np.int64) if g is not None else np.empty((0, 3), dtype=np.int64)
    mesh = None
    if len(coords) and len(tris):
        mesh = _require("trimesh", "contact sampling").Trimesh(
            vertices=coords, faces=tris, process=False
        )
    tree = None
    tri_min = tri_max = np.empty((0, 3))
    if len(coords):
        cKDTree = _require("scipy.spatial", "contact sampling").cKDTree
        tree = cKDTree(coords)
    if mesh is not None:
        tris = np.asarray(mesh.triangles, dtype=float)
        tri_min, tri_max = tris.min(axis=1), tris.max(axis=1)
    cache[name] = (mesh, coords, tree, tri_min, tri_max)
    return cache[name]


def _contact_distance(a, b, tol):
    """Distance between two part surfaces, using exact trimesh proximity.

    Every vertex of A is queried against B's surface and every vertex of B
    against A's surface, taking the minimum. This finds face-to-face and
    resting contacts even when no vertex of one part is near a vertex of the
    other. It is a cheap proxy for true triangle-to-triangle distance, not a
    replacement for it: two triangles crossing only in their interiors, far
    from every vertex, can still be missed (Sculta's critique is the authority
    for those intersections). Distances above tolerance are not measured
    precisely -- the caller only needs to know that no contact exists.

    With `rtree` installed the query is `trimesh.proximity.closest_point`.
    Without it (this environment) a vectorised per-triangle AABB test is a
    sound broad phase: a triangle whose box is further than `tol` from a query
    point cannot be within `tol`. Surviving candidates are measured with
    trimesh's own exact point-to-triangle kernel `_corresponding` (the kernel
    behind `closest_point_naive`). No BVH is written here.
    """
    ma, va, ka, amin_a, amax_a = a
    mb, vb, kb, bmin_b, bmax_b = b
    if len(va) == 0 or len(vb) == 0:
        return math.inf, "vertex_sample"
    # Sound early accept: a vertex-to-vertex hit is an upper bound on the
    # surface distance, so no mesh query is needed once proximity is proven.
    d_cb, _ = ka.query(vb)
    best = float(np.min(d_cb))
    if best <= tol:
        return best, "vertex_sample"
    if ma is None or mb is None:
        # Triangles absent (tiny synthetic fixtures): vertex clouds only.
        d_ca, _ = kb.query(va)
        best = min(best, float(np.min(d_ca)))
        return best, "vertex_sample"
    import importlib.util
    _require("trimesh", "contact sampling")
    from trimesh.proximity import _corresponding, closest_point

    use_rtree = importlib.util.find_spec("rtree") is not None

    def surface_min(mesh, points, tri_lo, tri_hi):
        """Min distance from points to mesh surface, or inf if > tol."""
        if use_rtree:
            # Preferred path when rtree is present: trimesh's cached triangle
            # tree limits candidates and returns exact closest points.
            _, d, _ = closest_point(mesh, np.asarray(points, dtype=float))
            return float(np.min(d)) if len(d) else math.inf
        tris = np.asarray(mesh.triangles, dtype=float)
        if not len(tris):
            return math.inf
        local = math.inf
        for start in range(0, len(points), 64):
            q = np.asarray(points[start:start + 64], dtype=float)
            # Lower bound on each point/triangle pair from the triangle's AABB.
            gap = np.maximum(
                np.maximum(tri_lo[None, :, :] - q[:, None, :],
                           q[:, None, :] - tri_hi[None, :, :]),
                0.0,
            )
            near = np.flatnonzero(np.einsum("ntk,ntk->nt", gap, gap) <= tol * tol)
            if not len(near):
                continue
            qi, ti = np.divmod(near, len(tris))
            close = _corresponding(tris[ti], q[qi])
            diff = close - q[qi]
            local = min(local, float(np.sqrt(np.min(np.einsum("ij,ij->i", diff, diff)))))
        return local

    for mesh, points, tri_lo, tri_hi in ((mb, va, bmin_b, bmax_b), (ma, vb, amin_a, amax_a)):
        best = min(best, surface_min(mesh, points, tri_lo, tri_hi))
        if best <= tol:
            break
    return best, "trimesh_proximity"


# --------------------------------------------------------------------------
# Ray parity inside/outside test (source uses 3 rays, majority vote)
# --------------------------------------------------------------------------

def _ray_hit_count(points, tris, direction, eps):
    """How many times `direction` from each point hits the triangle soup."""
    hits = np.zeros(len(points), dtype=np.int32)
    if len(points) == 0 or len(tris) == 0:
        return hits
    if np.asarray(tris).ndim != 3 or np.asarray(tris).shape[1:] != (3, 3):
        raise ToolError(f"triangle coordinates must be (T,3,3), got {np.asarray(tris).shape}")
    d = np.asarray(direction, dtype=float).reshape(3)
    dx, dy, dz = float(d[0]), float(d[1]), float(d[2])
    p = np.asarray(points, dtype=float)
    for start in range(0, len(tris), TRI_CHUNK):
        t = tris[start:start + TRI_CHUNK].astype(float)
        v0, v1, v2 = t[:, 0, :], t[:, 1, :], t[:, 2, :]
        e1, e2 = v1 - v0, v2 - v0
        pv = np.stack([dy * e2[:, 2] - dz * e2[:, 1],
                       dz * e2[:, 0] - dx * e2[:, 2],
                       dx * e2[:, 1] - dy * e2[:, 0]], axis=1)
        det = np.einsum("ij,ij->i", e1, pv)
        good = np.abs(det) > 1e-15
        if not good.any():
            continue
        inv = np.zeros(len(t))
        inv[good] = 1.0 / det[good]
        tv = p[:, None, :] - v0[None, :, :]          # (S,T,3)
        u = (tv * pv[None, :, :]).sum(axis=2) * inv[None, :]
        ex, ey, ez = e1[:, 0], e1[:, 1], e1[:, 2]
        q = np.stack([tv[:, :, 1] * ez[None, :] - tv[:, :, 2] * ey[None, :],
                      tv[:, :, 2] * ex[None, :] - tv[:, :, 0] * ez[None, :],
                      tv[:, :, 0] * ey[None, :] - tv[:, :, 1] * ex[None, :]], axis=2)
        v = (q[:, :, 0] * dx + q[:, :, 1] * dy + q[:, :, 2] * dz) * inv[None, :]
        tt = (q * e2[None, :, :]).sum(axis=2) * inv[None, :]
        valid = (
            (det[None, :] > 0)
            & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1.0 + 1e-9)
            & (tt > eps)
        )
        hits += valid.sum(axis=1).astype(np.int32)
    return hits


def _inside_points(points, tris, part_diag):
    eps = max(part_diag * 1e-6, 1e-9)
    votes = np.zeros(len(points), dtype=np.int32)
    for k, d in enumerate(RAY_DIRS):
        votes += _ray_hit_count(points, tris, d, eps) % 2
        if (votes >= 2).all() or (k == 1 and (votes == 0).all()):
            break
    return votes >= 2


def _penetration_estimate(src, dst, tris, diag):
    """Source-vertex-inside test + distance to nearest dst vertex.

    A conservative approximation of the Blender BVH surface distance: it uses
    vertex-to-vertex distance, so it can overestimate the true surface depth.
    It is only reported for pairs Sculta already classifies as Intersecting.
    """
    if len(src) == 0 or len(tris) == 0:
        return 0.0
    tri_coords = dst[tris]                    # (T,3,3) world-space triangle vertices
    inside = _inside_points(src, tri_coords, diag)
    if not inside.any():
        return 0.0
    full = dst if len(dst) <= 3000 else _sample(dst, 3000)
    d2 = ((src[inside, None, :] - full[None, :, :]) ** 2).sum(axis=2)
    return float(np.sqrt(d2.min(axis=1)).max())


# --------------------------------------------------------------------------
# GLB parsing: world-space vertices per named part
# --------------------------------------------------------------------------

def _accessor_bytes(gltf, blob, idx):
    acc = gltf["accessors"][idx]
    view = gltf["bufferViews"][acc["bufferView"]]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[acc["type"]]
    size = {"5121": 1, "5123": 2, "5125": 4, "5126": 4}[str(acc.get("componentType", 5126))]
    stride = view.get("byteStride", ncomp * size)
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    out = np.empty((acc["count"], ncomp), dtype=np.float64)
    for i in range(acc["count"]):
        off = start + i * stride
        if str(acc.get("componentType", 5126)) == "5121":
            out[i] = np.frombuffer(blob[off:off + ncomp], dtype=np.uint8, count=ncomp)
        elif str(acc.get("componentType", 5126)) == "5123":
            out[i] = np.frombuffer(blob[off:off + 2 * ncomp], dtype=np.uint16, count=ncomp)
        elif str(acc.get("componentType", 5126)) == "5125":
            out[i] = np.frombuffer(blob[off:off + 4 * ncomp], dtype=np.uint32, count=ncomp)
        else:
            out[i] = np.frombuffer(blob[off:off + 4 * ncomp], dtype=np.float32, count=ncomp)
    return out


def _trs_matrix(node):
    m = np.eye(4)
    if "matrix" in node:
        return np.asarray(node["matrix"], dtype=float).reshape(4, 4).T
    t = np.asarray(node.get("translation", [0, 0, 0]), dtype=float)
    s = np.asarray(node.get("scale", [1, 1, 1]), dtype=float)
    q = np.asarray(node.get("rotation", [0, 0, 0, 1]), dtype=float)  # x,y,z,w
    x, y, z, w = q
    r = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])
    m[:3, :3] = r * s[None, :]
    m[:3, 3] = t
    return m


def parse_glb(path, wanted):
    """Read world-space coords + triangles for named parts from a scene GLB.

    `sculta inspect --json` on a scene GLB reports aggregate geometry only, so
    per-part meshes come from the GLB node graph (with node transforms applied).
    """
    raw = Path(path).read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        raise ToolError(f"not a GLB file: {path}")
    _, length = struct.unpack("<II", raw[4:12])
    if length != len(raw):
        raise ToolError(f"bad GLB length: header {length}, file {len(raw)}")
    off, js, blob = 12, None, None
    while off < len(raw):
        clen, ctype = struct.unpack("<II", raw[off:off + 8])
        chunk = raw[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk)
        elif ctype == 0x004E4942:
            blob = chunk
        off += 8 + clen
    if js is None or blob is None:
        raise ToolError("GLB missing JSON or BIN chunk")

    nodes = js.get("nodes", [])
    parent = {}
    for i, node in enumerate(nodes):
        for c in node.get("children", []):
            parent[c] = i
    world = {}

    def transform(i):
        if i in world:
            return world[i]
        m = _trs_matrix(nodes[i])
        if i in parent:
            m = transform(parent[i]) @ m
        world[i] = m
        return m

    result = {}
    for i, node in enumerate(nodes):
        name = node.get("name")
        if "mesh" not in node or name not in wanted or name in result:
            continue
        m = transform(i)
        coords, tris = [], []
        vertex_offset = 0  # primitives are concatenated; indices must follow vertex counts
        for prim in js["meshes"][node["mesh"]].get("primitives", []):
            if prim.get("mode", 4) != 4:
                continue
            pos = _accessor_bytes(gltf=js, blob=blob, idx=prim["attributes"]["POSITION"])
            pos = pos[:, :3] @ m[:3, :3].T + m[:3, 3]
            if "indices" in prim:
                idx = _accessor_bytes(js, blob, prim["indices"]).astype(np.int64).reshape(-1, 3)
            else:
                idx = np.arange(len(pos), dtype=np.int64).reshape(-1, 3)
            tris.append(idx + vertex_offset)
            coords.append(pos)
            vertex_offset += len(pos)
        if coords:
            result[name] = {
                "coords": np.concatenate(coords),
                "tris": np.concatenate(tris) if tris else np.empty((0, 3), dtype=np.int64),
            }
    return result


# --------------------------------------------------------------------------
# Sculta invocation
# --------------------------------------------------------------------------

def find_sculta():
    env = os.environ.get("SCULTA_BIN")
    if env:
        return env
    if Path(DEFAULT_SCULTA).is_file():
        return DEFAULT_SCULTA
    found = shutil.which("sculta")
    if found:
        return found
    raise ToolError("sculta binary not found; set SCULTA_BIN or add sculta to PATH")


def run_sculta(file_path, glb_path):
    cmd = [
        find_sculta(), "eval", "--scene", "--critique", "--strict",
        "--json", "--out", str(glb_path), str(file_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    try:
        obs = json.loads(proc.stdout) if proc.stdout.strip() else {}
    except json.JSONDecodeError as exc:
        raise ToolError(f"sculta eval returned invalid JSON: {exc}; stderr={proc.stderr[:500]}") from exc
    if proc.returncode == 1:
        raise ToolError(f"sculta eval failed (1): {proc.stderr.strip() or proc.stdout[:400]}")
    return obs, proc.returncode, proc.stderr.strip()


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------

def load_spec(path):
    if not path:
        return {}
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            spec = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"cannot read spec {path}: {exc}") from exc
    if not isinstance(spec, dict):
        raise ToolError(f"spec must be a JSON object: {path}")
    return spec


def _expected_pair(a, b, patterns):
    for x, y in patterns:
        if (fnmatch.fnmatchcase(a, x) and fnmatch.fnmatchcase(b, y)) or \
           (fnmatch.fnmatchcase(a, y) and fnmatch.fnmatchcase(b, x)):
            return True
    return False


def check_dims(findings, label, measured, pspec, tol):
    want = pspec.get("dims") or pspec.get("size")
    if not want:
        return
    t = pspec.get("tol", tol)
    for axis, a, w in zip("XYZ", measured, want):
        if w is None:
            continue
        d = float(a) - float(w)
        if abs(d) > t:
            findings.append(_finding(
                "DIM_MISMATCH", "error", f"{label}.{axis}", float(a), float(w), t,
                f"{label} off spec on {axis}", axis=axis,
            ))


def check_health(findings, parts, geom, spec, tol, strict_rc):
    singles = set(spec.get("single_solid", []))
    for name, p in parts.items():
        for key, code, sev in (
            ("non_manifold_edges", "NON_MANIFOLD", "error"),
            ("non_manifold_verts", "NON_MANIFOLD_VERTEX", "error"),
            ("degenerate_faces", "ZERO_AREA_FACE", "error"),
            ("nan_verts", "NAN_VERTEX", "error"),
        ):
            measured = int(p.get(key, 0))
            if measured:
                findings.append(_finding(
                    code, sev, name, measured, 0, 0,
                    f"{name}: {measured} {key.replace('_', ' ')} (expected 0)",
                ))
        boundary = int(p.get("boundary_edges", 0))
        if boundary:
            findings.append(_finding(
                "OPEN_BOUNDARY", "warning", name, boundary, 0, 0,
                f"{name}: {boundary} boundary edges (fine for planes, bad for solids)",
            ))
        vol = float(p.get("signed_volume", 0.0))
        if vol < -tol:
            findings.append(_finding(
                "INVERTED_NORMALS", "error", name, round(vol, 9), 0.0, tol,
                f"{name}: closed mesh with inverted winding",
            ))
        g = geom.get(name)
        if g is not None and len(g["coords"]):
            # GLB duplicates positions per face/normal. Deduplicate by position so
            # counts agree with sculta's own `verts` / `degenerate_faces` fields.
            uniq, inv = np.unique(np.round(g["coords"], 9), axis=0, return_inverse=True)
            tri = inv[g["tris"]] if len(g["tris"]) else np.empty((0, 3), dtype=np.int64)
            used = np.zeros(len(uniq), dtype=bool)
            if len(tri):
                used[tri.ravel()] = True
            loose = int((~used).sum())
            if loose:
                findings.append(_finding(
                    "LOOSE_VERTICES", "warning", name, loose, 0, 0,
                    f"{name}: {loose} source vertices not referenced by any face "
                    f"(of {len(uniq)} unique positions)",
                ))
            if len(tri):
                a, b, c = (uniq[tri[:, k]] for k in range(3))
                area = np.linalg.norm(np.cross(b - a, c - a), axis=1) * 0.5
                gl_degen = int((area <= tol * tol).sum())
                reported = int(p.get("degenerate_faces", 0))
                if gl_degen > reported:
                    findings.append(_finding(
                        "DEGENERATE_FACE", "warning", name, gl_degen, reported, 0,
                        f"{name}: GLB has {gl_degen} near-zero-area triangles vs {reported} reported",
                    ))
        comps = int(p.get("components", 1))
        declared = spec.get("parts", {}).get(name, {}).get("solids")
        if declared is None and name in singles:
            declared = 1
        if declared is not None and comps != int(declared):
            findings.append(_finding(
                "MULTI_SHELL", "error", name, comps, int(declared), 0,
                f"{name}: {comps} disconnected shells, spec declares {declared}",
            ))
        elif declared is None and comps > 1:
            findings.append(_finding(
                "MULTI_SHELL", "warning", name, comps, 1, 0,
                f"{name}: {comps} disconnected shells (one named part = several solids)",
            ))
    if strict_rc == 3:
        findings.append(_finding(
            "STRICT_MANIFOLD_FAIL", "error", "sculta --strict", 3, 0, 0,
            "sculta strict manifold/invariant check failed",
        ))


def check_contacts(findings, parts, geom, obs, spec, tol, depth_pair_cap=DEPTH_PAIR_CAP):
    patterns = [tuple(x) for x in spec.get("expect_embedded", [])]
    crit = {(c.get("a"), c.get("b")): c for c in obs.get("lint", {}).get("contacts", [])}
    names = list(parts)
    contacts = []
    depth_pairs = 0
    depth_skipped = 0
    by_name = {}
    # AABB overlap is only a cheap prefilter (bbox gap > tol skips the pair).
    # Contact itself needs a Sculta critique observation or measured surface
    # proximity: a 100 m gap between surfaces inside overlapping boxes is NOT
    # a contact and must never feed the grounded-part adjacency. Meshes are
    # built lazily, once per part, only for pairs that pass the AABB gate.
    cache = {}
    for i, a in enumerate(names):
        for j in range(i + 1, len(names)):
            b = names[j]
            pa, pb = parts[a], parts[b]
            gap = _bbox_gap(pa, pb)
            if gap > tol:
                continue
            c = crit.get((a, b)) or crit.get((b, a)) or {}
            ga, gb = geom.get(a), geom.get(b)
            sa = _contact_sample(a, ga, cache)
            sb = _contact_sample(b, gb, cache)
            dist, measured_basis = _contact_distance(sa, sb, tol)
            intersecting = str(c.get("kind", "")).lower().startswith("intersect")
            flush_critique = (
                str(c.get("kind", "")).lower() == "flushcontact"
                and float(c.get("min_distance", math.inf)) <= tol
            )
            if intersecting:
                kind, basis = "embedded", "sculta_critique"
            elif flush_critique:
                kind, basis = "flush", "sculta_critique"
            elif dist <= tol:
                kind, basis = "flush", measured_basis
            else:
                continue
            # Report one well-defined quantity: Sculta's mesh distance when it
            # exists, otherwise the vertex-sample distance (never a mix of both).
            sculta_md = c.get("min_distance")
            if sculta_md is not None:
                min_dist, min_dist_basis = float(sculta_md), "sculta"
            else:
                min_dist, min_dist_basis = float(dist), "vertex"
            depth = 0.0
            if kind == "embedded" and depth_pairs < depth_pair_cap and ga and gb:
                diag = float(np.linalg.norm(np.asarray(pa["size"])))
                depth = _penetration_estimate(
                    _sample(ga["coords"]), gb["coords"], gb["tris"], diag
                )
                depth_pairs += 1
            elif kind == "embedded" and depth_pairs >= depth_pair_cap:
                depth_skipped += 1
            expected = _expected_pair(a, b, patterns)
            rec = {
                "a": a, "b": b, "classification": kind,
                "bbox_gap": round(gap, 9),
                "min_distance": round(float(min_dist), 9),
                "min_distance_basis": min_dist_basis,
                "penetration_depth_est": round(depth, 9),
                "basis": basis,
                "expected": expected,
            }
            contacts.append(rec)
            sev = "info"   # source reports contacts as INFO; spec declares intent separately
            findings.append(_finding(
                "CONTACT_EMBEDDED" if kind == "embedded" else "CONTACT_FLUSH",
                sev, f"{a}<->{b}", depth if kind == "embedded" else float(min_dist),
                0.0, tol,
                f"{a} and {b}: {kind} (bbox gap {gap:.6g}, min distance {rec['min_distance']:.6g})",
                spec_expected=expected,
            ))
            by_name.setdefault(a, set()).add(b)
            by_name.setdefault(b, set()).add(a)
    if depth_skipped:
        findings.append(_finding(
            "PENETRATION_DEPTH_CAPPED", "info", "embedded pairs",
            depth_skipped, depth_pair_cap, 0,
            f"penetration depth estimated for the first {depth_pairs} embedded pairs; "
            f"{depth_skipped} more left at depth 0 (raise --depth-pairs to estimate them)",
        ))
    # Declared embedded pairs are a contract, not just a label on found pairs.
    found = set()
    for rec in contacts:
        for x, y in patterns:
            if _expected_pair(rec["a"], rec["b"], [(x, y)]):
                found.add((x, y))
    for x, y in patterns:
        if (x, y) not in found:
            findings.append(_finding(
                "EMBEDDED_PAIR_MISSING", "error", f"{x}<->{y}", 0, 1, 0,
                f"declared embedded pair {x}<->{y} not found in measured contacts",
            ))
    return contacts, by_name


def _boxes_overlap(a, b, tol):
    amin, amax = np.asarray(a["bbox_min"]), np.asarray(a["bbox_max"])
    bmin, bmax = np.asarray(b["bbox_min"]), np.asarray(b["bbox_max"])
    return bool(np.all(bmin - amax <= tol) and np.all(amin - bmax <= tol))


def check_floating(findings, parts, geom, adjacency, tol, up_axis=2):
    """Same grounded-group rule as the source: parts not linked to the lowest part."""
    if len(parts) < 2:
        return
    lowest = min(parts, key=lambda n: parts[n]["bbox_min"][up_axis])
    seen, stack = {lowest}, [lowest]
    while stack:
        cur = stack.pop()
        for other in adjacency.get(cur, ()):  # type: ignore[arg-type]
            if other not in seen:
                seen.add(other)
                stack.append(other)
    for name in parts:
        if name in seen:
            continue
        best, best_name = math.inf, None
        for root_name in seen:
            gap = _bbox_gap(parts[name], parts[root_name])
            if gap >= best:
                continue
            ga, gb = geom.get(name), geom.get(root_name)
            if ga is not None and gb is not None:
                gap = min(gap, _point_distance(_sample(ga["coords"]), _sample(gb["coords"])))
            best, best_name = gap, root_name
        findings.append(_finding(
            "FLOATING_PART", "error", name, round(best, 9), 0.0, tol,
            f"{name} is not connected to the grounded group; nearest {best_name} gap {best:.6g}",
            nearest=best_name,
        ))


def overall_metrics(parts):
    if not parts:
        return {"bbox_min": None, "bbox_max": None, "size": None, "volume": 0.0, "parts": 0}
    lo = np.min([p["bbox_min"] for p in parts.values()], axis=0)
    hi = np.max([p["bbox_max"] for p in parts.values()], axis=0)
    return {
        "bbox_min": lo.tolist(),
        "bbox_max": hi.tolist(),
        "size": (hi - lo).tolist(),
        "volume": float(sum(float(p.get("volume", 0.0)) for p in parts.values())),
        "parts": len(parts),
    }


def part_metrics(parts):
    out = {}
    for name, p in parts.items():
        out[name] = {
            "volume": float(p.get("volume", 0.0)),
            "bbox_min": list(p.get("bbox_min", [])),
            "bbox_max": list(p.get("bbox_max", [])),
            "size": list(p.get("size", [])),
            "components": int(p.get("components", 1)),
            "tags": dict(p.get("tags", {})),
        }
    return out


def check_spec(findings, parts, spec, overall, tol, up_axis=2):
    if "overall" in spec:
        check_dims(findings, "Overall size", overall["size"], spec["overall"], tol)
        o = spec["overall"]
        for key, code in (("bbox_min", "BBOX_MIN_MISMATCH"), ("bbox_max", "BBOX_MAX_MISMATCH")):
            if key in o:
                m, w = overall[key], o[key]
                t = o.get("tol", tol)
                for axis, a, e in zip("XYZ", m, w):
                    if e is not None and abs(a - e) > t:
                        findings.append(_finding(
                            code, "error", f"Overall.{key}.{axis}", float(a), float(e), t,
                            f"overall {key} off spec on {axis}",
                        ))
    pspecs = spec.get("parts", {})
    for name, pspec in pspecs.items():
        if name not in parts:
            findings.append(_finding(
                "MISSING_PART", "error", name, 0, 1, 0,
                f"missing part from spec: {name}",
            ))
    if spec.get("ground"):
        z = overall["bbox_min"][up_axis] if overall["bbox_min"] else math.inf
        if abs(z) > tol:
            findings.append(_finding(
                "OFF_GROUND", "error", "overall", round(z, 9), 0.0, tol,
                f"lowest point {'xyz'[up_axis]}={z:.6g}, expected 0",
            ))


def check_attachments(findings, contacts, spec, tol):
    """Spec `attached_to` pairs must appear as flush/embedded contacts."""
    touching = {(c["a"], c["b"]) for c in contacts}
    touching |= {(b, a) for a, b in touching}
    gaps = {}
    for c in contacts:
        pair = frozenset((c["a"], c["b"]))
        gaps[pair] = min(gaps.get(pair, math.inf), c["bbox_gap"])
    for name, pspec in spec.get("parts", {}).items():
        for other in pspec.get("attached_to", []):
            if (name, other) in touching:
                continue
            findings.append(_finding(
                "NOT_ATTACHED", "error", f"{name}->{other}", 0, 1, tol,
                f"{name} should touch {other}; bbox gap {gaps.get(frozenset((name, other)), math.inf):.6g}",
            ))


EXPECT_PROPS = ("volume", "bbox", "size", "components", "tags")


def parse_expect(item):
    """Parse volume|bbox|size|components|tags|part:<name>[:<prop>] -> (name, prop).

    The part prefix must be split BEFORE the property colon: part:body:volume
    has three fields, not a selector named "part".
    """
    bits = item.split(":")
    if bits[0] == "part":
        if len(bits) not in (2, 3) or not bits[1]:
            return None
        name, prop = bits[1], (bits[2] if len(bits) == 3 else "volume")
    else:
        if len(bits) != 1:
            return None
        name, prop = None, bits[0]
    return (name, prop) if prop in EXPECT_PROPS else None


def check_baseline(findings, baseline, current, expect, tol):
    """Headline check: did the edit that was claimed actually move the numbers?"""
    failures = []
    bparts = baseline.get("metrics", {}).get("parts", {})
    cparts = current["metrics"]["parts"]

    def compare(before, after, threshold=tol):
        if before is None or after is None:
            return None, None
        if isinstance(before, list) and isinstance(after, list):
            d = [float(y) - float(x) for x, y in zip(before, after)]
            changed = any(abs(x) > threshold for x in d)
        else:
            d = float(after) - float(before)
            changed = abs(d) > threshold
        return d, changed

    for item in expect:
        parsed = parse_expect(item)
        if parsed is None:
            raise ToolError(f"bad expect-change target: {item}")
        name, prop = parsed
        if name is not None:
            before = bparts.get(name)
            after = cparts.get(name)
            if before is None or after is None:
                findings.append(_finding(
                    "BASELINE_PART_MISSING", "error", item, 0, 1, 0,
                    f"{name} missing in baseline or current report",
                ))
                failures.append(item)
                continue
            subject = f"{name}.{prop}"
        else:
            before = baseline.get("metrics", {}).get("overall", {})
            after = current["metrics"]["overall"]
            subject = f"overall.{prop}"
        if prop == "volume":
            b, a = (before.get("volume"), after.get("volume"))
            exp_label = "change in volume"
        elif prop in ("bbox", "size"):
            b, a = (before.get("size"), after.get("size"))
            exp_label = "change in bbox size"
        elif prop == "components":
            b, a = (before.get("components"), after.get("components"))
            exp_label = "change in component count"
        else:  # tags: compare identity AND counts, not just the summed values
            b = dict(before.get("tags") or {})
            a = dict(after.get("tags") or {})
            exp_label = "change in tags"
        if prop == "tags":
            keys = sorted(set(b) | set(a), key=str)
            d = {k: float(a.get(k, 0)) - float(b.get(k, 0)) for k in keys}
            changed = bool(set(a) ^ set(b)) or any(abs(v) > tol for v in d.values())
        else:
            d, changed = compare(b, a)
        extra = {"delta_value": d}
        if prop == "tags":
            extra["delta"] = d  # categorical: explicit per-key numeric delta
        if changed:
            findings.append(_finding(
                "EXPECTED_CHANGE_DETECTED", "info", subject, a, b, tol,
                f"{exp_label} detected: delta {_fmt_val(d)}",
                **extra,
            ))
        else:
            findings.append(_finding(
                "EXPECTED_CHANGE_NOT_DETECTED", "error", subject, a, b, tol,
                f"{exp_label} NOT detected: measured delta {_fmt_val(d)} "
                f"within tolerance {tol:g} (silent no-op?)",
                **extra,
            ))
            failures.append(item)
    return failures


# --------------------------------------------------------------------------
# Report + CLI
# --------------------------------------------------------------------------

def format_text(report, max_lines=80):
    s = report["summary"]
    ov = report["metrics"]["overall"]
    lines = [
        f"GEOMETRY CHECK: {s['error']} errors, {s['warning']} warnings, {s['info']} info"
    ]
    if ov["size"]:
        lines.append(
            "  overall size: " + _fmt_val(ov["size"])
            + f"  volume: {_fmt_num(ov['volume'])}  parts: {ov['parts']}  tol: {report['tolerance']:g}"
        )
    for f in report["findings"]:
        lines.append(
            f"  [{f['severity'].upper()}] {f['code']} {f['subject']}: "
            f"measured {_fmt_val(f['measured'])}, expected {_fmt_val(f['expected'])}, "
            f"delta {_fmt_val(f['delta'])}, tol {_fmt_val(f['tolerance'])} — {f['message']}"
        )
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"  ... {len(lines) - max_lines} more findings (use --json or --out)"]
    lines.append(f"  exit code: {report['exit_code']}")
    return "\n".join(lines)


def build_parser():
    p = _Parser(
        prog="sculta_check.py",
        description="Numeric geometry gate for .sculta files (numbers with tolerances, not eyeballs).",
        epilog=(
            "Exit codes: 0 clean, 1 tool/IO, 2 usage, 3 geometry findings, "
            "4 expected change not detected, 5 strict/invariant failure. "
            "Precedence: 5 > 1 > 4 > 3 > 0 (a no-op never masks a strict failure)."
        ),
    )
    p.add_argument("file", help=".sculta script to evaluate")
    p.add_argument("--spec", help="spec JSON with dims/solids/attached_to/expect_embedded")
    p.add_argument("--json", action="store_true", help="print the full JSON report to stdout")
    p.add_argument("--verbose", action="store_true", help="print every finding (default truncates at 80 lines)")
    p.add_argument("--baseline", help="previous report JSON for regression / no-op checks")
    p.add_argument("--expect-change", action="append", default=[], metavar="WHAT",
                   help="volume, bbox, size, components, tags, "
                        "part:<name>[:volume|bbox|size|components|tags]; repeatable")
    p.add_argument("--expect-delta", action="append", default=[], metavar="WHAT",
                   help="alias for --expect-change")
    p.add_argument("--tol", type=float, default=None, help="absolute tolerance (default 1e-4)")
    p.add_argument("--up", choices=("z", "y"), default="z",
                   help="up axis used for grounding (bbox lowest part / ground check; default z)")
    p.add_argument("--depth-pairs", type=int, default=DEPTH_PAIR_CAP, metavar="N",
                   help=f"estimate penetration depth for at most N embedded pairs (default {DEPTH_PAIR_CAP})")
    p.add_argument("--out", help="write full JSON report here")
    return p


class _Parser(argparse.ArgumentParser):
    """ArgumentParser that names the likely fix for the two classic mis-calls.

    Both involve a path that argparse would otherwise call "unrecognized argument":
    a path after `--json`, or a second bare path. Say what to type instead.
    """

    def error(self, message):
        hint = None
        if "unrecognized arguments" in message:
            stray = message.split("unrecognized arguments:", 1)[1].strip()
            first = stray.split()[0] if stray.split() else ""
            if first and not first.startswith("-"):
                hint = (
                    f"unexpected path {first}. Only one .sculta file is taken; write the "
                    f"report with --out. Use: sculta_check.py <file.sculta> --out "
                    f"<report.json> [--json]. (`--json <path>` is also accepted as "
                    f"--out when it follows the file.)"
                )
        super().error(f"{message}\n{hint}" if hint else message)


VALUE_FLAGS = (
    "--spec", "--baseline", "--expect-change", "--expect-delta",
    "--tol", "--up", "--depth-pairs", "--out",
)


def _normalise_argv(argv):
    """Accept the argument spelling that used to be a cryptic argparse error.

    `--json report.json` looks like "print JSON to this file", and is the mis-call
    two separate sessions actually made. Once the .sculta file has been named, a
    path directly after `--json` is rewritten to `--json --out PATH`: the report
    is still printed and is also written. Values belonging to value-taking flags
    are never mistaken for a stray path.
    """
    argv = list(argv)
    out = []
    seen_file = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in VALUE_FLAGS:
            out.append(a)
            if i + 1 < len(argv):
                out.append(argv[i + 1])
                i += 2
            else:
                i += 1
            continue
        if a == "--json":
            nxt = argv[i + 1] if i + 1 < len(argv) else None
            if nxt is not None and not nxt.startswith("-") and seen_file:
                out.extend(["--json", "--out", nxt])
                i += 2
                continue
            out.append(a)
            i += 1
            continue
        if not a.startswith("-"):
            seen_file = True
        out.append(a)
        i += 1
    return out


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(_normalise_argv(sys.argv[1:] if argv is None else argv))
    source = Path(args.file)
    if not source.is_file():
        parser.error(f"file not found: {source}")
    expect = list(args.expect_change) + list(args.expect_delta)
    if expect and not args.baseline:
        parser.error("--expect-change/--expect-delta requires --baseline")
    for item in expect:
        if parse_expect(item) is None:
            parser.error(
                f"bad expect-change target: {item} "
                "(use volume|bbox|size|components|tags|part:<name>[:<prop>])"
            )
    if args.tol is not None and args.tol < 0:
        parser.error("--tol must be non-negative")
    if args.depth_pairs < 0:
        parser.error("--depth-pairs must be non-negative")

    try:
        spec = load_spec(args.spec)
        baseline = load_spec(args.baseline) if args.baseline else None
        if baseline and "metrics" not in baseline:
            raise ToolError(f"baseline has no metrics section: {args.baseline}")
        tol = args.tol if args.tol is not None else float(spec.get("tol", spec.get("contact_tolerance", 1e-4)))
        with tempfile.TemporaryDirectory(prefix="sculta-check-") as tmp:
            glb = Path(tmp) / "scene.glb"
            obs, strict_rc, stderr = run_sculta(source, glb)
            parts = obs.get("parts", {})
            geom = parse_glb(glb, set(parts)) if glb.is_file() and parts else {}
            findings = []
            check_health(findings, parts, geom, spec, tol, strict_rc)
            contacts, adjacency = check_contacts(
                findings, parts, geom, obs, spec, tol, args.depth_pairs
            )
            up_axis = 1 if args.up == "y" else 2
            check_floating(findings, parts, geom, adjacency, tol, up_axis)
            overall = overall_metrics(parts)
            check_spec(findings, parts, spec, overall, tol, up_axis)
            check_attachments(findings, contacts, spec, tol)
            current = {
                "file": str(source),
                "tolerance": tol,
                "metrics": {"overall": overall, "parts": part_metrics(parts)},
            }
            failures = check_baseline(findings, baseline, current, expect, tol) if baseline else []
    except ToolError as exc:
        print(f"TOOL ERROR: {exc}", file=sys.stderr)
        return EXIT_TOOL
    except (OSError, ValueError) as exc:
        if os.environ.get("SCULTA_CHECK_DEBUG"):
            import traceback
            traceback.print_exc()
        print(f"TOOL ERROR: {exc}", file=sys.stderr)
        return EXIT_TOOL

    counts = {k: sum(f["severity"] == k for f in findings) for k in ("error", "warning", "info")}
    strict_failed = strict_rc == 3 or any(f["code"] == "STRICT_MANIFOLD_FAIL" for f in findings)
    # Hard strict failure wins over a silent no-op; tool errors (1) already
    # returned above. Then no-change (4), geometry findings (3), clean (0).
    if strict_failed:
        exit_code = EXIT_STRICT
    elif failures:
        exit_code = EXIT_NO_CHANGE
    elif counts["error"]:
        exit_code = EXIT_FINDINGS
    else:
        exit_code = EXIT_CLEAN
    report = {
        "ok": exit_code == EXIT_CLEAN,
        "file": str(source),
        "spec": str(args.spec) if args.spec else None,
        "baseline": str(args.baseline) if args.baseline else None,
        "tolerance": tol,
        "expected_changes": expect,
        "expected_change_failures": failures,
        "metrics": current["metrics"],
        "parts": obs.get("parts", {}),
        "contacts": contacts,
        "findings": findings,
        "summary": counts,
        "summary_total": {"findings": len(findings), "parts": len(obs.get("parts", {}))},
        "sculta": {
            "ok": obs.get("ok"),
            "strict_returncode": strict_rc,
            "strict_failed": strict_failed,
            "warnings": obs.get("warnings", []),
            "stderr": stderr,
            "lint_finding_codes": sorted({f.get("code") for f in obs.get("lint", {}).get("findings", [])}),
        },
        "exit_code": exit_code,
    }
    report["text"] = format_text(report, max_lines=10**9 if args.verbose else 80)
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump({k: v for k, v in report.items() if k != "text"}, f, indent=2)
        except OSError as exc:
            print(f"TOOL ERROR: cannot write report: {exc}", file=sys.stderr)
            return EXIT_TOOL
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(report["text"])
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
