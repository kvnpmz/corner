"""Night diner booth, rain outside: built for the fragtoons / proudly.jobless look.

blender -b -P build_diner.py -- [--save X.blend] [--frame F] [--spp N] [--pct P]
                                [--out PATH] [--cam close|main]
Renders linear EXR (post grade happens in post.py).
"""
import sys
import os
import math
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector, Quaternion, Matrix, Euler  # noqa: E402
import lib_ps2 as L  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--save", default="")
ap.add_argument("--frame", type=int, default=0)
ap.add_argument("--spp", type=int, default=64)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--out", default="")
ap.add_argument("--cam", default="main")
ap.add_argument("--anim", action="store_true", help="render the whole range")
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--end", type=int, default=150)
ap.add_argument("--border", default="", help="x0,y0,x1,y1 in 0..1, y from top: render only that region")
ap.add_argument("--lens", type=float, default=28.0)
ap.add_argument("--pull", type=float, default=0.22, help="move both camera keys back along the view (m)")
A = ap.parse_args(argv)

W = "/workspace/test/opus55_style/work"
PH = "/workspace/test/opus55_style/assets/ph"
LO = f"{W}/tex_lo"
FPS, NF = 30, 150

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.render.engine = "CYCLES"
sc.cycles.shading_system = False
sc.frame_start, sc.frame_end = 1, NF

# ------------------------------------------------------------------ materials
M = {}
M["floor"] = L.photo_mat("floor", "checkered_pavement_tiles", tile_m=1.8, px=128, rough=0.32,
                         spec=0.5, tint=(1.0, 0.96, 0.9), sat=0.6, coord="Object")
M["vinyl"] = L.photo_mat("vinyl", "leather_red_02", tile_m=0.7, px=48, rough=0.42, spec=0.6,
                         tint=(1.0, 0.85, 0.85), sat=1.0, normal="leather_red_02", normal_strength=0.5,
                         contrast=1.6)
M["vinyl_dark"] = L.photo_mat("vinyl_dark", "leather_red_03", tile_m=0.7, px=48, rough=0.5,
                              tint=(0.55, 0.35, 0.32))
# wood-grain top: the refs carry readable photo texture on every surface
M["table"] = L.photo_mat("table", "dark_wood", tile_m=0.9, px=64, rough=0.34, spec=0.5,
                         tint=(0.95, 0.86, 0.78), sat=0.75, contrast=1.15)
M["wood"] = L.photo_mat("wood", "wood_table_worn", tile_m=1.2, px=96, rough=0.38, spec=0.5,
                        tint=(1.0, 0.92, 0.85))
M["chrome"] = L.flat_mat("chrome", (0.8, 0.8, 0.82), rough=0.18, metal=1.0)
M["alu"] = L.photo_mat("alu", "metal_plate", tile_m=0.8, px=32, rough=0.4, tint=(0.75, 0.78, 0.8), sat=0.0)
M["tiles"] = L.photo_mat("tiles", "long_white_tiles", tile_m=0.9, px=96, rough=0.3, spec=0.5,
                         tint=(0.95, 0.88, 0.76))
M["wainscot"] = L.photo_mat("wainscot", "wood_plank_wall", tile_m=1.4, px=96, rough=0.5,
                            tint=(1.0, 0.85, 0.7))
M["plaster"] = L.photo_mat("plaster", "yellow_plaster", tile_m=2.0, px=96, rough=0.8,
                           tint=(1.0, 0.93, 0.78), sat=0.8)
M["ceiling"] = L.photo_mat("ceiling", "ceiling_interior", tile_m=1.6, px=64, rough=0.9,
                           tint=(0.9, 0.86, 0.8))
M["counter"] = L.photo_mat("counter", "kitchen_wood", tile_m=1.0, px=64, rough=0.45)
M["sidewalk"] = L.photo_mat("sidewalk", "concrete_pavement", tile_m=2.0, px=96, rough=0.22,
                            spec=0.6, tint=(0.8, 0.82, 0.85))
M["asphalt"] = L.photo_mat("asphalt", "asphalt_02", tile_m=3.0, px=96, rough=0.12, spec=0.7,
                           tint=(0.55, 0.56, 0.58))
M["brick"] = L.photo_mat("brick", "brick_wall_02", tile_m=2.2, px=96, rough=0.8, tint=(0.8, 0.7, 0.65))
M["black"] = L.flat_mat("black", (0.02, 0.02, 0.02), rough=0.6)
M["brickwall"] = L.photo_mat("brickwall", "red_brick_plaster_patch_02", tile_m=1.4, px=128, rough=0.85,
                             tint=(0.95, 0.86, 0.80), sat=0.8)


