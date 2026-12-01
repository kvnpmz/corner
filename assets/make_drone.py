#!/usr/bin/env python3
"""Build /workspace/assets/drone/drone.gltf - a simple low-poly quad drone.

Tactical-sim style: dark body, four rotor discs, one red beacon.
Self-contained glTF 2.0 (buffer embedded as a data URI). No textures.
"""
import base64
import json
import math
import struct
from pathlib import Path

OUT = Path("/workspace/assets/drone/drone.gltf")


def tri_normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    return (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)


def outward(inds, verts, ref):
    n = tri_normal(verts[inds[0]], verts[inds[1]], verts[inds[2]])
    d = n[0] * ref[0] + n[1] * ref[1] + n[2] * ref[2]
    return list(inds) if d >= 0 else [inds[0], inds[2], inds[1]]


def box(w, h, d):
    x, y, z = w / 2.0, h / 2.0, d / 2.0
    faces = [
        ([(x, -y, z), (x, -y, -z), (x, y, -z), (x, y, z)], (1, 0, 0)),
        ([(-x, -y, -z), (-x, -y, z), (-x, y, z), (-x, y, -z)], (-1, 0, 0)),
        ([(-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)], (0, 1, 0)),
        ([(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)], (0, -1, 0)),
        ([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], (0, 0, 1)),
        ([(x, -y, -z), (-x, -y, -z), (-x, y, -z), (x, y, -z)], (0, 0, -1)),
    ]
    pos, nor, idx = [], [], []
    for verts, n in faces:
        base = len(pos)
        pos += [list(v) for v in verts]
        nor += [list(n) for _ in verts]
        t = [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        for tri in t:
            tri = outward(tri, pos, n)
            idx += list(tri)
    return pos, nor, idx


def cylinder(axis, r, h, seg):
    """axis: 'y' or 'z'. Caps included, winding auto-checked outward."""
    pos, nor, idx = [], [], []

    def pt(i, top):
        th = i / seg * 2.0 * math.pi
        c, s = math.cos(th) * r, math.sin(th) * r
        if axis == "y":
            return (c, h / 2.0 if top else -h / 2.0, s)
        return (c, s, h / 2.0 if top else -h / 2.0)

    def radial(p):
        if axis == "y":
            return (p[0], 0.0, p[2])
        return (p[0], p[1], 0.0)

    for i in range(seg):
        b0, t0 = pt(i, False), pt(i, True)
        b1, t1 = pt(i + 1, False), pt(i + 1, True)
        base = len(pos)
        pos += [list(b0), list(t0), list(b1), list(t1)]
        for p in (b0, t0, b1, t1):
            rn = radial(p)
            mag = math.sqrt(rn[0] ** 2 + rn[1] ** 2 + rn[2] ** 2) or 1.0
            nor += [[rn[0] / mag, rn[1] / mag, rn[2] / mag]]
        ref = radial(b0)
        for tri in ((base, base + 2, base + 1), (base + 1, base + 2, base + 3)):
            tri = outward(tri, pos, ref)
            idx += list(tri)
    for top in (False, True):
        base = len(pos)
        centre = [0.0, h / 2.0 if top else -h / 2.0, 0.0] if axis == "y" \
            else [0.0, 0.0, h / 2.0 if top else -h / 2.0]
        pos.append(list(centre))
        ax = (0, 1, 0) if axis == "y" else (0, 0, 1)
        sign = 1.0 if top else -1.0
        nor.append([ax[0] * sign, ax[1] * sign, ax[2] * sign])
        for i in range(seg):
            p = pt(i, top)
            pos.append(list(p))
            nor.append([ax[0] * sign, ax[1] * sign, ax[2] * sign])
        ci = base
        for i in range(seg):
            a = base + 1 + i
            b = base + 1 + (i + 1) % seg
            tri = (ci, a, b) if top else (ci, b, a)
            tri = outward(tri, pos,
                          (ax[0] * sign, ax[1] * sign, ax[2] * sign))
            idx += list(tri)
    return pos, nor, idx


def at(geom, dx, dy, dz):
    pos, nor, idx = geom
    pos = [[p[0] + dx, p[1] + dy, p[2] + dz] for p in pos]
    return pos, nor, idx


PARTS = []


def add(geom, color):
    PARTS.append((*geom, color))


C_BODY, C_PLATE, C_POD = "#23262e", "#2e333d", "#3a404c"
C_ROTOR, C_GIMBAL, C_LENS, C_BEACON = "#14161c", "#1d2733", "#0e1116", "#d23a2f"

add(at(box(0.42, 0.10, 0.42), 0, 0.25, 0), C_BODY)
add(at(box(0.26, 0.028, 0.26), 0, 0.314, 0), C_PLATE)
add(at(box(0.30, 0.035, 0.06), 0.24, 0.27, 0), C_PLATE)
add(at(box(0.30, 0.035, 0.06), -0.24, 0.27, 0), C_PLATE)
add(at(box(0.06, 0.035, 0.30), 0, 0.27, 0.24), C_PLATE)
add(at(box(0.06, 0.035, 0.30), 0, 0.27, -0.24), C_PLATE)
add(at(box(0.09, 0.07, 0.09), 0, 0.16, 0), C_GIMBAL)
add(at(cylinder("z", 0.03, 0.035, 10), 0, 0.16, 0.075), C_LENS)
add(at(box(0.045, 0.028, 0.045), 0, 0.345, 0), C_BEACON)
for sx in (0.39, -0.39):
    add(at(cylinder("y", 0.042, 0.075, 10), sx, 0.27, 0), C_POD)
    add(at(cylinder("y", 0.13, 0.012, 14), sx, 0.325, 0), C_ROTOR)
for sz in (0.39, -0.39):
    add(at(cylinder("y", 0.042, 0.075, 10), 0, 0.27, sz), C_POD)
    add(at(cylinder("y", 0.13, 0.012, 14), 0, 0.325, sz), C_ROTOR)

buf = bytearray()
views, accessors, meshes, materials = [], [], [], []
mat_ids = {}


def rgb(hexs):
    h = hexs.lstrip("#")
    return [int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0,
            int(h[4:6], 16) / 255.0, 1.0]


def blob(data, target):
    while len(buf) % 4:
        buf.extend(b"\0")
    off = len(buf)
    buf.extend(data)
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data),
                  "target": target})
    return len(views) - 1


