"""Compare two soldier GLBs: rest-pose silhouette from fixed views + origin/bbox.

blender -b --factory-startup --python compare_silhouettes.py -- --old A.glb --new B.glb --out DIR
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector

def arg(name, default=None):
    a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    return a[a.index(name)+1] if name in a else default

OLD, NEW, OUT = arg("--old"), arg("--new"), arg("--out")
os.makedirs(OUT, exist_ok=True)
CAM = json.load(open(arg("--camera", "shorts/kit3d/out/camera_2p15.json")))

def flat_white():
    for m in bpy.data.materials:
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 1, 1, 1)
        o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])

def load(path, scale=1.0, yaw=0.0, loc=(0, 0, 0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    roots = [o for o in bpy.context.scene.objects if o.parent is None]
    assert len(roots) == 1, roots
    r = roots[0]
    r.location, r.rotation_euler, r.scale = loc, (0, 0, yaw), (scale,) * 3
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    flat_white()
    return r, mn, mx, sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type == "MESH")

def setup_render(w, h, lens=None):
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"; scn.cycles.samples = 1; scn.cycles.use_denoising = False
    scn.render.resolution_x, scn.render.resolution_y = w, h
    scn.render.film_transparent = True
    scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "RGBA"
    scn.world = bpy.data.worlds.new("w"); scn.world.use_nodes = True
    scn.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd)
    scn.collection.objects.link(cam); scn.camera = cam
    if lens:
        cd.type = "PERSP"; cd.lens = lens; cd.sensor_width = 36.0
    else:
        cd.type = "ORTHO"
    return scn, cam, cd

ORDERS = {}

def shots_ortho(tag, center=Vector((0, 0, 0.9)), size=2.4):
    scn, cam, cd = setup_render(400, 400)
    cd.ortho_scale = size
    R = 10
    views = {"front": (0, -R, 0), "back": (0, R, 0), "left": (-R, 0, 0),
             "right": (R, 0, 0), "top": (0, 0, R), "34": (R * .65, -R * .75, R * .45)}
    for name, p in views.items():
        cam.location = center + Vector(p)
        cam.rotation_euler = (cam.location - center).to_track_quat("Z", "Y").to_euler()
        scn.render.filepath = f"{OUT}/{tag}_{name}.png"
        bpy.ops.render.render(write_still=True)
    print("BBOX", tag, [round(v, 6) for v in ORDERS[tag]["min"]], [round(v, 6) for v in ORDERS[tag]["max"]])

def shot_solved(tag, scale, yaw, cam_dist):
    scn, cam, cd = setup_render(720, 1280, lens=CAM["lens_mm"])
    fwd = Vector(CAM["forward"]); right = Vector(CAM["right"]); up = Vector(CAM["up"])
    target = Vector((0, 0, 1.0 * scale))
    cam.location = target - fwd * cam_dist
    M = Matrix(((right.x, up.x, -fwd.x, cam.location.x),
                (right.y, up.y, -fwd.y, cam.location.y),
                (right.z, up.z, -fwd.z, cam.location.z),
                (0, 0, 0, 1)))
    cam.matrix_world = M
    scn.render.filepath = f"{OUT}/{tag}_solved.png"
    bpy.ops.render.render(write_still=True)

for tag, path in (("old", OLD), ("new", NEW)):
    root, mn, mx, nv = load(path)
    ORDERS[tag] = {"min": tuple(mn), "max": tuple(mx), "verts": nv,
                   "origin": tuple(round(v, 9) for v in root.location)}
    shots_ortho(tag)
    load(path, scale=1.418, yaw=-1.45)
    shot_solved(tag, 1.418, -1.45, 9.7)
    print("META", tag, json.dumps(ORDERS[tag]))