def tex_mat(name, path, rough=0.5, spec=0.4, emission=0.0, uv=True, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = bpy.data.images.load(path, check_existing=True)
    it.interpolation = "Closest"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(it.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if emission:
        nt.links.new(mix.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


# ------------------------------------------------------------------ interior
X0 = -0.62           # inner face of the window wall
L.box("floor", (5.4, 7.0, 0.1), (X0 + 2.7, 0, -0.05), M["floor"])
L.box("ceiling", (5.4, 7.0, 0.1), (X0 + 2.7, 0, 2.80), M["ceiling"])
L.box("wall_low", (0.12, 7.0, 0.84), (X0 - 0.06, 0, 0.42), M["tiles"])
L.box("wall_high", (0.12, 7.0, 0.50), (X0 - 0.06, 0, 2.55), M["plaster"])
L.box("sill", (0.16, 7.0, 0.04), (X0 + 0.02, 0, 0.86), M["alu"], bevel=0.008)
L.box("head", (0.10, 7.0, 0.06), (X0 - 0.02, 0, 2.27), M["alu"])
for i, y in enumerate((-2.2, -0.95, 1.12, 2.4)):
    L.box(f"mullion{i}", (0.10, 0.06, 1.42), (X0 - 0.02, y, 1.57), M["alu"], bevel=0.006)
L.box("transom", (0.08, 7.0, 0.04), (X0 - 0.02, 0, 1.98), M["alu"])

# glass: mostly transparent, faint reflection, a little grime
glass = bpy.data.materials.new("glass")
glass.use_nodes = True
nt = glass.node_tree
nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial")
mx = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
gl = nt.nodes.new("ShaderNodeBsdfGlossy")
gl.inputs["Roughness"].default_value = 0.06
fr = nt.nodes.new("ShaderNodeFresnel")
fr.inputs[0].default_value = 1.5
mul = nt.nodes.new("ShaderNodeMath")
mul.operation = "MULTIPLY"
mul.inputs[1].default_value = 0.45
nt.links.new(fr.outputs[0], mul.inputs[0])
nt.links.new(mul.outputs[0], mx.inputs[0])
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(gl.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], o.inputs[0])
g = L.plane("glass", 7.0, 1.42, (X0 - 0.03, 0, 1.57), rot=(math.radians(90), 0, math.radians(90)), mat=glass)
g.visible_shadow = False

# back wall behind Marv's booth + wainscot + decor
YB = 1.16
L.box("backwall", (5.4, 0.1, 2.8), (X0 + 2.7, YB + 0.05, 1.4), M["brickwall"])
L.box("wainscot", (5.4, 0.03, 1.02), (X0 + 2.7, YB - 0.015, 0.51), M["wainscot"])
L.box("rail", (5.4, 0.05, 0.04), (X0 + 2.7, YB - 0.025, 1.03), M["counter"], bevel=0.008)
menu = tex_mat("menu", f"{LO}/menu_board_96x64.png", rough=0.8)
mb = L.plane("menu_board", 0.66, 0.44, (0.05, YB - 0.012, 1.78), rot=(math.radians(90), 0, 0), mat=menu)
L.box("menu_frame", (0.70, 0.02, 0.48), (0.05, YB - 0.0, 1.78), M["counter"], bevel=0.005)
prt = tex_mat("print", f"{LO}/print_sunset_48x64.png", rough=0.6)
p = L.plane("print", 0.24, 0.32, (0.78, YB - 0.012, 1.62), rot=(math.radians(90), 0, 0), mat=prt)
L.box("print_frame", (0.29, 0.02, 0.37), (0.78, YB, 1.62), M["black"], bevel=0.004)

L.import_gltf(f"{PH}/wall_clock/wall_clock_1k.gltf", loc=(-0.38, YB - 0.03, 1.74), rot_z=math.radians(180),
              scale=0.75, decimate=800, px_max=64, parent_name="clock")

# booths: channel-tufted backs
def booth(yc, facing):
    s = 1 if facing < 0 else -1        # facing -Y => back toward +Y
    L.box(f"seat_base{yc}", (1.10, 0.50, 0.32), (-0.07, yc + s * 0.03, 0.16), M["vinyl_dark"])
    L.box(f"seat{yc}", (1.12, 0.56, 0.12), (-0.07, yc, 0.39), M["vinyl"], bevel=0.035, segs=3)
    yb = yc + s * 0.34
    L.box(f"back_base{yc}", (1.12, 0.10, 0.80), (-0.07, yb + s * 0.03, 0.75), M["vinyl_dark"])
    for k in range(5):
        x = -0.07 - 0.448 + k * 0.224
        L.box(f"tuft{yc}_{k}", (0.214, 0.12, 0.70), (x, yb, 0.82), M["vinyl"], bevel=0.05, segs=3)
    L.box(f"cap{yc}", (1.14, 0.16, 0.05), (-0.07, yb + s * 0.02, 1.19), M["chrome"], bevel=0.02, segs=2)


booth(0.675, -1)
booth(-0.675, +1)
for ob in bpy.data.objects:   # the near booth's back is a wild wall: lights see it, camera doesn't
    if ob.name.startswith(("tuft-0.675", "cap-0.675", "back_base-0.675")):
        ob.visible_camera = False

# table
L.box("tabletop", (1.10, 0.74, 0.034), (-0.07, 0, 0.757), M["table"], bevel=0.006)
L.box("tableband", (1.112, 0.752, 0.026), (-0.07, 0, 0.745), M["chrome"], bevel=0.004)
L.cylinder("pedestal", 0.035, 0.72, (0.0, 0, 0.37), M["chrome"], verts=12)
L.cylinder("foot", 0.22, 0.025, (0.0, 0, 0.0125), M["chrome"], verts=20)

# counter and stools in the far aisle (depth cue)
L.box("counter", (0.6, 4.0, 1.05), (X0 + 3.4, -0.6, 0.525), M["counter"])
L.box("countertop", (0.7, 4.1, 0.05), (X0 + 3.35, -0.6, 1.07), M["wood"], bevel=0.01)
for i, y in enumerate((-1.4, -0.6, 0.2)):
    L.import_gltf(f"{PH}/bar_chair_round_01/bar_chair_round_01_1k.gltf", loc=(X0 + 2.85, y, 0),
                  decimate=1500, px_max=64, parent_name=f"stool{i}")

# ------------------------------------------------------------------ table props
def mug(name, loc, rot=0.0):
    band = tex_mat("mug_" + name, f"{LO}/mug_band_64x32.png", rough=0.25, spec=0.6)
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    r, h, t = 0.041, 0.092, 0.006
    seg = 16
    uv = bm.loops.layers.uv.new("UVMap")
    rings = [(r, 0.0), (r, h), (r - t, h), (r - t, 0.012)]
    vs = []
    for (rr, zz) in rings:
        ring = [bm.verts.new((rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg), zz))
                for i in range(seg)]
        vs.append(ring)
    for a in range(len(vs) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            f = bm.faces.new((vs[a][i], vs[a][j], vs[a + 1][j], vs[a + 1][i]))
            for l, (u, v) in zip(f.loops, ((i / seg, a / 3), ((i + 1) / seg, a / 3),
                                         ((i + 1) / seg, (a + 1) / 3), (i / seg, (a + 1) / 3))):
                l[uv].uv = (u, v)
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for pgn in me.polygons:
        pgn.use_smooth = True
    ob = L.link(bpy.data.objects.new(name, me))
    me.materials.append(band)
    ob.location = loc
    ob.rotation_euler = (0, 0, rot)
    # handle
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0065, major_segments=12,
                                     minor_segments=6, location=(0, 0, 0))
    hd = bpy.context.object
    hd.name = name + "_handle"
    hd.rotation_euler = (math.radians(90), 0, 0)
    hd.location = (r + 0.012, 0, 0.048)
    hd.parent = ob
    hd.data.materials.append(band)
    # coffee
    cf = L.cylinder(name + "_coffee", r - t - 0.001, 0.002, (0, 0, 0.072),
                    L.flat_mat("coffee", (0.05, 0.025, 0.012), rough=0.12, spec=0.6), verts=16)
    cf.parent = ob
    return ob


TABLE_Z = 0.774
MUG = Vector((-0.17, 0.27, TABLE_Z))
mug("mug", MUG, rot=math.radians(-35))
# plate + pie slice
plate = L.cylinder("plate", 0.105, 0.014, (0.13, 0.12, TABLE_Z + 0.007),
                   L.photo_mat("china", f"{LO}/plate_64.png", tile_m=1.0, px=64, rough=0.22, spec=0.6,
                               coord="Generated"), verts=20, r2=0.085)
# fork on a paper napkin, creamer
L.box("napkin_flat", (0.11, 0.16, 0.003), (0.31, 0.10, TABLE_Z + 0.0015), L.flat_mat("napkin_w", (0.74, 0.72, 0.68), rough=0.9))
L.box("fork", (0.012, 0.15, 0.004), (0.31, 0.09, TABLE_Z + 0.005), M["chrome"])
L.box("knife", (0.012, 0.17, 0.004), (0.335, 0.09, TABLE_Z + 0.005), M["chrome"])
L.import_gltf(f"{PH}/jug_01/jug_01_1k.gltf", loc=(-0.40, -0.02, TABLE_Z), rot_z=math.radians(120), scale=0.42,
              decimate=600, px_max=32, parent_name="creamer")
import bmesh  # noqa: E402


def pie_slice(name, loc, rot, R=0.10, H=0.045, ang=44.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    n = 6
    a = math.radians(ang)
    arc = [(R * math.cos(-a / 2 + a * i / n), R * math.sin(-a / 2 + a * i / n)) for i in range(n + 1)]
    pts = [(0.0, 0.0)] + arc
    bot = [bm.verts.new((x, y, 0)) for x, y in pts]
    top = [bm.verts.new((x, y, H)) for x, y in pts]
    ft = bm.faces.new(top)
    for l in ft.loops:
        l[uv].uv = (l.vert.co.x / (2 * R) + 0.5, l.vert.co.y / (2 * R) + 0.5)
    fb = bm.faces.new(list(reversed(bot)))
    for l in fb.loops:
        l[uv].uv = (0.5, 0.1)
    m = len(pts)
    side_faces = []
    for i in range(m):
        j = (i + 1) % m
        f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
        u0, u1 = i / m * 3, (i + 1) / m * 3
        for l, (u, v) in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))):
            l[uv].uv = (u, v)
        side_faces.append(f)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = L.link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (0, 0, rot)
    me.materials.append(tex_mat(name + "_top", f"{LO}/pie_top_32.png", rough=0.35, spec=0.5))
    me.materials.append(tex_mat(name + "_side", f"{LO}/pie_side_32x16.png", rough=0.5))
    for k, pg in enumerate(me.polygons):
        pg.material_index = 0 if k == 0 else 1
    return ob


