"""Deterministic, generated-only bunker set for the 7882 rebuild.

Everything here is code-generated geometry: no image textures, no reference
pixels, no copied frames. Dimensions come exclusively from layout.json through
`layout_schema.anchor`. The pure `scene_spec()` is the source of truth for
counts and SHA-256 digest; `build_scene()` is the bpy translation used by the
t1 chunk driver (`render_chunks.py --scene-module ...`).
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

# The chunk driver loads this file by path via importlib; make sibling modules
# importable exactly as frame_scene.py does.
SCENE_DIR = Path(__file__).resolve().parent
if str(SCENE_DIR) not in sys.path:
    sys.path.insert(0, str(SCENE_DIR))

import lighting  # noqa: E402
import materials  # noqa: E402
from layout_schema import LAYOUT_PATH, anchor  # noqa: E402

SET_VERSION = "bunker-set/1"


# ---------------------------------------------------------------------------
# Deterministic helpers (pure Python, no bpy)
# ---------------------------------------------------------------------------
def _r(value: float) -> float:
    return round(float(value), 6)


def _jit(key: str) -> float:
    """Stable [-1, 1] pseudo-random value; never uses global random state."""
    digest = hashlib.sha256(f"{SET_VERSION}:{key}".encode()).digest()
    return int.from_bytes(digest[:4], "big") / 0xFFFFFFFF * 2.0 - 1.0


def _bbox(points: list[tuple[float, float, float]]) -> list[float]:
    xs, ys, zs = zip(*points)
    return [_r(min(xs)), _r(min(ys)), _r(min(zs)), _r(max(xs)), _r(max(ys)), _r(max(zs))]


def _v_box(spec: dict) -> list[tuple[float, float, float]]:
    cx, cy, cz = spec["center"]
    hx, hy, hz = (s / 2 for s in spec["size"])
    return [(cx + sx * hx, cy + sy * hy, cz + sz * hz)
            for sx, sy, sz in itertools.product((-1, 1), repeat=3)]


def _v_bevel(spec: dict) -> list[tuple[float, float, float]]:
    cx, cy, cz = spec["center"]
    hx, hy, hz = (s / 2 for s in spec["size"])
    half = (hx, hy, hz)
    chips = set(spec.get("chips", []))
    verts = []
    for corner, signs in enumerate(itertools.product((-1, 1), repeat=3)):
        c = spec["chamfer"] * (1.62 if corner in chips else 1.0)
        c = min(c, min(half) * 0.34)
        for axis in range(3):
            offset = [signs[i] * half[i] for i in range(3)]
            offset[axis] = signs[axis] * (half[axis] - c)
            verts.append((cx + offset[0], cy + offset[1], cz + offset[2]))
    return verts


def _v_prism(spec: dict) -> list[tuple[float, float, float]]:
    x0, x1 = spec["x0"], spec["x1"]
    return [(x, y, z) for x in (x0, x1) for y, z in spec["points_yz"]]


def _v_cylinder(spec: dict) -> list[tuple[float, float, float]]:
    axis = {"x": 0, "y": 1, "z": 2}.get(spec["axis"], spec["axis"])
    seg = int(spec["segments"])
    cx, cy, cz = spec["center"]
    radius, depth = spec["radius"], spec["depth"]
    other = [i for i in range(3) if i != axis]
    base = [cx, cy, cz]
    verts = []
    for side in (-1, 1):
        base[axis] = spec["center"][axis] + side * depth / 2
        for k in range(seg):
            angle = 2 * math.pi * k / seg
            p = list(base)
            p[other[0]] += radius * math.cos(angle)
            p[other[1]] += radius * math.sin(angle)
            verts.append(tuple(p))
    return verts


def vertices(spec: dict) -> list[tuple[float, float, float]]:
    kind = spec["kind"]
    if kind == "box":
        return _v_box(spec)
    if kind == "bevel":
        return _v_bevel(spec)
    if kind == "prism":
        return _v_prism(spec)
    if kind == "cylinder":
        return _v_cylinder(spec)
    if kind == "poly":
        return [tuple(p) for p in spec["points"]]
    raise ValueError(f"unknown geometry kind {kind}")


def _bevel_faces(spec: dict) -> list[list[int]]:
    """24-vertex, 18-face chamfered box (6 octagons + 12 edge facets)."""
    index = {}
    for corner, signs in enumerate(itertools.product((-1, 1), repeat=3)):
        for axis in range(3):
            index[(signs, axis)] = corner * 3 + axis
    faces = []
    # Six octagonal main faces, ordered around their perimeter.
    for axis in range(3):
        others = [a for a in range(3) if a != axis]
        for sign in (-1, 1):
            face = []
            for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
                signs = [0, 0, 0]
                signs[axis] = sign
                signs[others[0]] = s1
                signs[others[1]] = s2
                key = tuple(signs)
                a, b = index[(key, others[0])], index[(key, others[1])]
                face.extend([a, b] if s1 == s2 else [b, a])
            faces.append(face)
    # Twelve chamfer facets along the original cube edges.
    for axis_a in range(3):
        for axis_b in range(axis_a + 1, 3):
            axis_v = 3 - axis_a - axis_b
            for sa, sb in itertools.product((-1, 1), repeat=2):
                signs = [0, 0, 0]
                signs[axis_a], signs[axis_b] = sa, sb
                signs[axis_v] = -1
                neg = tuple(signs)
                signs[axis_v] = 1
                pos = tuple(signs)
                faces.append([index[(neg, axis_a)], index[(neg, axis_b)],
                              index[(pos, axis_b)], index[(pos, axis_a)]])
    return faces


def _fix_winding(verts: list[tuple[float, float, float]], faces: list[list[int]]) -> list[list[int]]:
    cx = sum(p[0] for p in verts) / len(verts)
    cy = sum(p[1] for p in verts) / len(verts)
    cz = sum(p[2] for p in verts) / len(verts)
    out = []
    for face in faces:
        nx = ny = nz = 0.0
        for i, a in enumerate(face):
            b = face[(i + 1) % len(face)]
            x1, y1, z1 = verts[a]
            x2, y2, z2 = verts[b]
            nx += (y1 - y2) * (z1 + z2)
            ny += (z1 - z2) * (x1 + x2)
            nz += (x1 - x2) * (y1 + y2)
        fx = sum(verts[i][0] for i in face) / len(face) - cx
        fy = sum(verts[i][1] for i in face) / len(face) - cy
        fz = sum(verts[i][2] for i in face) / len(face) - cz
        out.append(list(reversed(face)) if nx * fx + ny * fy + nz * fz < 0 else list(face))
    return out


def faces(spec: dict) -> list[list[int]]:
    kind = spec["kind"]
    verts = vertices(spec)
    if kind == "box":
        raw = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
               (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    elif kind == "bevel":
        raw = _bevel_faces(spec)
    elif kind == "prism":
        n = len(spec["points_yz"])
        raw = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        raw += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    elif kind == "cylinder":
        n = int(spec["segments"])
        raw = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        raw += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    elif kind == "poly":
        raw = [tuple(range(len(verts)))]
    else:
        raise ValueError(kind)
    return _fix_winding(verts, raw)


def _obj(name: str, kind: str, group: str, material: str, detail: str, **kwargs) -> dict:
    spec = {"name": name, "kind": kind, "group": group,
            "material": material, "detail": detail, **kwargs}
    vs = vertices(spec)
    spec["verts"] = len(vs)
    spec["bbox"] = _bbox(vs)
    return spec


def box(name, center, size, group, material, detail) -> dict:
    return _obj(name, "box", group, material, detail,
                center=[_r(v) for v in center], size=[_r(v) for v in size])


def bevel(name, center, size, group, material, detail, chamfer=0.05, chips=()) -> dict:
    return _obj(name, "bevel", group, material, detail,
                center=[_r(v) for v in center], size=[_r(v) for v in size],
                chamfer=_r(chamfer), chips=sorted(set(chips)))


def prism(name, x0, x1, points_yz, group, material, detail) -> dict:
    return _obj(name, "prism", group, material, detail,
                x0=_r(x0), x1=_r(x1),
                points_yz=[[_r(y), _r(z)] for y, z in points_yz])


def cylinder(name, center, radius, depth, axis, group, material, detail, segments=10) -> dict:
    return _obj(name, "cylinder", group, material, detail,
                center=[_r(v) for v in center], radius=_r(radius), depth=_r(depth),
                axis=axis, segments=segments)


def poly(name, points, group, material, detail) -> dict:
    return _obj(name, "poly", group, material, detail,
                points=[[_r(v) for v in p] for p in points])


def _rect(x0, x1, y0, y1, z) -> list[tuple[float, float, float]]:
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


# ---------------------------------------------------------------------------
# Set construction: each group carries >=3 distinct detailing elements
# ---------------------------------------------------------------------------
def _stair_objects(layout: dict) -> list[dict]:
    out = []
    count = int(anchor(layout, "stair.tread_count"))
    rise, going, width = (anchor(layout, f"stair.{k}") for k in ("rise", "going", "width"))
    nosing, stringer = (anchor(layout, f"stair.{k}") for k in ("nosing_overhang", "stringer_thickness"))
    tread_t = min(stringer, going * 0.22)
    run, total = count * going, count * rise
    for i in range(count):
        y0, top = i * going, (i + 1) * rise
        out.append(box(f"stair_tread_{i:02d}", (0, y0 + going / 2 - nosing / 2, top - tread_t / 2),
                       (width, going + nosing, tread_t), "stairs",
                       "MAT_White_Concrete", "tread slab"))
        out.append(bevel(f"stair_nosing_{i:02d}", (0, y0 - nosing / 2 + 0.004, top - tread_t / 2),
                         (width, nosing + 0.012, tread_t * 0.78), "stairs",
                         "MAT_White_Concrete", "nosing overhang", chamfer=0.007))
        out.append(box(f"stair_riser_{i:02d}", (0, y0 - 0.032, i * rise + rise / 2),
                       (width, 0.064, rise), "stairs", "MAT_White_Concrete", "riser"))
        out.append(box(f"stair_riser_inset_{i:02d}", (0, y0 - 0.066, i * rise + rise * 0.52),
                       (width * 0.72, 0.012, rise * 0.58), "stairs",
                       "MAT_Concrete_ShadowSide", "recessed riser panel"))
        out.append(box(f"stair_groove_{i:02d}", (0, y0 + going * 0.38, top + 0.002),
                       (width * 0.88, 0.016, 0.004), "stairs",
                       "MAT_Joint_Dark", "anti-slip formwork groove"))
        out.append(box(f"stair_soffit_lip_{i:02d}", (0, y0 + going / 2, top - tread_t - 0.028),
                       (width, going * 0.78, 0.05), "stairs",
                       "MAT_Concrete_ShadowSide", "visible tread underside"))
        for side, x in (("L", -width / 2 - 0.03), ("R", width / 2 + 0.03)):
            out.append(cylinder(f"stair_bolt_{i:02d}_{side}", (x, y0 + going * 0.2, top + 0.004),
                                0.014, 0.012, "z", "stairs", "MAT_Metal_Painted",
                                "tread fixing bolt", segments=8))
        # Hard contact darkness where the riser meets the tread below.
        out.append(poly(f"stair_contact_{i:02d}",
                        _rect(-width / 2 + 0.03, width / 2 - 0.03, y0 - nosing, y0 + 0.05,
                              i * rise + 0.003), "stairs", "MAT_Contact_Shadow",
                        "step junction contact darkness"))
    for side, x0, x1 in (("left", -width / 2 - stringer, -width / 2),
                         ("right", width / 2, width / 2 + stringer)):
        out.append(prism(f"stair_stringer_{side}", x0, x1,
                         [(0, -0.30), (run, total - 0.30), (run, total + 0.05), (0, 0.05)],
                         "stairs", "MAT_Tan_Concrete", "sloped stringer"))
        for i in range(1, count):
            y = i * going
            out.append(cylinder(f"stair_stringer_pin_{side}_{i:02d}",
                                (x0 + stringer / 2, y, i * rise - 0.11),
                                0.018, stringer * 1.08, "x", "stairs",
                                "MAT_Rust_Metal", "stringer pin", segments=8))
    out.append(prism("stair_soffit_slab", -width / 2, width / 2,
                     [(0, -0.30), (run, total - 0.30), (run, total - 0.46), (0, -0.46)],
                     "stairs", "MAT_Concrete_ShadowSide", "sloped soffit underside"))
    for i in (1, 3, 5):
        y = min(i * going * 0.98, run - 0.04)
        z = i * rise if i <= count else total
        out.append(prism(f"stair_soffit_rib_{i}", -width / 2, width / 2,
                         [(y - 0.04, z - 0.46), (y + 0.04, z - 0.46),
                          (y + 0.04, z - 0.28), (y - 0.04, z - 0.28)],
                         "stairs", "MAT_Tan_Concrete", "soffit rib"))
    return out


def _landing_objects(layout: dict) -> list[dict]:
    out = []
    slab_t = anchor(layout, "parapet_and_roof.roof_thickness")
    for key in ("lower_landing", "upper_landing"):
        y0 = anchor(layout, f"{key}.y_start")
        depth, width, z = (anchor(layout, f"{key}.{k}")
                           for k in ("depth_m", "width_m", "floor_z"))
        out.append(box(f"{key}_slab", (0, y0 + depth / 2, z - slab_t / 2),
                       (width, depth, slab_t), "landings",
                       "MAT_White_Concrete", "landing slab"))
        edge_y = y0 if key == "upper_landing" else y0 + depth
        out.append(bevel(f"{key}_nosing", (0, edge_y, z - 0.04),
                         (width, 0.09, 0.11), "landings",
                         "MAT_White_Concrete", "landing edge nosing", chamfer=0.012))
        for k in range(3):
            y = y0 + depth * (k + 1) / 4
            out.append(box(f"{key}_joint_{k}", (0, y, z + 0.002),
                           (width * 0.96, 0.016, 0.004), "landings",
                           "MAT_Joint_Dark", "expansion joint"))
        for side, x in (("left", -width * 0.32), ("right", width * 0.32)):
            out.append(box(f"{key}_support_{side}", (x, y0 + depth / 2, z - slab_t - 0.22),
                           (0.28, depth * 0.72, 0.44), "landings",
                           "MAT_Grey_Concrete", "landing support pier"))
    return out


def _doorway_y(layout: dict) -> float:
    return anchor(layout, "courtyard.y_range")[1] - anchor(layout, "courtyard.depth_m") * 0.5


def _wall_objects(layout: dict) -> list[dict]:
    out = []
    xr = anchor(layout, "courtyard.x_range")
    y0, y1 = anchor(layout, "courtyard.y_range")
    wall_t, wall_h, wall_len = (anchor(layout, f"walls.{k}") for k in ("thickness", "height", "length"))
    wy0, wy1 = y0, y0 + wall_len
    door_y = _doorway_y(layout)
    open_w, open_h = (anchor(layout, f"alcove.opening_{k}") for k in ("width", "height"))
    sill, lintel = (anchor(layout, f"alcove.{k}_height") for k in ("sill", "lintel"))
    recess = anchor(layout, "alcove.recess_depth")
    dy0, dy1 = door_y - open_w / 2, door_y + open_w / 2

    out.append(bevel("wall_left_shell",
                     (xr[0] - wall_t / 2, (wy0 + wy1) / 2, wall_h / 2),
                     (wall_t, wall_len, wall_h), "walls", "MAT_Tan_Concrete",
                     "left bunker wall", chamfer=0.04))
    # Right wall is assembled around a real opening: no single-box doorway.
    for tag, a, b in (("south", wy0, dy0), ("north", dy1, wy1)):
        out.append(box(f"wall_right_{tag}",
                       (xr[1] + wall_t / 2, (a + b) / 2, wall_h / 2),
                       (wall_t, b - a, wall_h), "walls", "MAT_Grey_Concrete",
                       "door wall segment"))
    out.append(box("wall_right_sill", (xr[1] + wall_t / 2, door_y, sill / 2),
                   (wall_t, open_w, sill), "walls", "MAT_Grey_Concrete", "doorway sill wall"))
    out.append(box("wall_right_lintel", (xr[1] + wall_t / 2, door_y, (sill + open_h + wall_h) / 2),
                   (wall_t, open_w, wall_h - sill - open_h), "walls",
                   "MAT_Grey_Concrete", "doorway lintel wall"))

    # Inner cheek wall beside the stairs, with the same detailing language.
    cheek_x = -anchor(layout, "stair.width") / 2 - 0.52
    cheek_len = anchor(layout, "stair.run_length") + 0.45
    cheek_h = anchor(layout, "stair.total_rise") + lintel
    out.append(bevel("wall_stair_cheek", (cheek_x, cheek_len / 2 - 0.1, cheek_h / 2),
                     (0.48, cheek_len, cheek_h), "walls", "MAT_Tan_Concrete",
                     "stair cheek wall", chamfer=0.05, chips=(0, 5)))

    # Detailing: formwork board lines, darker damp band at base, tie holes.
    for side, face_x in (("left", xr[0] + 0.008), ("right", xr[1] - 0.008)):
        for k in range(1, 13):
            z = min(k * wall_h / 13, wall_h - 0.12)
            if side == "right" and dy0 < door_y < dy1 and z < sill + open_h:
                a, b = wy0, dy0
            else:
                a, b = wy0, wy1
            out.append(box(f"board_line_{side}_{k:02d}", (face_x, (a + b) / 2, z),
                           (0.014, b - a, 0.016), "walls", "MAT_Joint_Dark",
                           "formwork board line"))
        out.append(box(f"damp_band_{side}", (face_x, (wy0 + wy1) / 2, 0.19),
                       (0.018, wall_len, 0.38), "walls", "MAT_Damp_Band",
                       "damp band at wall base"))
        for iy in range(5):
            y = wy0 + wall_len * (iy + 0.5) / 5
            for iz in range(5):
                z = 0.55 + iz * (wall_h - 1.0) / 5
                if side == "right" and dy0 < y < dy1 and z < sill + open_h:
                    continue
                out.append(cylinder(f"tie_hole_{side}_{iy}_{iz}", (face_x, y, z),
                                    0.028, 0.022, "x", "walls", "MAT_Joint_Dark",
                                    "formwork tie hole", segments=8))
                out.append(cylinder(f"tie_ring_{side}_{iy}_{iz}", (face_x - 0.004, y, z),
                                    0.046, 0.010, "x", "walls", "MAT_Rust_Metal",
                                    "tie hole rust ring", segments=8))
    for k in range(6):
        z = 0.35 + k * (cheek_h - 0.5) / 6
        out.append(box(f"board_line_cheek_{k}", (cheek_x + 0.246, cheek_len / 2 - 0.1, z),
                       (0.012, cheek_len * 0.94, 0.014), "walls",
                       "MAT_Joint_Dark", "cheek formwork line"))
    return out


def _doorway_objects(layout: dict) -> list[dict]:
    out = []
    xr = anchor(layout, "courtyard.x_range")
    y = _doorway_y(layout)
    open_w, open_h = (anchor(layout, f"alcove.opening_{k}") for k in ("width", "height"))
    recess, sill, lintel = (anchor(layout, f"alcove.{k}_height") if k != "recess_depth"
                            else anchor(layout, "alcove.recess_depth")
                            for k in ("recess_depth", "sill", "lintel"))
    face = xr[1]
    dy0, dy1 = y - open_w / 2, y + open_w / 2
    # Dark interior volume sits behind the wall face: a genuine recess.
    out.append(box("door_dark_volume", (face + recess * 0.50, y, sill + open_h / 2),
                   (recess * 0.92, open_w - 0.06, open_h - 0.04), "doorway",
                   "MAT_Door_Interior", "dark interior volume"))
    out.append(box("door_back_wall", (face + recess + 0.07, y, sill + open_h / 2),
                   (0.12, open_w + 0.12, open_h + 0.12), "doorway",
                   "MAT_Concrete_ShadowSide", "recess back wall"))
    for side, sy in (("south", -1), ("north", 1)):
        out.append(bevel(f"door_frame_jamb_{side}",
                         (face + recess * 0.08, y + sy * (open_w / 2 - 0.035), sill + open_h / 2),
                         (recess * 0.9, 0.075, open_h), "doorway",
                         "MAT_Metal_Painted", "painted metal jamb", chamfer=0.012))
        out.append(box(f"door_rust_strip_{side}",
                       (face + recess * 0.08, y + sy * (open_w / 2 - 0.082), sill + open_h * 0.35),
                       (recess * 0.7, 0.02, open_h * 0.42), "doorway",
                       "MAT_Rust_Metal", "rust strip on frame"))
    out.append(bevel("door_frame_lintel", (face + recess * 0.08, y, sill + open_h - 0.03),
                     (recess * 0.9, open_w, lintel), "doorway",
                     "MAT_Metal_Painted", "lintel over opening", chamfer=0.015))
    out.append(box("door_sill_plate", (face + recess * 0.16, y, sill + 0.012),
                   (recess * 0.72, open_w - 0.04, 0.024), "doorway",
                   "MAT_Rust_Metal", "threshold sill plate"))
    out.append(bevel("door_leaf", (face + recess * 0.84, y, sill + open_h * 0.49),
                     (0.075, open_w - 0.16, open_h - 0.14), "doorway",
                     "MAT_Metal_Painted", "door leaf", chamfer=0.03, chips=(0, 3)))
    out.append(box("door_slit", (face + recess * 0.88, y + open_w * 0.06,
                                 sill + open_h * 0.52),
                   (0.085, 0.035, open_h * 0.42), "doorway",
                   "MAT_Door_Interior", "vertical firing slit"))
    for k in range(3):
        out.append(cylinder(f"door_hinge_{k}",
                            (face + recess * 0.62, y - open_w / 2 + 0.07,
                             sill + open_h * (0.2 + 0.28 * k)),
                            0.026, 0.10, "y", "doorway", "MAT_Rust_Metal",
                            "door hinge", segments=8))
    out.append(poly("door_contact_shadow",
                    _rect(face - 0.02, face + 0.28, dy0 - 0.05, dy1 + 0.05, sill + 0.004),
                    "doorway", "MAT_Contact_Shadow", "sill contact darkness"))
    return out


def _parapet_objects(layout: dict) -> list[dict]:
    out = []
    width = anchor(layout, "upper_landing.width_m")
    y0 = anchor(layout, "upper_landing.y_start")
    depth = anchor(layout, "upper_landing.depth_m") + anchor(layout, "stair.going") * 2
    roof_z, roof_t = (anchor(layout, f"parapet_and_roof.roof_{k}")
                      for k in ("height", "thickness"))
    parapet_h, coping = (anchor(layout, f"parapet_and_roof.{k}")
                         for k in ("parapet_height", "coping_thickness"))
    out.append(box("roof_slab", (0, y0 + depth / 2, roof_z - roof_t / 2),
                   (width, depth, roof_t), "parapet",
                   "MAT_Courtyard_Asphalt", "flat tan roof slab"))
    out.append(bevel("roof_drip_edge", (0, y0 - 0.045, roof_z - roof_t - 0.045),
                     (width + 0.08, 0.11, 0.09), "parapet",
                     "MAT_Concrete_ShadowSide", "roof drip edge", chamfer=0.012))
    for side, x in (("front", y0), ("back", y0 + depth)):
        out.append(box(f"parapet_{side}", (0, x, roof_z + parapet_h / 2),
                       (width, 0.16, parapet_h), "parapet",
                       "MAT_Tan_Concrete", "parapet wall"))
        out.append(bevel(f"parapet_coping_{side}", (0, x, roof_z + parapet_h + coping / 2),
                         (width + 0.10, 0.24, coping), "parapet",
                         "MAT_White_Concrete", "parapet coping", chamfer=0.018))
    for side, x in (("left", -width / 2), ("right", width / 2)):
        out.append(box(f"parapet_{side}", (x, y0 + depth / 2, roof_z + parapet_h / 2),
                       (0.16, depth, parapet_h), "parapet",
                       "MAT_Tan_Concrete", "side parapet wall"))
        out.append(bevel(f"parapet_coping_{side}",
                         (x, y0 + depth / 2, roof_z + parapet_h + coping / 2),
                         (0.26, depth + 0.10, coping), "parapet",
                         "MAT_White_Concrete", "side coping", chamfer=0.018))
        for k in range(3):
            y = y0 + depth * (k + 0.5) / 3
            out.append(box(f"parapet_pilaster_{side}_{k}",
                           (x * 0.99, y, roof_z + parapet_h * 0.42),
                           (0.22, 0.19, parapet_h * 0.84), "parapet",
                           "MAT_Tan_Concrete", "parapet pilaster"))
    for k in range(4):
        y = y0 + depth * (k + 0.5) / 4
        out.append(box(f"roof_joint_{k}", (0, y, roof_z + 0.002),
                       (width * 0.94, 0.016, 0.004), "parapet",
                       "MAT_Joint_Dark", "roof expansion joint"))
    return out


def cover_world_specs(layout: dict) -> list[dict]:
    """Four anchored cover blocks, staggered in depth inside the courtyard."""
    depth = anchor(layout, "courtyard.depth_m")
    xmin = anchor(layout, "courtyard.x_range")[0]
    shots = (6, 8, 10, 12)
    out = []
    for rank, shot in enumerate(shots):
        prefix = f"cover_blocks.shot_{shot:02d}"
        nx = anchor(layout, f"{prefix}.centre_nx")
        ny = anchor(layout, f"{prefix}.centre_ny")
        w, h = anchor(layout, f"{prefix}.width_m"), anchor(layout, f"{prefix}.height_m")
        d = min(anchor(layout, "walls.thickness"), anchor(layout, "stair.going") * 2)
        raw_x = (nx - 0.5) * anchor(layout, "courtyard.width_m") * 0.9 - 0.5
        x = max(xmin + w / 2 + 0.06, min(-0.45, raw_x + 0.02 * rank))
        y = -depth * (0.18 + 0.19 * rank) - 0.09 * ny
        out.append({"shot": shot, "name": f"cover_{shot:02d}", "center": [_r(x), _r(y), _r(h / 2)],
                    "size": [_r(w), _r(d), _r(h)], "depth": _r(d),
                    "screen": [_r(nx), _r(ny)]})
    return out


def _cover_objects(layout: dict) -> list[dict]:
    out = []
    sill = anchor(layout, "alcove.sill_height")
    for index, spec in enumerate(cover_world_specs(layout)):
        name, (cx, cy, cz) = spec["name"], spec["center"]
        w, d, h = spec["size"]
        chips = (0, 3 + (index % 2), 5) if index % 2 == 0 else (1, 4, 6)
        material = ("MAT_White_Concrete" if index % 2 == 0 else "MAT_Grey_Concrete")
        out.append(bevel(f"{name}_body", (cx, cy, cz), (w, d, h), "cover", material,
                         "chamfered cover block", chamfer=0.075, chips=chips))
        out.append(box(f"{name}_plinth", (cx, cy, sill * 0.5),
                       (w + 0.14, d + 0.14, sill), "cover",
                       "MAT_Concrete_ShadowSide", "cover plinth"))
        out.append(bevel(f"{name}_cap", (cx, cy, h + 0.025),
                         (w - 0.10, d - 0.10, 0.05), "cover",
                         "MAT_White_Concrete", "cover top cap", chamfer=0.015))
        for k, corner in enumerate(chips):
            sx = -1 if corner in (0, 1, 4, 5) else 1
            sy = -1 if corner in (0, 3, 4) else 1
            x = cx + sx * (w / 2 - 0.07)
            y = cy + sy * (d / 2 - 0.07)
            out.append(poly(f"{name}_chip_{k}",
                            [(x - 0.11, y, h + 0.002), (x + 0.11, y, h + 0.002),
                             (x, y + sy * 0.14, h + 0.002)], "cover",
                            "MAT_Concrete_ShadowSide", "chipped corner facet"))
        for k in range(4):
            z = 0.34 + k * (h - 0.5) / 4
            out.append(box(f"{name}_board_line_{k}", (cx, cy - d / 2 - 0.006, z),
                           (w * 0.86, 0.012, 0.014), "cover",
                           "MAT_Joint_Dark", "cover formwork line"))
        for k in range(2):
            out.append(cylinder(f"{name}_tie_{k}",
                                (cx + (k - 0.5) * w * 0.45, cy - d / 2 - 0.008, h * 0.62),
                                0.024, 0.018, "y", "cover", "MAT_Joint_Dark",
                                "cover tie hole", segments=8))
        out.append(poly(f"{name}_contact_shadow",
                        _rect(cx - w / 2 - 0.10, cx + w / 2 + 0.10,
                              cy - d / 2 - 0.25, cy + d / 2 + 0.25, 0.004),
                        "cover", "MAT_Contact_Shadow", "contact darkness under cover"))
    return out


def _courtyard_objects(layout: dict) -> list[dict]:
    out = []
    xr = anchor(layout, "courtyard.x_range")
    yr = anchor(layout, "courtyard.y_range")
    width, depth = xr[1] - xr[0], yr[1] - yr[0]
    slab_t = anchor(layout, "parapet_and_roof.roof_thickness")
    out.append(box("courtyard_floor", ((xr[0] + xr[1]) / 2, (yr[0] + yr[1]) / 2, -slab_t / 2),
                   (width, depth, slab_t), "courtyard", "MAT_Courtyard_Asphalt",
                   "asphalt/dirt ground slab"))
    for k in range(1, 5):
        y = yr[0] + depth * k / 5
        out.append(box(f"courtyard_joint_transverse_{k}", (0, y, 0.003),
                       (width * 0.97, 0.022, 0.006), "courtyard",
                       "MAT_Joint_Dark", "expansion joint"))
    for side, x in (("left", -width * 0.28), ("right", width * 0.28)):
        out.append(box(f"courtyard_joint_{side}", (x, yr[0] + depth / 2, 0.003),
                       (0.022, depth * 0.96, 0.006), "courtyard",
                       "MAT_Joint_Dark", "expansion joint"))
    drain_y = yr[0] + depth * 0.12
    out.append(box("courtyard_drain_channel", (0, drain_y, -0.03),
                   (width * 0.88, 0.24, 0.07), "courtyard",
                   "MAT_Joint_Dark", "drain channel"))
    for k in range(12):
        x = -width * 0.43 + k * (width * 0.86 / 11)
        out.append(box(f"courtyard_drain_grate_{k:02d}", (x, drain_y, 0.005),
                       (0.035, 0.20, 0.02), "courtyard",
                       "MAT_Metal_Painted" if k % 3 else "MAT_Rust_Metal",
                       "drain grate bar"))
    for k in range(8):
        cx = (xr[0] + 0.35) + (width - 0.7) * ((k * 0.371 + 0.12) % 1.0)
        cy = yr[0] + depth * (0.18 + 0.11 * ((k * 0.53 + 0.19) % 1.0))
        rx, ry = 0.24 + 0.08 * abs(_jit(f"stain_x_{k}")), 0.16 + 0.07 * abs(_jit(f"stain_y_{k}"))
        pts = [(cx + rx * math.cos(2 * math.pi * n / 7) * (0.8 + 0.2 * _jit(f"stain_{k}_{n}")),
                cy + ry * math.sin(2 * math.pi * n / 7) * (0.8 + 0.2 * _jit(f"stain_{k}_{n}b")),
                0.004) for n in range(7)]
        out.append(poly(f"courtyard_stain_{k:02d}", pts, "courtyard",
                        "MAT_Stain_Dust", "dust/stain patch"))
    for side, x in (("left", xr[0] + 0.12), ("right", xr[1] - 0.12)):
        out.append(poly(f"courtyard_wall_contact_{side}",
                        _rect(x - 0.14, x + 0.14, yr[0] + 0.1, yr[1] - 0.1, 0.005),
                        "courtyard", "MAT_Contact_Shadow", "wall base contact darkness"))
    return out


def scene_spec(layout: dict) -> dict:
    """Pure, deterministic set description. No bpy and no image data."""
    materials.assert_material_specs()
    light = lighting.validate_lighting(layout)
    objects = []
    objects += _stair_objects(layout)
    objects += _landing_objects(layout)
    objects += _wall_objects(layout)
    objects += _doorway_objects(layout)
    objects += _parapet_objects(layout)
    objects += _cover_objects(layout)
    objects += _courtyard_objects(layout)
    names = [o["name"] for o in objects]
    assert len(names) == len(set(names)), "duplicate set object name"
    digest_payload = {
        "version": SET_VERSION,
        "layout_sha256": hashlib.sha256(LAYOUT_PATH.read_bytes()).hexdigest(),
        "materials": [s["name"] for s in materials.MATERIAL_SPECS],
        "material_digest": materials.material_spec_digest(),
        "lights": light,
        "objects": objects,
    }
    digest = hashlib.sha256(json.dumps(digest_payload, sort_keys=True,
                                      separators=(",", ":")).encode()).hexdigest()
    return {"version": SET_VERSION, "digest": digest, "objects": objects,
            "materials": [s["name"] for s in materials.MATERIAL_SPECS],
            "lights": light, "layout_sha256": digest_payload["layout_sha256"]}


def summarize(spec: dict) -> dict:
    objects = spec["objects"]
    groups: dict[str, int] = {}
    details: dict[str, set[str]] = {}
    for ob in objects:
        groups[ob["group"]] = groups.get(ob["group"], 0) + 1
        details.setdefault(ob["group"], set()).add(ob["detail"])
    bboxes = {}
    for key, group in (("stairs", "stairs"), ("parapet", "parapet"),
                       ("doorway", "doorway"), ("covers", "cover")):
        pts = [p for ob in objects if ob["group"] == group
               for p in (ob["bbox"][:3], ob["bbox"][3:])]
        bboxes[key] = _bbox(pts) if pts else []
    return {
        "version": spec["version"], "digest": spec["digest"],
        "layout_sha256": spec["layout_sha256"],
        "object_count": len(objects),
        "vertex_count": sum(o["verts"] for o in objects),
        "face_count": sum(len(faces(o)) for o in objects),
        "material_count": len(spec["materials"]),
        "objects_by_group": dict(sorted(groups.items())),
        "details_by_group": {k: sorted(v) for k, v in sorted(details.items())},
        "world_bboxes": bboxes,
        "material_spec_digest": materials.material_spec_digest(),
    }


# ---------------------------------------------------------------------------
# Camera views for the three budgeted t4 set stills (t5 owns final cameras)
# ---------------------------------------------------------------------------
STILL_VIEWS = {
    1: {"name": "wide_01_03", "location": [2.15, -5.15, 3.25],
        "target": [0.05, 0.65, 2.35], "lens_scale": 0.92},
    2: {"name": "stair_close_04_05", "location": [1.62, -2.25, 1.55],
        "target": [-0.05, 1.35, 2.30], "lens_scale": 1.12},
    3: {"name": "doorway_06_10", "location": [1.72, -3.04, 1.48],
        "target": [3.15, -3.05, 1.22], "lens_scale": 0.56},
}


# ---------------------------------------------------------------------------
# bpy translation layer
# ---------------------------------------------------------------------------
def _clear_scene() -> None:
    import bpy
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        if coll.name != bpy.context.scene.collection.name and coll.users == 0:
            bpy.data.collections.remove(coll)


def build_set(layout: dict, settings: dict | None = None) -> dict:
    """Create all set geometry, materials and lighting in the active scene."""
    import bpy

    spec = scene_spec(layout)
    _clear_scene()
    mats = materials.create_materials()
    mat_node_counts = materials.verify_created_materials(mats)
    lighting.create_lighting(layout)
    for group in sorted({o["group"] for o in spec["objects"]}):
        collection = bpy.data.collections.new(f"COL_Set_{group.title()}")
        bpy.context.scene.collection.children.link(collection)
    for ob_spec in spec["objects"]:
        vs = vertices(ob_spec)
        fs = faces(ob_spec)
        mesh = bpy.data.meshes.new(f"MESH_{ob_spec['name']}")
        mesh.from_pydata(vs, [], fs)
        mesh.update(calc_edges=True)
        obj = bpy.data.objects.new(ob_spec["name"], mesh)
        obj.data.materials.append(mats[ob_spec["material"]])
        obj["detail"] = ob_spec["detail"]
        obj["set_group"] = ob_spec["group"]
        bpy.data.collections[f"COL_Set_{ob_spec['group'].title()}"].objects.link(obj)
    report = summarize(spec)
    report["material_nodes_per_material"] = mat_node_counts
    scene = bpy.context.scene
    scene["bunker_set_digest"] = spec["digest"]
    scene["bunker_set_objects"] = report["object_count"]
    scene["bunker_set_vertices"] = report["vertex_count"]
    return report


def build_scene(layout: dict, frame: int, settings: dict | None = None) -> dict:
    """Chunk-driver entry point: set + lighting + provisional set-still camera."""
    import bpy
    from mathutils import Vector

    report = build_set(layout, settings)
    view = STILL_VIEWS.get(int(frame), STILL_VIEWS[1])
    focal = anchor(layout, "source_facts.focal_px")
    cam_data = bpy.data.cameras.new(f"CAM_Set_{view['name']}")
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 36.0
    cam_data.lens = focal * 36.0 / anchor(layout, "frame.width") * view["lens_scale"]
    cam = bpy.data.objects.new(cam_data.name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = view["location"]
    cam.rotation_euler = (Vector(view["target"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    bpy.context.scene.view_settings.view_transform = "AgX"
    bpy.context.scene.view_settings.look = "AgX - Medium High Contrast"
    bpy.context.scene.render.image_settings.file_format = "PNG"
    bpy.context.scene["still_view"] = view["name"]
    report["camera"] = view
    return report


if __name__ == "__main__":  # manual digest/count probe, no render
    doc = __import__("layout_schema").load_layout()
    print(json.dumps(summarize(scene_spec(doc)), indent=2, sort_keys=True))
