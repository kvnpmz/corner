#!/usr/bin/env python3
"""Build /workspace/assets/pencil_01/pencil_01.gltf - a simple low-poly pencil.

A painted hexagonal pencil stands upright on a dark round base.
Parts: eraser, metal ferrule, black band, yellow hex body, wood cone, graphite tip.
Self-contained glTF 2.0 (buffer embedded as a data URI). No textures.
"""
import base64
import json
import math
import struct
from pathlib import Path

OUT = Path("/workspace/assets/pencil_01/pencil_01.gltf")

SCALE = 4.0

PARTS = []


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0])


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


class Mesh:
    def __init__(self):
        self.pos, self.nor, self.idx = [], [], []

    def tri(self, a, b, c, ref):
        n = cross(sub(b, a), sub(c, a))
        if dot(n, ref) < 0:
            b, c = c, b
            n = cross(sub(b, a), sub(c, a))
        mag = math.sqrt(dot(n, n)) or 1.0
        n = (n[0] / mag, n[1] / mag, n[2] / mag)
        base = len(self.pos)
        self.pos += [list(a), list(b), list(c)]
        self.nor += [list(n), list(n), list(n)]
        self.idx += [base, base + 1, base + 2]

    def quad(self, a, b, c, d, ref):
        self.tri(a, b, c, ref)
        self.tri(a, c, d, ref)


def ring(seg, r, y, phase):
    out = []
    for i in range(seg):
        th = phase + i / seg * 2.0 * math.pi
        out.append((math.cos(th) * r, y, math.sin(th) * r))
    return out


def prism(seg, r, y0, y1, phase=0.0):
    """Flat-faced prism. Returns a Mesh."""
    m = Mesh()
    lo, hi = ring(seg, r, y0, phase), ring(seg, r, y1, phase)
    for i in range(seg):
        j = (i + 1) % seg
        th = phase + (i + 0.5) / seg * 2.0 * math.pi
        ref = (math.cos(th), 0.0, math.sin(th))
        m.quad(lo[i], lo[j], hi[j], hi[i], ref)
    c0, c1 = (0.0, y0, 0.0), (0.0, y1, 0.0)
    for i in range(seg):
        j = (i + 1) % seg
        m.tri(c0, lo[j], lo[i], (0.0, -1.0, 0.0))
        m.tri(c1, hi[i], hi[j], (0.0, 1.0, 0.0))
    return m


def cone(seg, r0, y0, r1, y1, phase=0.0, cap0=True):
    """Frustum from (r0, y0) to (r1, y1). r1 may be 0."""
    m = Mesh()
    lo, hi = ring(seg, r0, y0, phase), ring(seg, r1, y1, phase)
    for i in range(seg):
        j = (i + 1) % seg
        th = phase + (i + 0.5) / seg * 2.0 * math.pi
        ref = (math.cos(th), 0.0, math.sin(th))
        if r1 > 1e-6:
            m.quad(lo[i], lo[j], hi[j], hi[i], ref)
        else:
            m.tri(lo[i], lo[j], (0.0, y1, 0.0), ref)
    if cap0:
        c0 = (0.0, y0, 0.0)
        for i in range(seg):
            j = (i + 1) % seg
            m.tri(c0, lo[j], lo[i], (0.0, -1.0, 0.0))
    if r1 > 1e-6:
        c1 = (0.0, y1, 0.0)
        for i in range(seg):
            j = (i + 1) % seg
            m.tri(c1, hi[i], hi[j], (0.0, 1.0, 0.0))
    return m


def at(mesh, dx, dy, dz):
    return ([  [p[0] + dx, p[1] + dy, p[2] + dz] for p in mesh.pos],
            mesh.nor, mesh.idx)


def add(mesh, colour, metallic=0.0, roughness=0.7, dx=0.0, dy=0.0, dz=0.0):
    PARTS.append((*at(mesh, dx, dy, dz), colour, metallic, roughness))


HEX = 6
PHASE = math.pi / 6.0
R = 0.072
BASE_R = 0.22
BASE_H = 0.028
Y0 = BASE_H

C_PAINT, C_BAND = "#f0b524", "#20232b"
C_WOOD, C_CORE = "#c9a06c", "#2b2d33"
C_FERRULE, C_ERASER = "#cfd4dc", "#e3a6a8"
C_BASE = "#191d29"

add(prism(48, BASE_R, 0.0, BASE_H), C_BASE, 0.0, 0.5)
add(prism(48, BASE_R * 0.5, BASE_H, BASE_H + 0.005), C_BASE, 0.0, 0.4)

y = Y0
add(prism(24, 0.055, y, y + 0.055), C_ERASER, 0.0, 0.85)
y += 0.055
add(prism(24, 0.064, y, y + 0.075), C_FERRULE, 0.45, 0.25)
y += 0.075
add(prism(HEX, R * 1.03, y, y + 0.020, PHASE), C_BAND, 0.0, 0.5)
y += 0.020
add(prism(HEX, R, y, y + 0.52, PHASE), C_PAINT, 0.05, 0.42)
y += 0.52
add(cone(HEX, R, y, R * 0.18, y + 0.16, PHASE), C_WOOD, 0.0, 0.75)
y += 0.16
add(cone(24, R * 0.2, y, 0.0, y + 0.055), C_CORE, 0.25, 0.4)


buf = bytearray()
views, accessors, meshes, materials = [], [], [], []
mat_ids = {}


def rgb(hexs):
    """sRGB hex -> linear glTF baseColorFactor."""
    h = hexs.lstrip("#")

    def lin(v):
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return [lin(int(h[0:2], 16)), lin(int(h[2:4], 16)),
            lin(int(h[4:6], 16)), 1.0]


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


for pos, nor, idx, colour, metal, rough in PARTS:
    key = (colour, metal, rough)
    if key not in mat_ids:
        mat_ids[key] = len(materials)
        materials.append({"pbrMetallicRoughness": {
            "baseColorFactor": rgb(colour), "metallicFactor": metal,
            "roughnessFactor": rough}, "doubleSided": True})
    meshes.append({"primitives": [{
        "attributes": {"POSITION": acc_pos(pos), "NORMAL": acc_nor(nor)},
        "indices": acc_idx(idx), "material": mat_ids[key]}]})

nodes = [{"name": "pencil_01", "scale": [SCALE, SCALE, SCALE],
          "children": list(range(1, len(meshes) + 1))}]
for i in range(len(meshes)):
    nodes.append({"mesh": i})

gltf = {
    "asset": {"version": "2.0", "generator": "make_pencil.py"},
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
ys = [p[1] for pos, *_ in PARTS for p in pos]
xs = [p[0] for pos, *_ in PARTS for p in pos]
print("wrote", OUT, len(OUT.read_bytes()), "bytes,", len(meshes), "primitives,",
      "bbox y", round(min(ys), 3), round(max(ys), 3), "x", round(min(xs), 3),
      round(max(xs), 3))