pie = pie_slice("pie", (0.12, 0.12, TABLE_Z + 0.016), math.radians(205))
# box-projected UVs for the pie via generated coords is fine at this size

# tabletop jukebox selector against the window (warm glowing card window)
jb = L.box("jukebox", (0.13, 0.22, 0.20), (-0.55, 0.20, TABLE_Z + 0.10), M["chrome"], bevel=0.02, segs=2)
jcard = tex_mat("jukecard", f"{LO}/jukebox_card_48x32.png", rough=0.4, emission=1.6, tint=(1.0, 0.9, 0.75))
jc = L.plane("jukebox_card", 0.17, 0.11, (-0.484, 0.20, TABLE_Z + 0.135), rot=(math.radians(90), math.radians(-12), math.radians(90)), mat=jcard)
L.box("jukebox_top", (0.14, 0.23, 0.03), (-0.55, 0.20, TABLE_Z + 0.205), L.flat_mat("juke_red", (0.5, 0.03, 0.03), rough=0.3, spec=0.6), bevel=0.012, segs=2)

# condiments at the window end
L.box("napkins", (0.075, 0.12, 0.13), (-0.53, -0.08, TABLE_Z + 0.065), M["chrome"], bevel=0.01)
L.box("napkin_paper", (0.06, 0.125, 0.04), (-0.53, -0.08, TABLE_Z + 0.135),
      L.flat_mat("paper", (0.9, 0.88, 0.84), rough=0.9))
