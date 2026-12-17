"""Blender helpers shared by the bake and render scripts (run inside Blender)."""
import json
import math
import os
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
# INKWELL_BUILD selects another build tree (build/ar for the afterrain-art man); default unchanged.
BUILD = ROOT / os.environ.get("INKWELL_BUILD", "build")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.unit_settings.system = "METRIC"
    return scn


def mesh_from_part(name, pos, faces, uv, smooth=True, collection=None):
    me = bpy.data.meshes.new(name)
    polys = []
    loops_uv = []
    for f, fuv in zip(faces, uv):
        f = list(f)
        fuv = list(fuv)
        while len(f) > 3 and f[-1] == f[-2]:
            f.pop()
            fuv.pop()
        if len(set(f)) < 3:
            continue
        polys.append(f)
        loops_uv.extend(fuv)
    me.from_pydata([tuple(map(float, p)) for p in pos], [], polys)
    me.validate(clean_customdata=False)
    layer = me.uv_layers.new(name="UVMap")
    if len(layer.data) == len(loops_uv):
        layer.data.foreach_set("uv", np.asarray(loops_uv, np.float32).ravel())
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def load_char(npz, prefix="", collection=None):
    d = np.load(npz)
    names = sorted({k.split(".")[0] for k in d.files})
    obs = {}
    for n in names:
        obs[n] = mesh_from_part(prefix + n, d[f"{n}.pos"], d[f"{n}.faces"], d[f"{n}.uv"], collection=collection)
    return obs


def image(path, colorspace="sRGB", name=None):
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = colorspace
    if name:
        img.name = name
    return img


def principled(name, tex=None, color=(0.8, 0.8, 0.8, 1), rough=0.6, normal=None, normal_strength=1.0,
               ao=None, sss=0.0, interp="Linear", alpha=False, spec=0.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if tex is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = tex
        t.interpolation = interp
        col = t.outputs["Color"]
        if ao is not None:
            a = nt.nodes.new("ShaderNodeTexImage")
            a.image = ao
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = 1.0
            nt.links.new(col, mix.inputs[6])
            nt.links.new(a.outputs["Color"], mix.inputs[7])
            col = mix.outputs[2]
        nt.links.new(col, bsdf.inputs["Base Color"])
        if alpha:
            nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    else:
        bsdf.inputs["Base Color"].default_value = color
    if normal is not None:
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = normal
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if sss > 0:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Radius"].default_value = (0.012, 0.005, 0.003)
        bsdf.inputs["Subsurface Scale"].default_value = 0.5
    return m


def emission(name, tex, interp="Linear", strength=1.0, uv="UVMap"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = tex
    t.interpolation = interp
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = uv
    nt.links.new(uvn.outputs["UV"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def assign(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def camera(loc, target, lens=50, name="Cam", sensor=36):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_width = sensor
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = sensor
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    aim(ob, loc, target)
    bpy.context.scene.camera = ob
    return ob


def aim(ob, loc, target, roll=0.0):
    ob.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = q
    if roll:
        from mathutils import Quaternion
        ob.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)


def area_light(name, loc, target, size=1.0, energy=100, color=(1, 1, 1), shape="RECTANGLE", size_y=None):
    li = bpy.data.lights.new(name, "AREA")
    li.energy = energy
    li.color = color
    li.shape = shape
    li.size = size
    if size_y is not None:
        li.size_y = size_y
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    aim(ob, loc, target)
    return ob


def point_light(name, loc, energy=50, color=(1, 1, 1), radius=0.05):
    li = bpy.data.lights.new(name, "POINT")
    li.energy = energy
    li.color = color
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def world_color(color, strength=1.0):
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = w
    return w


def cycles(scn, samples=64, w=720, h=1280, denoise=True, threads=0):
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = samples
    scn.cycles.use_denoising = denoise
    scn.render.resolution_x = w
    scn.render.resolution_y = h
    scn.render.resolution_percentage = 100
    scn.render.film_transparent = False
    scn.view_settings.view_transform = "Standard"
    scn.view_settings.look = "None"
    if threads:
        scn.render.threads_mode = "FIXED"
        scn.render.threads = threads


def eevee(scn, w=720, h=1280, samples=16):
    scn.render.engine = "BLENDER_EEVEE"
    scn.eevee.taa_render_samples = samples
    scn.render.resolution_x = w
    scn.render.resolution_y = h
    scn.render.resolution_percentage = 100
    scn.view_settings.view_transform = "Standard"
    scn.view_settings.look = "None"


def render(path):
    scn = bpy.context.scene
    scn.render.filepath = str(path)
    scn.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
