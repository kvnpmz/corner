"""The kitchen corner: low-poly set pieces with procedural materials (inside Blender).

Character sits at the origin facing -y. Window wall at -x, back wall at +y.
Every visible surface is later baked; groups share one lightmap atlas each.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import shade as S

F = -0.395          # floor
T = 0.30            # table top


def _obj(name, me, mat=None, coll=None):
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    return ob


def box(name, center, size, mat, bevel=0.0, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    ob = _obj(name, me, mat)
    ob.location = center
    ob.rotation_euler = rot
    return ob


def cyl(name, center, r, depth, mat, seg=14, r2=None, rot=(0, 0, 0), cap=True):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    ob = _obj(name, me, mat)
    ob.location = center
    ob.rotation_euler = rot
    return ob


def lathe(name, center, profile, mat, seg=16):
    """profile: [(radius, z), ...] bottom to top; a closed, smooth surface of revolution."""
    me = bpy.data.meshes.new(name)
    verts, faces = [], []
    n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    ob = _obj(name, me, mat)
    ob.location = center
    return ob


def plane(name, center, size, mat, rot=(0, 0, 0), cuts=0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=cuts + 1, y_segments=cuts + 1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((size[0], size[1], 1)), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = _obj(name, me, mat)
    ob.location = center
    ob.rotation_euler = rot
    return ob


def curtain(name, x, y0, y1, z0, z1, mat, folds=5, depth=0.05, gather=0.0):
    me = bpy.data.meshes.new(name)
    nu, nv = folds * 6, 6
    verts, faces = [], []
    for j in range(nv + 1):
        z = z0 + (z1 - z0) * j / nv
        for i in range(nu + 1):
            t = i / nu
            y = y0 + (y1 - y0) * t
            g = gather * (1 - j / nv) ** 2
            y = y + (y0 - y) * g
            dx = depth * math.sin(t * folds * 2 * math.pi) * (1 + 0.5 * (1 - j / nv))
            verts.append((x + dx, y, z))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    return _obj(name, me, mat)


def mug(name, center, mat, r=0.042, h=0.095, rot_z=0.0, fill=None):
    body = lathe(name, (0, 0, 0), [(0.0, 0.0), (r * 0.92, 0.0), (r, 0.006), (r, h), (r * 0.9, h), (r * 0.88, 0.012),
                                     (0.0, 0.012)], mat, seg=18)
    me = bpy.data.meshes.new(name + "_h")
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=0.028, segments=10)
    ring = bm.verts[:]
    geom = bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
    bm.free()
    handle = bpy.data.meshes.new(name + "_handle")
    bmh = bmesh.new()
    bmesh.ops.create_cone(bmh, cap_ends=True, segments=8, radius1=0.007, radius2=0.007, depth=0.06)
    bmh.to_mesh(handle)
    bmh.free()
    hob = _obj(name + "_handle", handle, mat)
    hob.location = (r + 0.016, 0, h * 0.55)
    hob.scale = (1, 1, 1)
    hob2 = box(name + "_hb", (r + 0.008, 0, h * 0.82), (0.024, 0.012, 0.012), mat)
    hob3 = box(name + "_hb2", (r + 0.008, 0, h * 0.25), (0.024, 0.012, 0.012), mat)
    parts = [hob, hob2, hob3]
    if fill is not None:   # coffee surface a centimetre under the rim
        parts.append(cyl(name + "_coffee", (0, 0, h - 0.010), r * 0.885, 0.002, fill, seg=18))
    for o in parts:
        o.parent = body
    body.location = center
    body.rotation_euler = (0, 0, rot_z)
    return [body] + parts


def frame(name, center, w, h, mat_frame, mat_pic, depth=0.025, border=0.035):
    x, y, z = center
    parts = [
        box(name + "_t", (x, y, z + h / 2 - border / 2), (w, depth, border), mat_frame),
        box(name + "_b", (x, y, z - h / 2 + border / 2), (w, depth, border), mat_frame),
        box(name + "_l", (x - w / 2 + border / 2, y, z), (border, depth, h), mat_frame),
        box(name + "_r", (x + w / 2 - border / 2, y, z), (border, depth, h), mat_frame),
        plane(name + "_pic", (x, y + depth * 0.1, z), (w - border * 1.6, h - border * 1.6), mat_pic,
              rot=(math.pi / 2, 0, 0)),
    ]
    return parts


def build(images):
    """images: dict of bpy images for printed things. Returns {group: [objects]} and the outside card."""
    wall = S.wallpaper("wallpaper", (0.62, 0.52, 0.36), (0.55, 0.44, 0.30))
    wains = S.wood("wainscot", (0.20, 0.27, 0.20), (0.13, 0.18, 0.13), scale=2.0, planks=9.0)
    plas = S.plaster("plaster", (0.70, 0.62, 0.50))
    floor_m = S.wood("floor", (0.36, 0.22, 0.12), (0.20, 0.11, 0.06), scale=4.0, stretch=(8, 1, 1), planks=0.0)
    frame_m = S.wood("windowframe", (0.72, 0.68, 0.58), (0.60, 0.56, 0.47), scale=6.0)
    table_m = S.wood("table", (0.44, 0.28, 0.15), (0.25, 0.14, 0.07), scale=2.5, stretch=(1, 7, 1))
    cloth_m = S.checks("tablecloth", (0.62, 0.20, 0.16), (0.86, 0.80, 0.70), scale=7.0)
    chair_m = S.wood("chair", (0.30, 0.18, 0.10), (0.17, 0.09, 0.05), scale=3.0)
    curtain_m = S.plaster("curtain", (0.70, 0.62, 0.42), var=0.05, scale=3.0)
    mug_m = S.ceramic("mug", (0.62, 0.66, 0.60))
    coffee_m = S.flat("coffee", (0.05, 0.025, 0.012), rough=0.3)
    radio_m = S.wood("radio", (0.42, 0.24, 0.12), (0.26, 0.13, 0.06), scale=5.0)
    cream = S.ceramic("cream", (0.80, 0.74, 0.62), rough=0.5)
    metal = S.flat("metal", (0.45, 0.42, 0.38), rough=0.4)
    jar_ms = [S.ceramic(f"jar{i}", c) for i, c in enumerate([(0.70, 0.45, 0.20), (0.35, 0.45, 0.50), (0.78, 0.72, 0.58)])]
    book_ms = [S.flat(f"book{i}", c) for i, c in enumerate([(0.45, 0.12, 0.10), (0.18, 0.25, 0.38), (0.50, 0.42, 0.20),
                                                             (0.20, 0.32, 0.20), (0.60, 0.55, 0.45)])]
    pot_m = S.ceramic("pot", (0.62, 0.30, 0.16), rough=0.7)
    leaf_m = S.plaster("leaf", (0.18, 0.32, 0.10), var=0.15, scale=20.0)
    pic_m = S.image_mat("picture", images["picture"])
    paper_m = S.image_mat("newspaper", images["newspaper"])
    cal_m = S.image_mat("calendar", images["calendar"])
    clock_m = S.image_mat("clockface", images["clock"])
    grille_m = S.image_mat("grille", images["grille"])

    room, furn, props = [], [], []
    H = 2.7
    BY = 1.05
    WX = -1.15
    # Back wall: wallpaper above, wainscot below, a dado rail.
    room.append(box("backwall", (0.3, BY + 0.05, F + 0.9 + (H - 0.9) / 2), (3.4, 0.1, H - 0.9), wall))
    room.append(box("wainscot", (0.3, BY + 0.03, F + 0.45), (3.4, 0.08, 0.9), wains))
    room.append(box("rail", (0.3, BY - 0.02, F + 0.91), (3.4, 0.04, 0.04), frame_m))
    room.append(box("floor", (0.3, -0.8, F - 0.05), (3.4, 4.0, 0.1), floor_m))
    # Window wall with an opening.
    # The opening runs far toward the back wall so the low sun lays a paned patch on the
    # wall behind his head (start of the shot), and far enough forward, with the crossbar
    # high, that the jamb's and bar's shadows miss his face when he turns into the sun (end).
    oy0, oy1, oz0, oz1 = -1.35, 0.80, F + 0.98, F + 2.18
    room.append(box("ww_low", (WX - 0.05, (oy0 + oy1) / 2, F + (oz0 - F) / 2), (0.1, oy1 - oy0, oz0 - F), plas))
    room.append(box("ww_high", (WX - 0.05, (oy0 + oy1) / 2, oz1 + (F + H - oz1) / 2), (0.1, oy1 - oy0, F + H - oz1), plas))
    room.append(box("ww_front", (WX - 0.05, (oy0 - 2.8) / 2, F + H / 2), (0.1, oy0 + 2.8, H), plas))
    room.append(box("ww_back", (WX - 0.05, (oy1 + BY + 0.1) / 2, F + H / 2), (0.1, BY + 0.1 - oy1, H), plas))
    # Frame, sash bars and sill.
    ft = 0.05
    props_frame = [
        box("wf_l", (WX - 0.02, oy0 + ft / 2, (oz0 + oz1) / 2), (0.12, ft, oz1 - oz0), frame_m),
        box("wf_r", (WX - 0.02, oy1 - ft / 2, (oz0 + oz1) / 2), (0.12, ft, oz1 - oz0), frame_m),
        box("wf_t", (WX - 0.02, (oy0 + oy1) / 2, oz1 - ft / 2), (0.12, oy1 - oy0, ft), frame_m),
        box("wf_b", (WX - 0.02, (oy0 + oy1) / 2, oz0 + ft / 2), (0.12, oy1 - oy0, ft), frame_m),
        box("wf_mid", (WX - 0.03, (oy0 + oy1) / 2, oz0 + (oz1 - oz0) * 0.70), (0.06, oy1 - oy0, 0.035), frame_m),
        box("wf_v1", (WX - 0.03, oy0 + (oy1 - oy0) / 3, (oz0 + oz1) / 2), (0.06, 0.035, oz1 - oz0), frame_m),
        box("wf_v2", (WX - 0.03, oy0 + 2 * (oy1 - oy0) / 3, (oz0 + oz1) / 2), (0.06, 0.035, oz1 - oz0), frame_m),
        box("sill", (WX + 0.06, (oy0 + oy1) / 2, oz0 - 0.01), (0.2, oy1 - oy0 + 0.16, 0.035), frame_m),
    ]
    room.extend(props_frame)
    room.append(curtain("curtain_l", WX + 0.10, oy0 - 0.22, oy0 + 0.10, oz0 - 0.10, oz1 + 0.20, curtain_m, folds=4,
                        depth=0.035, gather=0.25))
    room.append(curtain("curtain_r", WX + 0.10, oy1 - 0.08, oy1 + 0.28, oz0 - 0.10, oz1 + 0.20, curtain_m, folds=4,
                        depth=0.035, gather=0.25))
    room.append(cyl("rod", (WX + 0.12, (oy0 + oy1) / 2, oz1 + 0.22), 0.012, oy1 - oy0 + 0.8, metal, seg=8,
                    rot=(math.pi / 2, 0, 0)))
    # Plant on the sill.
    props.append(cyl("pot", (WX + 0.07, oy1 - 0.25, oz0 + 0.055), 0.065, 0.11, pot_m, r2=0.08, seg=12))
    for i in range(9):
        a = i * 2.4
        lf = plane(f"leaf{i}", (WX + 0.07 + 0.06 * math.cos(a), oy1 - 0.25 + 0.06 * math.sin(a), oz0 + 0.17 + 0.012 * i),
                   (0.07, 0.16), leaf_m, rot=(0.9 + 0.1 * (i % 3), 0.0, a))
        props.append(lf)
    # Table with cloth, legs.
    tw, td = 1.05, 0.78
    ty = -0.50
    furn.append(box("tabletop", (0.0, ty, T - 0.02), (tw, td, 0.04), table_m, bevel=0.006))
    for sx in (-1, 1):
        for sy in (-1, 1):
            furn.append(box(f"leg{sx}{sy}", (sx * (tw / 2 - 0.05), ty + sy * (td / 2 - 0.05), (T + F) / 2),
                            (0.05, 0.05, T - F - 0.04), table_m))
    furn.append(box("runner", (0.0, ty, T + 0.002), (0.42, td + 0.12, 0.004), cloth_m))
    # Chair behind him.
    # Measured from the seated pose: trousers bottom out at z 0.009, the back of the
    # cardigan reaches y 0.11, so the seat top sits at z 0.0 and the back posts at y 0.16.
    cy, top, leg_top = -0.04, 0.0, -0.035
    furn.append(box("seat", (0.0, cy, top - 0.0175), (0.46, 0.42, 0.035), chair_m, bevel=0.005))
    for sx in (-1, 1):
        furn.append(box(f"cback{sx}", (sx * 0.20, 0.16, 0.25), (0.035, 0.035, 0.53), chair_m))
        for sy in (-1, 1):
            furn.append(box(f"cleg{sx}{sy}", (sx * 0.20, cy + sy * 0.18, (leg_top + F) / 2), (0.035, 0.035, leg_top - F),
                            chair_m))
    furn.append(box("ctop", (0.0, 0.16, 0.48), (0.46, 0.04, 0.07), chair_m, bevel=0.005))
    furn.append(box("cslat", (0.0, 0.16, 0.32), (0.40, 0.025, 0.05), chair_m))
    # Shelf with jars and books, picture, calendar, clock.
    sx0, sz = 0.85, 0.98
    furn.append(box("shelf", (sx0, BY - 0.11, sz), (0.95, 0.22, 0.03), table_m))
    for i, (dx, m, r, hh) in enumerate([(-0.33, jar_ms[0], 0.05, 0.16), (-0.20, jar_ms[1], 0.045, 0.12),
                                        (-0.08, jar_ms[2], 0.055, 0.19)]):
        props.append(cyl(f"jar{i}", (sx0 + dx, BY - 0.12, sz + 0.015 + hh / 2), r, hh, m, seg=12))
        props.append(cyl(f"lid{i}", (sx0 + dx, BY - 0.12, sz + 0.015 + hh + 0.01), r * 0.9, 0.02, metal, seg=12))
    x = sx0 + 0.05
    for i, (w, hh, tilt) in enumerate([(0.035, 0.24, 0), (0.03, 0.22, 0), (0.045, 0.26, 0), (0.028, 0.2, 0.0),
                                       (0.04, 0.23, 0.25)]):
        props.append(box(f"book{i}", (x, BY - 0.12, sz + 0.015 + hh / 2), (w, 0.17, hh), book_ms[i % 5],
                         rot=(0, tilt, 0)))
        x += w + 0.004 + (0.03 if tilt else 0)
    props.extend(frame("pic", (0.62, BY - 0.005, 0.45), 0.36, 0.28, frame_m, pic_m))
    props.append(plane("calendar", (-0.62, BY - 0.004, 0.62), (0.22, 0.32), cal_m, rot=(math.pi / 2, 0, 0)))
    props.append(cyl("clockrim", (-0.86, BY - 0.02, 1.42), 0.10, 0.04, cream, seg=20, rot=(math.pi / 2, 0, 0)))
    props.append(cyl("clockface", (-0.86, BY - 0.042, 1.42), 0.085, 0.004, clock_m, seg=20, rot=(math.pi / 2, 0, 0)))
    # Table props: mug, radio, newspaper, sugar bowl.
    # Held in the clasped hands. Tall enough that the coffee surface sits above the
    # fingertips (z 0.414), which would otherwise show inside the cup.
    props.extend(mug("mug", (0.0, -0.405, T + 0.004), mug_m, r=0.045, h=0.125, rot_z=-0.6, fill=coffee_m))
    props.append(box("radio", (0.38, -0.66, T + 0.095), (0.27, 0.14, 0.19), radio_m, bevel=0.012))
    props.append(plane("grille", (0.38, -0.732, T + 0.10), (0.2, 0.12), grille_m, rot=(math.pi / 2, 0, 0)))
    for i, dx in enumerate((-0.07, 0.07)):
        props.append(cyl(f"knob{i}", (0.38 + dx, -0.738, T + 0.03), 0.014, 0.02, cream, seg=10, rot=(math.pi / 2, 0, 0)))
    props.append(box("paper", (-0.28, -0.44, T + 0.006), (0.30, 0.40, 0.012), paper_m, rot=(0, 0, 0.22)))
    props.append(lathe("bowl", (-0.33, -0.72, T + 0.002), [(0.0, 0.0), (0.035, 0.0), (0.055, 0.03), (0.06, 0.06),
                                                           (0.052, 0.062), (0.0, 0.05)], cream, seg=14))
    return {"room": room, "furn": furn, "props": props}


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        if o.parent and o.parent not in objs:
            continue
        o.select_set(True)
    for o in objs:
        for c in o.children:
            c.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob


def lightmap_uv(ob, margin=0.004):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    # A separate layer: "UVMap" keeps the printed props' own mapping (newspaper, calendar,
    # clock) for the materials, "Lightmap" is unwrapped fresh and is the one the bake writes.
    if "UVMap" not in ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    ob.data.uv_layers["UVMap"].active_render = True
    uv = ob.data.uv_layers.get("Lightmap") or ob.data.uv_layers.new(name="Lightmap")
    ob.data.uv_layers.active = uv
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.data.uv_layers["UVMap"].active_render = True