ket = L.flat_mat("ketchup", (0.55, 0.02, 0.02), rough=0.25, spec=0.6)
mus = L.flat_mat("mustard", (0.85, 0.6, 0.05), rough=0.25, spec=0.6)
for name, mat, y in (("ketchup", ket, -0.20), ("mustard", mus, -0.27)):
    b = L.cylinder(name, 0.026, 0.15, (-0.53, y, TABLE_Z + 0.075), mat, verts=10)
    c = L.cylinder(name + "_cap", 0.022, 0.03, (-0.53, y, TABLE_Z + 0.165), mat, verts=8, r2=0.006)
for name, y in (("salt", 0.02), ("pepper", 0.065)):
    L.cylinder(name, 0.016, 0.07, (-0.54, y, TABLE_Z + 0.035),
               L.flat_mat(name + "_g", (0.75, 0.75, 0.72) if name == "salt" else (0.25, 0.22, 0.2),
                          rough=0.2, spec=0.7), verts=10)
    L.cylinder(name + "_top", 0.017, 0.018, (-0.54, y, TABLE_Z + 0.079), M["chrome"], verts=10)

# ------------------------------------------------------------------ pendant lamp
lamp_root, lamp_objs = L.import_gltf(f"{PH}/hanging_industrial_lamp/hanging_industrial_lamp_1k.gltf",
                                     loc=(-0.06, 0.02, 2.62), scale=0.75,   # smaller, higher: less of the frame
                                     decimate=2500, px_max=64, parent_name="pendant")
BULB = Vector((-0.06, 0.02, 1.65))

# ------------------------------------------------------------------ exterior
XS = X0 - 0.12
L.box("sidewalk", (3.0, 90, 0.2), (XS - 1.5, 35, -0.15), M["sidewalk"])
L.box("curb", (0.2, 90, 0.25), (XS - 3.0, 35, -0.175), M["sidewalk"])
L.box("street", (9.0, 90, 0.2), (XS - 7.6, 35, -0.32), M["asphalt"])
L.box("far_walk", (2.5, 90, 0.2), (XS - 13.3, 35, -0.2), M["sidewalk"])
bw = L.box("far_building", (0.4, 90, 14), (XS - 14.8, 35, 6.8), M["brick"])
L.box("near_building", (0.4, 80, 9), (XS - 0.02, 48, 4.3), M["brick"])
win = tex_mat("windows", f"{LO}/windows_64x96.png", rough=0.3, emission=0.9)
for k, yy in enumerate((0.5, 9.0, 17.5, 26.0, 34.5, 43.0, 51.5, 60.0)):
    wp = L.plane(f"far_windows{k}", 8.0, 12.0, (XS - 14.55, yy, 6.5), rot=(math.radians(90), 0, math.radians(90)), mat=win)
L.import_gltf(f"{PH}/street_lamp_01/street_lamp_01_1k.gltf", loc=(XS - 2.6, 2.2, -0.05),
              rot_z=math.radians(90), decimate=3000, px_max=64, parent_name="streetlamp")
for k, yy in enumerate((11.0, 20.0, 29.0, 38.0)):
    L.import_gltf(f"{PH}/street_lamp_01/street_lamp_01_1k.gltf", loc=(XS - 2.6, 2.2 + yy, -0.05),
                  rot_z=math.radians(90), decimate=1500, px_max=32, parent_name=f"streetlamp{k}")
    ld = bpy.data.lights.new(f"street{k}", "SPOT")
    ld.energy = 900.0
    ld.color = (0.62, 0.78, 1.0) if k % 2 else (1.0, 0.62, 0.3)
    ld.spot_size = math.radians(120)
    ld.spot_blend = 0.8
    ld.shadow_soft_size = 0.15
    lo = L.link(bpy.data.objects.new(f"street{k}", ld))
    lo.location = (XS - 2.62, 2.42 + yy, 3.62)
    L.aim(lo, (XS - 2.62, 2.42 + yy, 0.0))
    L.cylinder(f"streetlamp_glow{k}", 0.10, 0.04, (XS - 2.62, 2.42 + yy, 3.66),
               L.emit_mat(f"sl_e{k}", tuple(ld.color), 25.0), verts=12)
