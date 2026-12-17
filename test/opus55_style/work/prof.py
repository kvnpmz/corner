"""Profile variants of diner.blend at small size: prints CPU seconds per variant.
blender -b diner.blend -P prof.py -- VARIANT
"""
import sys
import time
import resource
import bpy

v = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
sc.render.resolution_percentage = 25
sc.cycles.samples = 32
sc.frame_set(75)
if "noosl" in v:
    sc.cycles.shading_system = False
if "nomb" in v:
    sc.render.use_motion_blur = False
if "nosss" in v:
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Subsurface Weight"].default_value = 0.0
if "lowb" in v:
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 1
if "nodof" in v:
    sc.camera.data.dof.use_dof = False
if "norain" in v:
    for o in bpy.data.objects:
        if o.name.startswith(("rain", "steam")):
            o.hide_render = True
sc.render.filepath = f"/tmp/prof_{v}.exr"
t0 = time.time()
c0 = resource.getrusage(resource.RUSAGE_SELF)
bpy.ops.render.render(write_still=True)
c1 = resource.getrusage(resource.RUSAGE_SELF)
print(f"PROF {v} wall={time.time()-t0:.1f}s cpu={(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime):.1f}s")
