"""Reference-guided set construction (Blender side).

layout.py decodes one reference frame into colour-region polygons. This
module turns each polygon into a solid, extruded slab at its own depth, so the
palette regions (sky, walls, staircase faces, cover blocks, foreground boxes)
become real geometry that projects back onto the reference composition.

Everything is created inside the running Blender scene; there is no image
texture and no reference frame is ever loaded into a still path.
"""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

# Vertical plane per region class (metres on +Y, camera sits at -Y).
DEPTH = {"blue": 34.0, "cyan": 33.6, "tan": 8.5, "grey": 9.5,
         "white": 6.0, "dark": 5.0, "red": 2.5}

COLOUR = {"tan": "#C8A76A", "white": "#E8E2D2", "grey": "#77808A",
          "blue": "#2E6FA8", "cyan": "#7FD8FF", "dark": "#3A3834",
          "red": "#C0392B"}

ROUGHNESS = {"tan": 0.72, "white": 0.62, "grey": 0.7, "blue": 0.85,
             "dark": 0.65, "red": 0.55}


def camera_basis(cam, width: int, height: int):
    bpy.context.view_layer.update()
    lens = cam.data.lens
    sensor = cam.data.sensor_width
    f = lens / sensor * max(width, height)
    rot = cam.matrix_world.to_3x3()
    right, up, back = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0)), rot @ Vector((0, 0, 1))
    return cam.matrix_world.translation.copy(), right, up, back, f, width / 2.0, height / 2.0


def backproject(cam, u: float, v: float, plane: str, value: float,
                width: int, height: int) -> Vector:
    loc, right, up, back, f, cx, cy = camera_basis(cam, width, height)
    d = ((u - cx) / f) * right - ((v - cy) / f) * up - back
    if plane == "y":
        if abs(d.y) < 1e-6:
            d.y = -1e-6
        t = (value - loc.y) / d.y
    else:
        if abs(d.z) < 1e-6:
            d.z = 1e-6
        t = (value - loc.z) / d.z
    t = max(0.5, min(t, 80.0))
    return loc + d * t


def _mesh_obj(name, verts, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def slab(name, poly, cam, width, height, plane, value, material, thickness=0.6,
         expand=0.0, offset=0.0):
    """Extrude a decoded polygon into a solid at its depth.

    offset pushes the whole slab away from the camera along its plane normal, so
    a same-shape rim slab can sit just behind the colour face without the two
    coplanar surfaces z-fighting across the whole region.
    """
    if expand:
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        poly = [(cx + (x - cx) * (1.0 + expand), cy + (y - cy) * (1.0 + expand))
                for x, y in poly]
    front = [backproject(cam, x * width, y * height, plane, value, width, height)
             for x, y in poly]
    n = len(front)
    if plane == "y":
        back = [Vector((v.x, v.y + thickness, v.z)) for v in front]
        if offset:
            front = [Vector((v.x, v.y + offset, v.z)) for v in front]
            back = [Vector((v.x, v.y + offset, v.z)) for v in back]
    else:
        back = [Vector((v.x, v.y, v.z - thickness)) for v in front]
        if offset:
            front = [Vector((v.x, v.y, v.z - offset)) for v in front]
            back = [Vector((v.x, v.y, v.z - offset)) for v in back]
    faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    return _mesh_obj(name, front + back, faces, material)


def build(layout: dict, cam, width: int, height: int, materials: dict,
          min_area: float = 0.0008, thickness: float = 0.7):
    created = []
    for i, region in enumerate(layout["regions"]):
        name = region["name"]
        if name == "cobalt" or name not in COLOUR:
            continue
        if region["area"] < min_area:
            continue
        x0, y0, x1, y1 = region["bbox"]
        if name in ("blue", "cyan"):
            plane, value = "y", DEPTH["blue"]
        elif (y0 + y1) / 2.0 > 0.66:
            plane, value = "z", 0.0
        else:
            plane, value = "y", DEPTH.get(name, 8.0)
        mat = materials[name]
        rgb = region.get("rgb")
        if rgb:
            mat = _region_material("%s_%02d" % (name, i), rgb, ROUGHNESS.get(name, 0.7))
        # A thin recessed dark rim gives the low-poly edges their contact line.
        rim_mat = materials.get("rim")
        if rim_mat is not None:
            rim = slab("%s_%02d_rim" % (name, i), region["poly"], cam, width, height,
                       plane, value, rim_mat, thickness, expand=0.004, offset=0.05)
            created.append((rim, region))
        obj = slab("%s_%02d" % (name, i), region["poly"], cam, width, height,
                   plane, value, mat, thickness)
        created.append((obj, region))

    # Cyan wireframe over the sky region, only where the decode actually saw
    # grid lines (frames whose sky is a plain gradient have no cyan region).
    sky = next((r for r in layout["regions"] if r["name"] == "blue"), None)
    has_cyan = any(r["name"] == "cyan" for r in layout["regions"])
    if sky and has_cyan:
        _grid(cam, width, height, sky["bbox"], materials["cyan"])
    return created


def grain(mat, scale: float = 12.0, lo: float = 0.45, hi: float = 1.35):
    """Break a flat palette colour with a fine procedural grain.

    The reference's drawn layer is dense on every surface (worn concrete, stair
    treads, dirt). A uniform colour only yields border edges, so each wall
    material gets a noise-driven two-tone ramp, ~0.25 m features on the real set.
    """
    if mat is None or not mat.use_nodes:
        return mat
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat
    base = tuple(bsdf.inputs["Base Color"].default_value)[:3]
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 8.0
    tex.inputs["Roughness"].default_value = 0.6
    coords = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(coords.outputs["Object"], tex.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[0].color = (base[0] * lo, base[1] * lo, base[2] * lo, 1.0)
    ramp.color_ramp.elements[1].color = (min(1.0, base[0] * hi), min(1.0, base[1] * hi),
                                         min(1.0, base[2] * hi), 1.0)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _region_material(name, rgb, roughness):
    key = "rgb_%02x%02x%02x" % tuple(rgb)
    mat = bpy.data.materials.get(key)
    if mat is None:
        import common
        mat = common.material(key, "#%02x%02x%02x" % tuple(rgb), roughness)
        grain(mat)
    return mat


def _grid(cam, width: int, height: int, bbox, mat, step: float = 2.6):
    x0, y0, x1, y1 = bbox
    cols = 26
    rows = 16
    for i in range(cols + 1):
        u = x0 + (x1 - x0) * i / cols
        p0 = backproject(cam, u * width, y0 * height, "y", DEPTH["cyan"], width, height)
        p1 = backproject(cam, u * width, y1 * height, "y", DEPTH["cyan"], width, height)
        _line("grid_v%d" % i, p0, p1, mat, 0.03)
    for j in range(rows + 1):
        v = y0 + (y1 - y0) * j / rows
        p0 = backproject(cam, x0 * width, v * height, "y", DEPTH["cyan"], width, height)
        p1 = backproject(cam, x1 * width, v * height, "y", DEPTH["cyan"], width, height)
        _line("grid_h%d" % j, p0, p1, mat, 0.03)


def _line(name, a: Vector, b: Vector, mat, radius: float):
    mid = (a + b) / 2.0
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=d.length,
                                        location=mid, vertices=6)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    return obj