L.import_gltf(f"{PH}/fire_hydrant/fire_hydrant_1k.gltf", loc=(XS - 1.3, -1.7, -0.05),
              rot_z=math.radians(30), decimate=2000, px_max=64, parent_name="hydrant")
L.import_gltf(f"{PH}/covered_car/covered_car_1k.gltf", loc=(XS - 4.4, -2.6, -0.22),
              rot_z=0.0, decimate=4000, px_max=64, parent_name="car")

# rain cards (SVM nodes; OSL was ~30% of render cost)
from nodemath import Ex  # noqa: E402


def time_value(E):
    t = E.value(0.0)
    drv = t.s.driver_add("default_value").driver
    drv.expression = f"frame/{FPS}"
    return t


def rain_mat(name, strength, col, seed, colw, dens, length, speed=8.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    E = Ex(nt)
    T = time_value(E)
    co = E.coord("Object")
    x = E.sep(co, 0)
    z = E.sep(co, 2)
    ci = (x / colw).floor()
    r1 = E.white(ci, seed, 1.3)
    r2 = E.white(ci, seed, 7.9)
    sp = (r2 * 0.4 + 0.8) * speed
    seg = r1 * 0.9 + 0.6
    q = (z + T * sp + r1 * 37.0) / seg
    k = q.floor()
    f = q - k
    present = E.white(ci, k, seed) < dens
    lf = length / seg
    streak = (f < lf) * (1.0 - f / lf)
    off = (E.white(ci, k, seed + 3.0) - 0.5) * 0.25
    xin = ((x / colw) - ci - 0.5 - off).abs() * 2.0
    thin = 1.0 - E.smoothstep(0.2, 0.55, xin)
    alpha = present * streak * thin
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*col, 1)
    e.inputs[1].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    E.link_to(alpha, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    return m


for i, (dx, st, cw, dn, ln) in enumerate(((0.55, 0.55, 0.018, 0.10, 0.22), (1.6, 0.45, 0.025, 0.14, 0.32),
                                          (3.2, 0.35, 0.035, 0.16, 0.45), (6.0, 0.25, 0.05, 0.2, 0.6))):
    me = bpy.data.meshes.new(f"rain{i}")
    vs = [(0, -9, -0.4), (0, 9, -0.4), (0, 9, 7), (0, -9, 7)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    ob = L.link(bpy.data.objects.new(f"rain{i}", me))
    ob.location = (XS - dx, 0, 0)
    # object space x must run along the card: rotate so local x == world y
    ob.rotation_euler = (0, 0, 0)
    # remap: our OSL uses object x across; card lies in YZ so use a 90deg z rotation of the mesh
    me.transform(Matrix.Rotation(math.radians(90), 4, "Z"))
    ob.rotation_euler = (0, 0, math.radians(-90))
    me.materials.append(rain_mat(f"rainmat{i}", st, (0.75, 0.85, 1.0), i * 13.1, cw, dn, ln))
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_glossy = False

# rain haze: luminous cards that lift the exterior like light scattered in rain
for k, (dx, a, c) in enumerate(((4.5, 0.10, (0.30, 0.40, 0.55)), (9.0, 0.22, (0.32, 0.40, 0.55)),
                                 (13.5, 0.40, (0.28, 0.34, 0.48)))):
    hm = bpy.data.materials.new(f"haze{k}")
    nt = hm.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*c, 1)
    e.inputs[1].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = a
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    hp = L.plane(f"haze{k}", 120, 14, (XS - dx, 30, 6.6), rot=(math.radians(90), 0, math.radians(90)), mat=hm)
    hp.visible_shadow = False
    hp.visible_diffuse = False
    hp.visible_glossy = False


def far_neon(text, loc, size, col, strength=18.0):
    c = bpy.data.curves.new("fn_" + text, "FONT")
    c.body = text
    c.size = size
    c.align_x = "CENTER"
    c.bevel_depth = size * 0.035
    c.fill_mode = "NONE"
    ob = L.link(bpy.data.objects.new("fn_" + text, c))
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(90))
    c.materials.append(L.emit_mat("fn_m_" + text, col, strength))
    return ob


far_neon("MOTEL", (XS - 14.5, 14.0, 4.2), 1.1, (0.2, 0.55, 1.0))
far_neon("BAR", (XS - 14.5, 6.5, 2.9), 0.9, (1.0, 0.15, 0.2))
far_neon("LIQUOR", (XS - 14.5, 24.0, 3.2), 0.9, (0.3, 1.0, 0.5))

# neon "OPEN" sign hanging inside the window, facing the street
fc = bpy.data.curves.new("neon", "FONT")
fc.body = "OPEN"
fc.size = 0.13
fc.align_x = "CENTER"
fc.bevel_depth = 0.0045
fc.fill_mode = "NONE"
neon = L.link(bpy.data.objects.new("neon", fc))
neon.location = (X0 - 0.0, -0.05, 1.58)
neon.rotation_euler = (math.radians(90), 0, math.radians(-90))
neon_mat = L.emit_mat("neon_mat", (1.0, 0.10, 0.28), 14.0)
fc.materials.append(neon_mat)
nb = L.box("neon_back", (0.01, 0.44, 0.015), (X0 - 0.012, -0.05, 1.74), M["chrome"])

