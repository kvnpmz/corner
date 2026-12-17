"""Helpers for the 'remastered PS2 cutscene' look in Blender/Cycles.

The core idea measured from the references: lighting is computed at full
resolution (soft GI, warm pools, smooth falloff) while surface colour comes
from LOW-RESOLUTION PHOTO TEXTURES sampled with NEAREST filtering, so every
surface shows a grid of square texels.  Geometry stays low/mid poly with
smooth shading.
"""
import os
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = "/workspace/test/opus55_style"
PH = f"{ROOT}/assets/ph"
LO = f"{ROOT}/work/tex_lo"
os.makedirs(LO, exist_ok=True)


# ---------------------------------------------------------------- textures
def lowres(path, size, tag=""):
    """Area-downscale an image to size (int or (w,h)) and save as PNG (cached).
    Returns a bpy image with nearest-friendly settings."""
    if isinstance(size, int):
        size = (size, size)
    base = os.path.splitext(os.path.basename(path))[0]
    parent = os.path.basename(os.path.dirname(path))
    out = f"{LO}/{parent}_{base}_{size[0]}x{size[1]}{tag}.png"
    if not os.path.exists(out):
        img = bpy.data.images.load(path, check_existing=False)
        img.scale(size[0], size[1])  # Blender scale is a box-ish filter
        img.filepath_raw = out
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
    return bpy.data.images.load(out, check_existing=True)


def _node(nt, kind, loc=(0, 0), **props):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in props.items():
        setattr(n, k, v)
    return n


def photo_mat(name, tex, tile_m=1.0, px=128, rough=0.6, tint=(1, 1, 1),
              spec=0.3, normal=None, normal_strength=0.25, coord="Object",
              uv_rot=0.0, sat=1.0, bright=1.0, emission=None, closest=True, contrast=1.0):
    """Material with a low-res photo texture, box-projected in object space.
    tile_m  : metres covered by one texture repeat
    px      : texture resolution after downscale (texels per repeat)
    contrast: texel contrast around the texture's mean colour (refs: every
              surface carries a strong, readable photo texture)
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", (900, 0))
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled", (600, 0))
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tc = _node(nt, "ShaderNodeTexCoord", (-900, 0))
    mp = _node(nt, "ShaderNodeMapping", (-700, 0))
    s = 1.0 / tile_m
    mp.inputs["Scale"].default_value = (s, s, s)
    mp.inputs["Rotation"].default_value = (0, 0, uv_rot)
    nt.links.new(tc.outputs[coord], mp.inputs[0])
    path = tex if os.path.isabs(tex) else f"{PH}/{tex}/Diffuse.jpg"
    img = lowres(path, px)
    it = _node(nt, "ShaderNodeTexImage", (-450, 0))
    it.image = img
    it.interpolation = "Closest" if closest else "Linear"
    if coord != "UV":
        it.projection = "BOX"
        it.projection_blend = 0.0
    nt.links.new(mp.outputs[0], it.inputs[0])
    hsv = _node(nt, "ShaderNodeHueSaturation", (-150, 0))
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = bright
    nt.links.new(it.outputs[0], hsv.inputs["Color"])
    col = hsv.outputs[0]
    if contrast != 1.0:
        import numpy as np
        arr = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
        piv = np.clip(arr.mean(0), 0, 1) ** 2.2 * bright          # rough linear mean
        cm = _node(nt, "ShaderNodeMix", (0, 150))
        cm.data_type = "RGBA"
        cm.clamp_factor = False
        cm.clamp_result = True
        cm.inputs["Factor"].default_value = contrast
        cm.inputs[6].default_value = (*piv.tolist(), 1)
        nt.links.new(col, cm.inputs[7])
        col = cm.outputs[2]
    mul = _node(nt, "ShaderNodeMix", (150, 0))
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(col, mul.inputs[6])
    mul.inputs[7].default_value = (*tint, 1)
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if normal:
        npath = normal if os.path.isabs(normal) else f"{PH}/{normal}/nor_gl.jpg"
        nimg = lowres(npath, px, "_n")
        nimg.colorspace_settings.name = "Non-Color"
        nt2 = _node(nt, "ShaderNodeTexImage", (-450, -300))
        nt2.image = nimg
        nt2.interpolation = "Closest" if closest else "Linear"
        if coord != "UV":
            nt2.projection = "BOX"
        nt.links.new(mp.outputs[0], nt2.inputs[0])
        nm = _node(nt, "ShaderNodeNormalMap", (300, -300))
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(nt2.outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission[0], 1)
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    return m


def flat_mat(name, color, rough=0.5, metal=0.0, spec=0.5, emission=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emission is not None:
        b.inputs["Emission Color"].default_value = (*emission[0], 1)
        b.inputs["Emission Strength"].default_value = emission[1]
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    return m


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = _node(nt, "ShaderNodeOutputMaterial", (300, 0))
    e = _node(nt, "ShaderNodeEmission", (0, 0))
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def nearest_all_images(objs, px_max=256, px_map=None):
    """Downscale every image used by objs' materials and switch to Closest."""
    seen = set()
    for ob in objs:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if not m or not m.use_nodes or m.name in seen:
                continue
            seen.add(m.name)
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    im = n.image
                    lim = px_max
                    if px_map:
                        for key, v in px_map.items():
                            if key in im.name:
                                lim = v
                    w, h = im.size
                    if max(w, h) > lim:
                        f = lim / max(w, h)
                        im.scale(max(4, int(w * f)), max(4, int(h * f)))
                    n.interpolation = "Closest"


# ---------------------------------------------------------------- geometry
def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def box(name, size, loc, mat=None, bevel=0.0, segs=1, rot=(0, 0, 0)):
    """Axis-aligned box centred at loc with real dimensions (no object scale)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs,
                        affect="EDGES", profile=0.5)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    if bevel > 0:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(40))
    return link(ob)


def plane(name, w, h, loc, rot=(0, 0, 0), mat=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * h, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces) if False else None
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    return link(ob)


def cylinder(name, r, h, loc, mat=None, verts=16, cap=True, smooth=True, r2=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=verts, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(50))
    return link(ob)


def import_gltf(path, loc=(0, 0, 0), rot_z=0.0, scale=1.0, decimate=None, px_max=128,
                parent_name=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    root = bpy.data.objects.new(parent_name or os.path.basename(path), None)
    link(root)
    for r in roots:
        r.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (scale, scale, scale)
    for o in new:
        if o.type == "MESH" and decimate:
            n = len(o.data.polygons)
            ratio = decimate / max(n, 1) if decimate > 1 else decimate
            if ratio < 1.0:
                mod = o.modifiers.new("dec", "DECIMATE")
                mod.ratio = max(ratio, 0.01)
                mod.use_collapse_triangulate = True
    nearest_all_images(new, px_max=px_max)
    return root, new


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
