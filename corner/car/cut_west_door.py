"""cut_west_door.py - the passenger (kerb-side, local -x) door of the wedge coupe, by script.

    blender -b -P car/cut_west_door.py -- car/wedge_source.glb car/

Writes car/car_body_cut.glb (the car, aperture cut, jamb, hinge barrel) and car/car_door_w_cut.glb (the
leaf alone, its ORIGIN ON THE HINGE LINE so the engine swings it with one Y rotation).

All numbers are glTF metres (x across, y up, z along; the wedge's FRONT IS +z, verified by render
in scratch/swap/ends_sheet.png).  Outline read off the gridded west elevation
scratch/swap/side_grid_zoom.png: rear edge z -0.47 (B-pillar; -0.50 cut into the louvres, scratch/swap/door_zoom.png), hinge/front edge z +0.40, sill
y 0.40, roof rail y 1.15 to z +0.05 then down the A-pillar to y 1.047 at z +0.40.  Wall layers
measured by car/probe_flank.py: outer skin x -0.93..-0.944, inner -0.865, glass -0.755, interior
trim -0.593 -> everything outboard of x -0.70 inside the outline is the leaf.
"""
import sys, math
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1].rstrip("/")

Z_REAR, Z_HINGE, Y_SILL, Y_RAIL, Z_RAIL_END, Y_HINGE_TOP = -0.47, 0.40, 0.40, 1.15, 0.05, 1.047
X_LEAF = -0.70
JAMB = 0.07
HINGE_X = -0.955

def B(x, y, z):
    return Vector((x, -z, y))

def top(z):
    if z <= Z_RAIL_END:
        return Y_RAIL
    return Y_RAIL + (Y_HINGE_TOP - Y_RAIL) * (z - Z_RAIL_END) / (Z_HINGE - Z_RAIL_END)

def inside(c, pad=1e-4):
    x, y, z = c.x, c.z, -c.y
    return (x < X_LEAF and Z_REAR - pad <= z <= Z_HINGE + pad and y >= Y_SILL - pad
            and y <= top(z) + pad)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
body = bpy.data.objects["car_body"]
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bm = bmesh.new(); bm.from_mesh(body.data)
def flank_geom():
    fs = [f for f in bm.faces if f.calc_center_median().x < X_LEAF + 0.05]
    es = list({e for f in fs for e in f.edges}); vs = list({v for f in fs for v in f.verts})
    return fs + es + vs
dz, dy = Z_HINGE - Z_RAIL_END, Y_HINGE_TOP - Y_RAIL
slant_n = Vector((0.0, -(-dy), dz)).normalized()
cuts = [(B(0, 0, Z_REAR), Vector((0, -1, 0))), (B(0, 0, Z_HINGE), Vector((0, -1, 0))),
        (B(0, Y_SILL, 0), Vector((0, 0, 1))), (B(0, Y_RAIL, 0), Vector((0, 0, 1))),
        (B(0, Y_RAIL, Z_RAIL_END), Vector((0, dz, dy)).normalized())]
for co, no in cuts:
    bmesh.ops.bisect_plane(bm, geom=flank_geom(), plane_co=co, plane_no=no, dist=1e-5)
leaf_faces = [f for f in bm.faces if inside(f.calc_center_median())]
print("leaf faces", len(leaf_faces))
for f in bm.faces: f.select_set(False)
for f in leaf_faces: f.select_set(True)
bm.to_mesh(body.data); bm.free()

bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="SELECTED")
bpy.ops.object.mode_set(mode="OBJECT")
leaf = [o for o in bpy.context.selected_objects if o != body][0]
leaf.name = "car_door_w"

mod = leaf.modifiers.new("edge", "SOLIDIFY"); mod.thickness = 0.018; mod.offset = 1.0
mod.use_rim = True
bpy.context.view_layer.objects.active = leaf
bpy.ops.object.modifier_apply(modifier="edge")

bm = bmesh.new(); bm.from_mesh(body.data)
bnd = [e for e in bm.edges if e.is_boundary and all(
    v.co.x < X_LEAF + 0.02 and Z_REAR - 0.01 <= -v.co.y <= Z_HINGE + 0.01
    and Y_SILL - 0.01 <= v.co.z <= Y_RAIL + 0.01 for v in e.verts)]
print("aperture boundary edges", len(bnd))
ret = bmesh.ops.extrude_edge_only(bm, edges=bnd)
nv = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
bmesh.ops.translate(bm, verts=nv, vec=Vector((JAMB, 0, 0)))
bm.to_mesh(body.data); bm.free()

for i, yk in enumerate((0.55, 0.88)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.014, depth=0.07,
                                        location=B(HINGE_X + 0.004, yk, Z_HINGE + 0.008))
    hb = bpy.context.active_object; hb.name = "car_hinge_w%d" % i
    hb.data.materials.append(bpy.data.materials.get("car_hinge_mat"))
    hb.parent = body.parent

bpy.context.scene.cursor.location = B(HINGE_X, 0.0, Z_HINGE)
bpy.ops.object.select_all(action="DESELECT"); leaf.select_set(True)
bpy.context.view_layer.objects.active = leaf
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
print("leaf origin (glTF)", (leaf.location.x, leaf.location.z, -leaf.location.y))

def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_vertex_color="ACTIVE", export_apply=True)
others = [o for o in bpy.data.objects if o is not leaf]
export(OUT + "/car_body_cut.glb", others)
leaf.parent = None; loc = leaf.location.copy(); leaf.location = (0, 0, 0)
export(OUT + "/car_door_w_cut.glb", [leaf])
print("hinge in car frame (glTF x,y,z)", (loc.x, loc.z, -loc.y))