# ------------------------------------------------------------------ Marv
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
marv = [o for o in bpy.data.objects if o not in before]
for o in list(marv):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o)
marv = [o for o in bpy.data.objects if o not in before]
arm = next(o for o in marv if o.type == "ARMATURE")
# smooth crew neck: snap the shirt's zig-zag neck opening onto the fitted line
# (rest pose, armature still at the origin = the space the field was fitted in)
import numpy as np  # noqa: E402
import marv_fix  # noqa: E402
_nf = np.load(f"{W}/marvtex/neck_field.npz")
bpy.context.view_layer.update()
print("snapped shirt neck verts", marv_fix.snap_shirt_neckline(bpy.data.objects["hero_5"], bpy.data.objects["hero_0"],
                                                               _nf["zn"], _nf["center"]))
print("snapped sleeve verts", marv_fix.snap_shirt_sleeves(bpy.data.objects["hero_5"], bpy.data.objects["hero_0"])[0])
arm.location = (-0.17, 0.66, 0.425)

# textures: warm photographic skin, normal eyes, everything nearest + low res
body_img = bpy.data.images.load(f"{W}/marvtex/body_ref_shirt.png")
eye_img = bpy.data.images.load(f"{W}/marvtex/eye_ref.png")
cloth_img = bpy.data.images.load(f"{W}/marvtex/cloth_ref.png")
for o in marv:
    if o.type != "MESH":
        continue
    for slot in o.material_slots:
        m = slot.material
        if not m:
            continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                if n.image.name.startswith("body_f2c"):
                    n.image = body_img
                elif n.image.name.startswith("cloth_f3"):
                    n.image = cloth_img
                elif "eye" in n.image.name:
                    n.image = eye_img
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.55 if "hair" not in m.name else 0.45
            bsdf.inputs["Specular IOR Level"].default_value = 0.35
def relight_marv_materials(objs):
    """glTF unlit/emissive -> lit Principled; keep alpha; baked vertex colour as AO."""
    done = set()
    for o in objs:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done:
                continue
            done.add(m.name)
            nt = m.node_tree
            img = next((n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.image), None)
            has_vc = any(n.type == "ATTRIBUTE" for n in nt.nodes)
            alpha_from_tex = ("hair" in m.name) or ("Material_1" in m.name)
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            b = nt.nodes.new("ShaderNodeBsdfPrincipled")
            nt.links.new(b.outputs[0], out.inputs[0])
            b.inputs["Roughness"].default_value = 0.5
            b.inputs["Specular IOR Level"].default_value = 0.35
            if img is None:
                continue
            it = nt.nodes.new("ShaderNodeTexImage")
            it.image = img
            it.interpolation = "Closest"
            col = it.outputs["Color"]
            if has_vc:
                at = nt.nodes.new("ShaderNodeAttribute")
                at.attribute_name = "Color"
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.blend_type = "MULTIPLY"
                mx.inputs["Factor"].default_value = 0.45
                nt.links.new(col, mx.inputs[6])
                nt.links.new(at.outputs["Color"], mx.inputs[7])
                col = mx.outputs[2]
                b.inputs["Roughness"].default_value = 0.55
                b.inputs["Subsurface Radius"].default_value = (0.9, 0.45, 0.3)
                b.inputs["Subsurface Scale"].default_value = 0.01
            if "hair" in m.name:
                dk = nt.nodes.new("ShaderNodeMix")
                dk.data_type = "RGBA"
                dk.blend_type = "MULTIPLY"
                dk.inputs["Factor"].default_value = 1.0
                nt.links.new(col, dk.inputs[6])
                dk.inputs[7].default_value = (0.42, 0.36, 0.33, 1)
                col = dk.outputs[2]
            nt.links.new(col, b.inputs["Base Color"])
            if alpha_from_tex:
                nt.links.new(it.outputs["Alpha"], b.inputs["Alpha"])
                b.inputs["Roughness"].default_value = 0.6
            if "hair" in m.name:
                b.inputs["Specular IOR Level"].default_value = 0.2


relight_marv_materials(marv)
for o in marv:
    if o.type == "MESH" and o.name in ("hero_4", "hero_5", "hero_6"):
        dm = o.modifiers.new("push", "DISPLACE")
        dm.strength = 0.0040 if o.name == "hero_4" else 0.0015  # body is painted as shirt underneath; print rides just above
        dm.mid_level = 0.0
L.nearest_all_images(marv, px_max=256, px_map={"body_ref": 384, "eye_ref": 32, "cloth": 384,
                                               "decal": 128, "hair": 128, "shoe": 32})

# base pose = SitBooth held, then baked onto pose bones
arm.animation_data_create()
act = bpy.data.actions["SitBooth"]
arm.animation_data.action = act
arm.animation_data.action_slot = act.slots[0]
sc.frame_set(24)
base = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis = base[pb.name]
    pb.rotation_mode = "QUATERNION"
base_q = {pb.name: pb.rotation_quaternion.copy() for pb in arm.pose.bones}

# hands to the mug with IK
for side, sx in (("L", +1), ("R", -1)):
    tgt = bpy.data.objects.new(f"ik_{side}", None)
    L.link(tgt)
    tgt.location = MUG + Vector((sx * 0.085, 0.075, 0.055))
    pole = bpy.data.objects.new(f"pole_{side}", None)
    L.link(pole)
    pole.location = Vector((-0.17 + sx * 0.75, 0.85, 0.55))
    pb = arm.pose.bones[f"lowerarm02.{side}"]
    c = pb.constraints.new("IK")
    c.target = tgt
    c.pole_target = pole
    c.pole_angle = math.radians(-90)
    c.chain_count = 4
    c.use_tail = True