def f32(vals):
    return b"".join(struct.pack("<f", v) for v in vals)


def acc_pos(pos):
    data = f32([c for p in pos for c in p])
    vi = blob(data, 34962)
    mins = [min(p[i] for p in pos) for i in range(3)]
    maxs = [max(p[i] for p in pos) for i in range(3)]
    accessors.append({"bufferView": vi, "componentType": 5126,
                      "count": len(pos), "type": "VEC3",
                      "min": [round(m, 5) for m in mins],
                      "max": [round(m, 5) for m in maxs]})
    return len(accessors) - 1


def acc_nor(nor):
    data = f32([c for n in nor for c in n])
    vi = blob(data, 34962)
    accessors.append({"bufferView": vi, "componentType": 5126,
                      "count": len(nor), "type": "VEC3"})
    return len(accessors) - 1


def acc_idx(idx):
    data = b"".join(struct.pack("<H", i) for i in idx)
    vi = blob(data, 34963)
    accessors.append({"bufferView": vi, "componentType": 5123,
                      "count": len(idx), "type": "SCALAR"})
    return len(accessors) - 1


for pos, nor, idx, color in PARTS:
    if color not in mat_ids:
        mat_ids[color] = len(materials)
        materials.append({"pbrMetallicRoughness": {
            "baseColorFactor": rgb(color), "metallicFactor": 0.1,
            "roughnessFactor": 0.7}, "doubleSided": True})
    meshes.append({"primitives": [{
        "attributes": {"POSITION": acc_pos(pos), "NORMAL": acc_nor(nor)},
        "indices": acc_idx(idx), "material": mat_ids[color]}]})

nodes = [{"name": "drone", "children": list(range(1, len(meshes) + 1))}]
for i in range(len(meshes)):
    nodes.append({"mesh": i})

gltf = {
    "asset": {"version": "2.0", "generator": "make_drone.py"},
    "scene": 0,
    "scenes": [{"nodes": [0]}],
    "nodes": nodes,
    "meshes": meshes,
    "materials": materials,
    "accessors": accessors,
    "bufferViews": views,
    "buffers": [{"uri": "data:application/octet-stream;base64,"
                        + base64.b64encode(bytes(buf)).decode(),
                 "byteLength": len(buf)}],
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(gltf, indent=1))
ys = [p[1] for pos, *_ in [p for p in PARTS] for p in pos]
print("wrote", OUT, len(OUT.read_bytes()), "bytes,", len(meshes), "primitives,",
      "bbox y", round(min(ys), 3), round(max(ys), 3))
