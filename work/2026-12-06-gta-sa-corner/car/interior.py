"""interior.py - the wedge coupe's glass and cabin, after the door cut.

    blender -b -P car/interior.py -- car/car_body_cut.glb car/car_door_w_cut.glb car/

Writes car/car_body.glb and car/car_door_w.glb.  glTF metres throughout (x across, y up, z along,
the nose at +z).  Every placement is measured, not guessed:
  * glass = the faces coloured (0.02, 0.03, 0.04) above y 0.90 (car/probe_colours.py; painted loud
    and rendered in scratch/swap/probe_sheet.png: windscreen, rear and side glass) -> material
    `carglass`, made see-through in edit.tsx.
  * the lining: faces coloured (0.0, 0.0, 0.01) above y 0.92 inside |x| < 0.83 - an opaque black
    skin behind every window (raea reported both seated men "behind something" through clear
    glass).  Removed; the headliner below replaces it under the roof.
  * the deck: evidence/cabin_rays.txt crosses horizontal surfaces at y 0.80/0.87/0.90 over the
    seats - a lid on the lower tub at chest height.  Removed for z < +0.50 (over the seats);
    ahead of that it stays as the dashboard top.
  * seats: behind the seated men's measured backs (car-local, blocking f1000: back z -0.19 at the
    hips, -0.43 at the shoulders) and heads (back of head z -0.35, crown y 1.19), roof 1.219.
  * door cards: the flanks' inner skin facing the cabin, painted charcoal (door_cards()).
  * wheel: LHD, the driver's seat x +0.42, in front of his chest.
"""
import sys, math
import bpy, bmesh
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
BODY, DOOR, OUT = a[0], a[1], a[2].rstrip("/")
GLASS = (0.02, 0.03, 0.04)
LINING = (0.0, 0.0, 0.01)   # the glasshouse's inner lining: x -0.79..0.81, y 0.94..1.23 (probe_colours)

def B(x, y, z):
    return Vector((x, -z, y))

def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=BODY)
body = bpy.data.objects["car_body"]
GL = mat("carglass", (0.55, 0.62, 0.66), 0.2)
INT = mat("car_interior", (0.035, 0.035, 0.04))      # charcoal, linear
SEAT = mat("car_seat", (0.05, 0.05, 0.055))
HEAD = mat("car_headliner", (0.30, 0.30, 0.29))

def drop_lining(ob):
    """faces matching LINING (read through the same mesh colour API as glass_to_material - the
    bmesh layer returns differently-encoded bytes and matched nothing) above y 0.92."""
    me = ob.data; ca = me.color_attributes[0]; mw = ob.matrix_world
    idx = set()
    for p in me.polygons:
        c = mw @ p.center
        if c.z <= 0.92 or (ob.name == "car_body" and abs(c.x) >= 0.83):
            continue
        col = tuple(round(sum(ca.data[li].color[i] for li in p.loop_indices) / p.loop_total, 2) for i in range(3))
        if col == LINING:
            idx.add(p.index)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in idx], context="FACES")
    bm.to_mesh(me); bm.free()
    return len(idx)

DOOR_CARD = (0.045, 0.045, 0.05, 1.0)   # linear; the target's dark trim

def door_cards(ob, leaf=False):
    """the inner skin of the flanks, facing into the cabin, painted charcoal (it was body teal and
    read as a bright wall through the glass).  Body: |x| 0.80..0.90, normal toward the centreline,
    y 0.25..1.0, over the cabin z -1.1..+0.6.  Leaf: its inward (+x, toward the car) faces."""
    me = ob.data; ca = me.color_attributes[0]; mw = ob.matrix_world; R = mw.to_3x3()
    n = 0
    for p in me.polygons:
        c = mw @ p.center; x, y, z = c.x, c.z, -c.y
        nr = (R @ p.normal).normalized()
        if leaf:
            hit = nr.x > 0.5 and y < 0.95
        else:
            hit = (0.80 <= abs(x) <= 0.90 and nr.x * (1 if x > 0 else -1) < -0.5
                   and 0.25 <= y <= 1.0 and -1.1 <= z <= 0.6)
        if hit:
            for li in p.loop_indices:
                ca.data[li].color = DOOR_CARD
            n += 1
    return n