GRAB = {}  # filled by tweak keys below


def rotq(name, axis, deg):
    pb = arm.pose.bones[name]
    return base_q[name] @ Quaternion(Vector(axis), math.radians(deg))


# head looks out of the window (toward -X) and a little down; breathing on spine.
# Over the shot his gaze drifts a few degrees further toward the window (the
# refs' characters only idle: breathing, a slow look, nothing staged).
HEAD_DOWN = 4.0
for f in range(1, NF + 1, 3):
    t = (f - 1) / FPS
    u = (f - 1) / (NF - 1)
    HEAD_TURN = -21.0 - 5.0 * (u * u * (3 - 2 * u))
    br = math.sin(2 * math.pi * t / 4.1)          # breath
    sway = math.sin(2 * math.pi * t / 7.3 + 0.7)  # slow drift
    for name, ax, amp in (("spine03", (1, 0, 0), 1.3), ("spine02", (1, 0, 0), 0.8)):
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = rotq(name, ax, -amp * br)
        pb.keyframe_insert("rotation_quaternion", frame=f)
    for side in ("L", "R"):
        name = f"clavicle.{side}"
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = rotq(name, (0, 0, 1), (1 if side == "L" else -1) * 1.0 * br)
        pb.keyframe_insert("rotation_quaternion", frame=f)
    pb = arm.pose.bones["neck02"]
    pb.rotation_quaternion = base_q["neck02"] @ Quaternion((0, 1, 0), math.radians(HEAD_TURN * 0.4 + 1.6 * sway)) \
        @ Quaternion((1, 0, 0), math.radians(HEAD_DOWN * 0.5))
    pb.keyframe_insert("rotation_quaternion", frame=f)
    pb = arm.pose.bones["head"]
    pb.rotation_quaternion = base_q["head"] @ Quaternion((0, 1, 0), math.radians(HEAD_TURN * 0.6 + 1.1 * sway)) \
        @ Quaternion((1, 0, 0), math.radians(HEAD_DOWN * 0.5 + 0.8 * br))
    pb.keyframe_insert("rotation_quaternion", frame=f)

# ------------------------------------------------------------------ lights
def light(name, kind, loc, energy, color, size=0.1, rot=None, target=None, **kw):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
        ld.shape = kw.get("shape", "SQUARE")
        if "size_y" in kw:
            ld.shape = "RECTANGLE"
            ld.size_y = kw["size_y"]
    elif kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    if kind == "SPOT":
        ld.spot_size = kw.get("spot", math.radians(80))
        ld.spot_blend = kw.get("blend", 0.6)
    ob = L.link(bpy.data.objects.new(name, ld))
    ob.location = loc
    if target is not None:
        L.aim(ob, target)
    return ob


WARM = (1.0, 0.62, 0.34)
light("pendant_key", "POINT", BULB, 38.0, WARM, size=0.05)
bulb = L.cylinder("bulb", 0.03, 0.06, BULB + Vector((0, 0, 0.0)), L.emit_mat("bulb_e", (1.0, 0.75, 0.45), 14.0),
                  verts=10)
bulb.visible_shadow = False
neon_l = light("neon_spill", "AREA", (X0 + 0.05, -0.05, 1.62), 7.0, (1.0, 0.15, 0.35), size=0.45,
               size_y=0.2, target=(0.6, 0.3, 1.0))
light("street", "SPOT", (XS - 2.62, 2.42, 3.62), 900.0, (0.62, 0.78, 1.0), size=0.15,
      target=(XS - 2.62, 2.42, 0.0), spot=math.radians(120), blend=0.8)
sl = L.cylinder("streetlamp_glow", 0.10, 0.04, (XS - 2.62, 2.42, 3.66), L.emit_mat("sl_e", (0.7, 0.85, 1.0), 25.0),
                verts=12)
light("aisle_fill", "AREA", (1.6, -0.6, 2.7), 60.0, (1.0, 0.7, 0.45), size=1.6, target=(1.6, -0.6, 0.0))
light("bounce_fill", "AREA", (0.9, -1.6, 1.3), 6.0, (1.0, 0.72, 0.5), size=1.2, target=(-0.2, 0.6, 1.0))

