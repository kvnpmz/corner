"""The experiment's scene (inside Blender).

  bl scene.py -- preview [down:start turn:end ...]   quick live Cycles looks at the lighting, 360x640
  bl scene.py -- bake [GROUP..]   bake character variants and set atlases (or only the named set
                                  groups: room furn props), save build/set.blend
  bl scene.py -- render A B [STEP]   render frames A..B-1 of the shot from the baked, painted maps
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_util as U  # noqa: E402
import kitchen as K  # noqa: E402
import shade  # noqa: E402
from bake import bake_object, material_for  # noqa: E402

B = U.BUILD
TEXTURES = {
    "skin": str(B / "tex/skin_albedo.png"),
    "eyes": str(B / "tex/eye_albedo.png"),
    "cloth": str(B / "tex/cloth_albedo.png"),
    "knit": str(B / "tex/knit_albedo.png"),
}
# The original man bakes three parts and shows the proxy body with the full clothes; another
# build tree can list its own parts (build/ar/char/parts.json).
PARTS = {"bake": {"body_hi": 2048, "cloth_hi": 1024, "eyes_hi": 512},
         "display": {"body": "body_lo", "eyes": "eyes_lo", "cloth": "cloth_hi"}}
if (B / "char/parts.json").exists():
    PARTS = json.loads((B / "char/parts.json").read_text())
FRAMES = U.ROOT / os.environ.get("INKWELL_FRAMES", "out/frames")
SUN_DIR = Vector((0.776, 0.517, -0.362)).normalized()
VARIANTS = ("down", "turn")
SET_BAKE = {"room": 2048, "furn": 1024, "props": 1024}


def lights():
    # Light-only bake values (E/pi): the sun gives up to 5/pi = 1.6 on surfaces square to it;
    # the window's sky light is a weak, cool fill (about a third of the sun on his face) and
    # the world only reaches the room through the window opening.
    U.world_color((0.30, 0.36, 0.45), 1.0)
    li = bpy.data.lights.new("sun", "SUN")
    li.energy = 5.0
    li.color = (1.0, 0.70, 0.44)
    li.angle = math.radians(1.6)
    ob = bpy.data.objects.new("sun", li)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (-SUN_DIR).to_track_quat("Z", "Y")
    U.area_light("sky", (K_WX() + 0.05, -0.27, 1.18), (0.5, -0.27, 0.9), size=2.1, size_y=1.2, energy=28,
                 color=(0.70, 0.80, 1.0))


def K_WX():
    return -1.15


def outside():
    img = U.image(B / "tex/street.png")
    m = U.emission("street_em", img, strength=1.0)
    ob = K.plane("street", (-3.4, -0.3, 1.1), (4.2, 3.4), m, rot=(math.pi / 2, 0, math.pi / 2))
    # The card stands between the sun and the window: it must not cast the sun's shadow.
    ob.visible_shadow = False
    return ob


def set_images():
    return {k: U.image(B / f"tex/{k}.png") for k in ("picture", "newspaper", "calendar", "clock", "grille")}


def build_set():
    groups = K.build(set_images())
    joined = {}
    for name, objs in groups.items():
        ob = K.join(objs, name)
        K.lightmap_uv(ob)
        joined[name] = ob
    return joined


def load_variant(v, collection_name):
    col = bpy.data.collections.new(collection_name)
    bpy.context.scene.collection.children.link(col)
    obs = U.load_char(B / f"char/seated_{v}.npz", prefix=f"{v}_", collection=col)
    for name, ob in obs.items():
        U.assign(ob, material_for(name, TEXTURES))
    return obs, col


def do_preview(variant="down", key="start"):
    """Live Cycles look at the lit set from the shot's first (start) or last (end) camera."""
    scn = U.reset()
    build_set()
    lights()
    outside()
    obs, _ = load_variant(variant, "char")
    for k, o in obs.items():
        o.hide_render = k.endswith("_lo")
    cams = json.loads((B / "char/camera.json").read_text())
    c = cams["start"] if key == "start" else cams["frames"][-1]
    U.camera(c["loc"], c["target"], lens=c["lens"])
    U.cycles(scn, samples=48, w=360, h=640)
    scn.view_settings.exposure = float(__import__("os").environ.get("PREVIEW_EXP", "0"))
    U.render(U.ROOT / f"study/test3_scene/preview_{variant}_{key}.png")


