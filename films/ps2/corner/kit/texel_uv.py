"""texel_uv.py - give a built glb metre-scale box-projected UVs and named materials, so lift.tsx can re-skin it
with tiling PS2 textures by overriding materials (Surface, uv_transform 1/tile). Vertex positions are unchanged:
faces are only split along the projection seams so every face gets its own straight course.

usage: [RENAME=node=mat,...] python3 kit/texel_uv.py IN.glb OUT.glb
Material name = existing name, else the node name with its trailing _N index removed (booth_6 -> booth).
Pieces with several colours get name_k per distinct colour (backbar_0, backbar_1, ...).
"""
import os
import re
import sys
from collections import defaultdict

import numpy as np
import trimesh


DROP = [float(v) for v in os.environ.get("DROP", "").split(",") if v]
RENAME = dict(kv.split("=") for kv in os.environ.get("RENAME", "").split(",") if kv)


def box_uv(verts_world, faces, normals):
    ax = np.abs(normals).argmax(1)
    uv = np.zeros((len(faces), 3, 2))
    for i, a in enumerate(ax):
        p = verts_world[faces[i]]
        if a == 0:
            uv[i] = p[:, [2, 1]] * [np.sign(normals[i, 0]) or 1, 1]
        elif a == 1:
            uv[i] = p[:, [0, 2]]
        else:
            uv[i] = p[:, [0, 1]] * [-(np.sign(normals[i, 2]) or 1), 1]
    return uv


def main(src, dst):
    s = trimesh.load(src)
    out = trimesh.Scene()
    colours = defaultdict(list)
    for node in s.graph.nodes_geometry:
        M, gname = s.graph[node]
        g = s.geometry[gname]
        base = re.sub(r"_\d+$", "", node)
        mat = getattr(g.visual, "material", None)
        col = None
        if mat is not None and getattr(mat, "baseColorFactor", None) is not None:
            col = tuple(np.asarray(mat.baseColorFactor).tolist())
        if col not in colours[base]:
            colours[base].append(col)
    for node in s.graph.nodes_geometry:
        M, gname = s.graph[node]
        g = s.geometry[gname]
        base = re.sub(r"_\d+$", "", node)
        mat = getattr(g.visual, "material", None)
        if mat is None:
            mat = trimesh.visual.material.PBRMaterial(baseColorFactor=[1, 1, 1, 1])
        elif not isinstance(mat, trimesh.visual.material.PBRMaterial):
            mat = mat.to_pbr()
        col = tuple(np.asarray(mat.baseColorFactor).tolist()) if getattr(mat, "baseColorFactor", None) is not None else None
        name = mat.name
        if not name:
            ks = colours[base]
            name = base if len(ks) == 1 else f"{base}_{ks.index(col)}"
        name = RENAME.get(node, name)
        mat = mat.copy(); mat.name = name
        vc = None
        va = getattr(g.visual, "vertex_attributes", {}) or {}
        if "color" in va:
            vc = np.asarray(va["color"])
        F = g.faces
        if DROP:
            a, b = np.array(DROP[:3]), np.array(DROP[3:])
            Tw = trimesh.transformations.transform_points(g.vertices, M)[F]
            inside = ((Tw >= a - 1e-4) & (Tw <= b + 1e-4)).all((1, 2))
            if inside.any():
                print("  drop", node, int(inside.sum()), "faces")
            F = F[~inside]
        V = g.vertices[F].reshape(-1, 3)
        W = trimesh.transformations.transform_points(V, M)
        nW = trimesh.Trimesh(W, np.arange(len(W)).reshape(-1, 3), process=False).face_normals
        uv = box_uv(W, np.arange(len(W)).reshape(-1, 3), nW).reshape(-1, 2)
        old = getattr(g.visual, "uv", None)
        if old is not None and getattr(mat, "baseColorTexture", None) is not None:
            uv = np.asarray(old)[F].reshape(-1, 2)
        m = trimesh.Trimesh(V, np.arange(len(V)).reshape(-1, 3), process=False)
        vis = trimesh.visual.TextureVisuals(uv=uv, material=mat)
        if vc is not None:
            vis.vertex_attributes["color"] = vc[F].reshape(len(V), -1)
        m.visual = vis
        m.vertex_normals = g.vertex_normals[F].reshape(-1, 3)
        out.add_geometry(m, node_name=node, geom_name=node, transform=M)
    out.export(dst, include_normals=True)
    names = sorted({out.geometry[n].visual.material.name for n in out.geometry})
    print(dst, len(out.geometry), "parts; materials:", " ".join(names))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