def glass_to_material(ob):
    me = ob.data
    ca = me.color_attributes[0]
    if GL.name not in [m.name for m in me.materials]:
        me.materials.append(GL)
    gi = [m.name for m in me.materials].index(GL.name)
    mw = ob.matrix_world
    n = 0
    for p in me.polygons:
        col = tuple(round(sum(ca.data[li].color[i] for li in p.loop_indices) / p.loop_total, 2) for i in range(3))
        if col == GLASS and (mw @ p.center).z > 0.88:
            p.material_index = gi
            for li in p.loop_indices:          # white: raea multiplies vertex colour into the
                ca.data[li].color = (1, 1, 1, 1)  # material, and near-black glass stayed black
            n += 1
    return n

print("body lining faces removed", drop_lining(body))
print("body glass faces", glass_to_material(body))
print("body door-card faces", door_cards(body))

# the deck over the seats
bm = bmesh.new(); bm.from_mesh(body.data); mw = body.matrix_world
kill = []
for f in bm.faces:
    c = mw @ f.calc_center_median(); x, y, z = c.x, c.z, -c.y
    nrm = (mw.to_3x3() @ f.normal).normalized()
    if abs(x) < 0.83 and 0.78 <= y <= 0.92 and -1.05 <= z < 0.50 and abs(nrm.z) > 0.7:
        kill.append(f)
print("deck faces removed", len(kill))
bmesh.ops.delete(bm, geom=kill, context="FACES")
bm.to_mesh(body.data); bm.free()

def box(name, x0, x1, y0, y1, z0, z1, m, rot_x=0.0, pivot=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    o = bpy.context.active_object; o.name = name
    o.scale = (x1 - x0, z1 - z0, y1 - y0)                        # blender (x, -z, y) extents
    o.location = B((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if rot_x:
        pv = B(*pivot)
        R = Matrix.Translation(pv) @ Matrix.Rotation(math.radians(rot_x), 4, "X") @ Matrix.Translation(-pv)
        o.data.transform(R)
    o.data.materials.append(m)
    o.parent = body.parent
    return o

parts = []
# dashboard and its cowl, across the cabin ahead of the knees
parts.append(box("car_dash", -0.80, 0.80, 0.60, 0.82, 0.38, 0.62, INT))
# steering wheel (LHD: the driver at +x), a ring facing him
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.018, major_segments=16, minor_segments=4,
                                 location=B(0.42, 0.78, 0.33))
w = bpy.context.active_object; w.name = "car_wheel"
w.rotation_euler = (math.radians(90 - 62), 0, 0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
w.data.materials.append(INT); w.parent = body.parent; parts.append(w)
for sx, nm in ((-0.42, "p"), (0.42, "d")):
    parts.append(box("car_seat_cush_" + nm, sx - 0.23, sx + 0.23, 0.254, 0.31, -0.30, 0.22, SEAT))
    # the back: a slab just behind his back, reclined 26 deg about its foot
    parts.append(box("car_seat_back_" + nm, sx - 0.24, sx + 0.24, 0.30, 0.98, -0.30, -0.22, SEAT,
                     rot_x=-26.0, pivot=(sx, 0.30, -0.26)))   # -: leans BACK (+26 tipped it over his chest)
    parts.append(box("car_headrest_" + nm, sx - 0.13, sx + 0.13, 1.00, 1.17, -0.50, -0.41, SEAT))
# headliner under the roof over the cabin (the roof is one-sided; from inside it showed sky)
parts.append(box("car_headliner", -0.72, 0.72, 1.195, 1.21, -0.95, 0.12, HEAD))

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + "/car_body.glb", export_format="GLB", use_selection=True,
                          export_vertex_color="ACTIVE", export_apply=True)

# the door leaf: its side glass too
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=DOOR)
leaf = [o for o in bpy.data.objects if o.type == "MESH"][0]
GL = mat("carglass", (0.55, 0.62, 0.66), 0.2)
print("door lining faces removed", drop_lining(leaf))
print("door glass faces", glass_to_material(leaf))
print("door door-card faces", door_cards(leaf, leaf=True))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=OUT + "/car_door_w.glb", export_format="GLB", use_selection=True,
                          export_vertex_color="ACTIVE", export_apply=True)