def do_bake(only=None):
    """Bake everything, or only the named groups (e.g. ["furn", "props"]) into build/bake/scene."""
    scn = U.reset()
    U.cycles(scn, samples=48)
    sets = build_set()
    lights()
    outside()
    out = B / "bake/scene"
    out.mkdir(parents=True, exist_ok=True)
    cols = {}
    chars = {}
    for v in VARIANTS:
        chars[v], cols[v] = load_variant(v, f"char_{v}")
        for name, ob in chars[v].items():
            ob.hide_render = name.endswith("_lo")
    if not only:
        for v in VARIANTS:
            for w in VARIANTS:
                for name, ob in chars[w].items():
                    ob.hide_render = (w != v) or name.endswith("_lo")
            for part, size in PARTS["bake"].items():
                bake_object(chars[v][part], size, out / f"{v}_{part}.exr", 48)
                print("baked", v, part, flush=True)
    for w in VARIANTS:
        for name, ob in chars[w].items():
            ob.hide_render = (w != "down") or name.endswith("_lo")
    for name, size in SET_BAKE.items():
        if only and name not in only:
            continue
        bake_object(sets[name], size, out / f"set_{name}.exr", 48)
        bake_object(sets[name], size, out / f"albedo_{name}.exr", 1, albedo=True)
        print("baked set", name, flush=True)
    for w in VARIANTS:
        for ob in list(cols[w].objects):
            bpy.data.objects.remove(ob)
    bpy.ops.wm.save_as_mainfile(filepath=str(B / "set.blend"))


def do_render(a, b, step=1):
    bpy.ops.wm.open_mainfile(filepath=str(B / "set.blend"))
    scn = bpy.context.scene
    paint = B / "paint"
    for ob in list(scn.objects):
        if ob.type == "LIGHT":
            bpy.data.objects.remove(ob)
    for name in SET_BAKE:
        U.assign(scn.objects[name], U.emission(f"{name}_paint", U.image(paint / f"set_{name}.png"), uv="Lightmap"))
    ref = np.load(B / "char/seated_down.npz")
    anim = np.load(B / "char/anim.npz")
    timing = json.loads((B / "char/anim.json").read_text())
    obs = {}
    for part, key in PARTS["display"].items():
        ob = U.mesh_from_part(part, anim[f"{part}"][0], ref[f"{key}.faces"], ref[f"{key}.uv"])
        tex_key = f"{part}_hi"
        m = mix_material(part, U.image(paint / f"down_{tex_key}.png"), U.image(paint / f"turn_{tex_key}.png"))
        U.assign(ob, m)
        obs[part] = ob
    cam_data = json.loads((B / "char/camera.json").read_text())
    cam = U.camera(cam_data["start"]["loc"], cam_data["start"]["target"], lens=cam_data["start"]["lens"])
    cam.data.dof.use_dof = True
    U.eevee(scn, w=1080, h=1920, samples=32)
    scn.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    frames_dir = FRAMES
    frames_dir.mkdir(parents=True, exist_ok=True)
    for f in range(a, b, step):
        for part, ob in obs.items():
            ob.data.vertices.foreach_set("co", anim[part][f].ravel())
            ob.data.update()
            ob.active_material.node_tree.nodes["blend"].inputs[0].default_value = float(timing["blend"][f])
        c = cam_data["frames"][f]
        U.aim(cam, c["loc"], c["target"])
        cam.data.lens = c["lens"]
        cam.data.dof.focus_distance = c["focus"]
        cam.data.dof.aperture_fstop = c["fstop"] * 1.45   # f/3.2: keep more of the painted room readable
        U.render(frames_dir / f"f_{f:04d}.png")
        print("frame", f, flush=True)


def mix_material(name, a, b):
    m = bpy.data.materials.new(name + "_mix")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    ta = nt.nodes.new("ShaderNodeTexImage")
    ta.image = a
    tb = nt.nodes.new("ShaderNodeTexImage")
    tb.image = b
    mix = nt.nodes.new("ShaderNodeMix")
    mix.name = "blend"
    mix.data_type = "RGBA"
    mix.inputs[0].default_value = 0.0
    nt.links.new(ta.outputs["Color"], mix.inputs[6])
    nt.links.new(tb.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    (U.ROOT / "study/test3_scene").mkdir(parents=True, exist_ok=True)
    if args[0] == "preview":
        for pair in (args[1:] or ["down:start"]):
            do_preview(*pair.split(":"))
    elif args[0] == "bake":
        do_bake(args[1:] or None)
    elif args[0] == "render":
        do_render(int(args[1]), int(args[2]), int(args[3]) if len(args) > 3 else 1)


if __name__ == "__main__":
    main()
