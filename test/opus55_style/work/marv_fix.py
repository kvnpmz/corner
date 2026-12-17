"""Geometry fix for Marv's shirt (used by probe/neckline_field.py and build_diner.py).

The shirt mesh (hero_5) ends in a zig-zag edge around the neck (1-2 cm teeth).
snap_shirt_neckline() moves the vertices of that neck opening onto a smooth
neckline height z_n(theta), resting on the body surface. glTF splits vertices
along UV seams, so the true opening is found on a welded copy.
Works in the rest pose with the armature at the origin (import space).
"""
import math

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def zn_fn(zn):
    nb = len(zn)

    def f(t):
        i = ((t + math.pi) / (2 * math.pi) * nb) % nb
        i0 = int(math.floor(i)) % nb
        fr = i - math.floor(i)
        return float(zn[i0]) * (1 - fr) + float(zn[(i0 + 1) % nb]) * fr
    return f


def neck_boundary(shirt, zmin=0.58):
    """World positions of the real neck-opening boundary (seam splits welded)."""
    bm = bmesh.new()
    bm.from_mesh(shirt.data)
    bm.transform(shirt.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    pts = [v.co.copy() for v in bm.verts if v.is_boundary and v.co.z > zmin]
    bm.free()
    return pts


def snap_shirt_neckline(shirt, body, zn, center, below=0.002, lift=0.0015):
    z_n = zn_fn(zn)
    cx, cy = float(center[0]), float(center[1])
    pts = neck_boundary(shirt)
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    bmb = bmesh.new()
    bmb.from_mesh(body.data)
    bmb.transform(body.matrix_world)
    bmb.normal_update()
    bvh = BVHTree.FromBMesh(bmb)
    me = shirt.data
    mw = shirt.matrix_world
    mwi = mw.inverted()
    moved = 0
    for v in me.vertices:
        p = mw @ v.co
        if p.z < 0.58:
            continue
        _, _, d = kd.find(p)
        if d > 1e-5:
            continue
        zt = z_n(math.atan2(p.x - cx, -(p.y - cy))) - below
        if zt <= p.z:
            continue
        loc, nor, _, _ = bvh.find_nearest(Vector((p.x, p.y, zt)))
        if loc is None:
            continue
        v.co = mwi @ (loc + nor * lift)
        moved += 1
    me.update()
    bmb.free()
    return moved


SLEEVE_Z = (0.43, 0.47)   # rest pose: arms hang, sleeve openings are near-horizontal loops at z~0.45


def sleeve_openings(shirt, zlo=SLEEVE_Z[0], zhi=SLEEVE_Z[1]):
    """Per arm: (centroid, unit normal toward the shoulder, d_min) of the sleeve opening loop."""
    import numpy as np
    bm = bmesh.new()
    bm.from_mesh(shirt.data)
    bm.transform(shirt.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    pts = np.array([v.co[:] for v in bm.verts if v.is_boundary and zlo < v.co.z < zhi and abs(v.co.x) > 0.08])
    bm.free()
    out = []
    for side in (-1, 1):
        P = pts[np.sign(pts[:, 0]) == side]
        c = P.mean(0)
        _, _, vt = np.linalg.svd(P - c)
        n = vt[2]
        if n[2] < 0:            # point up the arm, toward the shoulder
            n = -n
        d = (P - c) @ n
        out.append((Vector(c), Vector(n), float(d.min()), float(d.max()), len(P)))
    return out


def snap_shirt_sleeves(shirt, body, lift=0.0015):
    """Move the sleeve-opening vertices down the arm onto a flat hem plane."""
    planes = sleeve_openings(shirt)
    bm = bmesh.new()
    bm.from_mesh(shirt.data)
    bm.transform(shirt.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bpts = [v.co.copy() for v in bm.verts if v.is_boundary and SLEEVE_Z[0] < v.co.z < SLEEVE_Z[1] and abs(v.co.x) > 0.08]
    bm.free()
    kd = KDTree(len(bpts))
    for i, p in enumerate(bpts):
        kd.insert(p, i)
    kd.balance()
    bmb = bmesh.new()
    bmb.from_mesh(body.data)
    bmb.transform(body.matrix_world)
    bmb.normal_update()
    bvh = BVHTree.FromBMesh(bmb)
    me = shirt.data
    mw = shirt.matrix_world
    mwi = mw.inverted()
    moved = 0
    for v in me.vertices:
        p = mw @ v.co
        _, _, dist = kd.find(p)
        if dist > 1e-5:
            continue
        c, n, dmin, dmax, cnt = planes[0] if p.x < 0 else planes[1]
        d = (p - c).dot(n)
        if d <= dmin + 1e-6:
            continue
        q = p - n * (d - dmin)
        loc, nor, _, _ = bvh.find_nearest(q)
        if loc is None:
            continue
        v.co = mwi @ (loc + nor * lift)
        moved += 1
    me.update()
    bmb.free()
    return moved, planes