world = bpy.data.worlds.new("night")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.016, 0.026, 0.050, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# ------------------------------------------------------------------ steam (OSL)
def steam_card(name, loc, seed, height=0.22, px=150.0, opacity=0.55):
    """Two thin curling ribbons that widen, break up and fade as they rise
    (refs: kettle / mug steam is a wispy S-curl, not a column)."""
    m = bpy.data.materials.new(name + "_m")
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    E = Ex(nt)
    T = time_value(E)
    co = E.coord("Object")
    x = ((E.sep(co, 0) * px).floor() + 0.5) / px      # pixelated sprite lookup
    z = ((E.sep(co, 2) * px).floor() + 0.5) / px
    h = z / height
    acc = None
    for i, (amp, k, w0, ph, spd) in enumerate(((0.016, 8.0, 0.0035, 0.0, 1.0),
                                                (0.012, 11.0, 0.0028, 2.3, 1.4))):
        wander = (E.noise(h * 1.6 - T * 0.30, seed + i * 5.0, T * 0.12, detail=1.0) - 0.5) * (h * 0.07)
        cx = (h * amp * 2.0) * ((h * k - T * spd + seed + ph).sin()) + wander + (i - 0.5) * 0.004
        w = h * 0.011 + w0
        d = (x - cx) / w
        rib = (-(d * d)).exp()
        brk = E.smoothstep(0.38, 0.62, E.noise(x * 26.0 + i * 3.1, z * 13.0 - T * 1.1, seed + i, detail=1.5))
        term = rib * brk
        acc = term if acc is None else acc + term
    fade = E.smoothstep(0.0, 0.07, h) * (1.0 - E.smoothstep(0.40, 1.0, h))
    inside = (h > 0.0) * (h < 1.0)
    alpha = (acc * fade * inside).clamp() * opacity
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs[0].default_value = (0.95, 0.93, 0.9, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.85, 0.7, 1)
    em.inputs[1].default_value = 0.25
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(dif.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    E.link_to(alpha, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(add.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new(name)
    vs = [(-0.10, 0, 0), (0.10, 0, 0), (0.10, 0, height), (-0.10, 0, height)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    ob = L.link(bpy.data.objects.new(name, me))
    ob.location = loc
    me.materials.append(m)
    ob.visible_shadow = False
    return ob


steam = steam_card("steam", MUG + Vector((0, 0, 0.075)), 1.7)
steam.rotation_euler.z = math.radians(27)   # face the camera

# ------------------------------------------------------------------ camera
cam_d = bpy.data.cameras.new("cam")
cam = L.link(bpy.data.objects.new("cam", cam_d))
sc.camera = cam
cam_d.sensor_fit = "VERTICAL"
cam_d.sensor_height = 24.0
cam_d.lens = A.lens
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 4.0
P0, P1 = Vector((0.60, -1.22, 1.25)), Vector((0.47, -0.95, 1.22))
T0, T1 = Vector((-0.25, 0.55, 1.08)), Vector((-0.24, 0.56, 1.09))
FOCUS = Vector((-0.20, 0.60, 1.18))
if A.cam == "close":
    P0, P1 = Vector((0.25, -0.45, 1.22)), Vector((0.22, -0.40, 1.21))
    T0, T1 = Vector((-0.18, 0.55, 1.10)), Vector((-0.18, 0.55, 1.10))
    cam_d.lens = 50
if A.pull:
    P0 = P0 + (P0 - T0).normalized() * A.pull
    P1 = P1 + (P1 - T1).normalized() * A.pull
for f in range(1, NF + 1):
    u = (f - 1) / (NF - 1)
    e = u * u * (3 - 2 * u) * 0.35 + u * 0.65         # mostly linear, gently eased
    t = (f - 1) / FPS
    jit = Vector((0.004 * math.sin(2 * math.pi * t / 3.7), 0.0, 0.003 * math.sin(2 * math.pi * t / 5.1 + 1.0)))
    cam.location = P0.lerp(P1, e) + jit
    L.aim(cam, T0.lerp(T1, e))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam_d.dof.focus_distance = (FOCUS - cam.location).length
    cam_d.dof.keyframe_insert("focus_distance", frame=f)

# neon flicker on one letter's worth of energy (whole sign dims briefly twice)
for f, k in ((1, 1.0), (40, 1.0), (41, 0.55), (42, 1.0), (43, 0.7), (44, 1.0), (101, 1.0), (102, 0.6),
             (103, 1.0), (150, 1.0)):
    neon_mat.node_tree.nodes["Emission"].inputs[1].default_value = 14.0 * k
    neon_mat.node_tree.nodes["Emission"].inputs[1].keyframe_insert("default_value", frame=f)
    neon_l.data.energy = 9.0 * k
    neon_l.data.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ render settings
r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = A.spp
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.035
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 1
sc.cycles.transmission_bounces = 1
sc.cycles.transparent_max_bounces = 16      # deepest stack: glass + 4 rain + 3 haze cards + steam
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.cycles.sample_clamp_indirect = 4.0
sc.cycles.filter_width = 1.5
r.resolution_x, r.resolution_y = 720, 1280
r.resolution_percentage = A.pct
r.use_motion_blur = False
r.motion_blur_shutter = 0.5
r.image_settings.file_format = "OPEN_EXR"
r.image_settings.color_depth = "16"
r.image_settings.exr_codec = "ZIP"
sc.view_settings.view_transform = "Standard"
r.threads_mode = "AUTO"
if A.border:
    bx0, by0, bx1, by1 = (float(v) for v in A.border.split(","))
    r.use_border, r.use_crop_to_border = True, True
    r.border_min_x, r.border_max_x = bx0, bx1
    r.border_min_y, r.border_max_y = 1.0 - by1, 1.0 - by0

if A.save:
    bpy.ops.wm.save_as_mainfile(filepath=A.save)
if A.anim:
    r.use_persistent_data = True               # keep static BVH / textures between frames
    r.filepath = A.out
    sc.frame_start, sc.frame_end = A.start, A.end
    bpy.ops.render.render(animation=True)
elif A.frame:
    sc.frame_set(A.frame)
    r.filepath = A.out or f"{W}/look/f{A.frame:03d}.exr"
    bpy.ops.render.render(write_still=True)
