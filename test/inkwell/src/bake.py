"""Cycles bake: light the detailed character, store the result in its textures.

Run inside Blender: blender -b -P bake.py -- CONFIG.json
CONFIG names the character npz, a light rig and per-part bake sizes. Each baked map holds
direct + indirect diffuse light (no surface colour) in linear floats (EXR) in the part's own UV layout.
"""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_util as U  # noqa: E402
import rigs  # noqa: E402


def material_for(part, tex):
    if part.startswith("body"):
        return U.principled("skin", U.image(tex["skin"]), rough=0.55, sss=0.12, spec=0.35)
    if part.startswith("eyes"):
        return U.principled("eye", U.image(tex["eyes"]), rough=0.2, spec=0.5)
    if part.startswith("knit"):
        return U.principled("knit", U.image(tex["knit"]), rough=0.95, spec=0.15)
    if part.startswith("cloth"):
        nm = U.image(tex["cloth_normal"], "Non-Color") if tex.get("cloth_normal") else None
        return U.principled("cloth", U.image(tex["cloth"]), rough=0.9, normal=nm, normal_strength=0.6, spec=0.2)
    raise KeyError(part)


def bake_object(ob, size, out, samples, margin=8, albedo=False):
    """Bake one object's diffuse light into its UV layout.

    The default stores light only (diffuse direct + indirect, without the surface colour),
    so painting can recombine it with albedo exactly. albedo=True stores the colour alone."""
    scn = bpy.context.scene
    img = bpy.data.images.new(ob.name + "_bake", size, size, float_buffer=True, alpha=False)
    for slot in ob.material_slots:
        nt = slot.material.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        n.select = True
        nt.nodes.active = n
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bk = scn.render.bake
    bk.margin = margin
    bk.use_pass_direct = not albedo
    bk.use_pass_indirect = not albedo
    bk.use_pass_color = albedo
    scn.cycles.samples = 1 if albedo else samples
    bpy.ops.object.bake(type="DIFFUSE")
    img.filepath_raw = str(out)
    img.file_format = "OPEN_EXR"
    img.save()
    for slot in ob.material_slots:
        nt = slot.material.node_tree
        for n in list(nt.nodes):
            if n.type == "TEX_IMAGE" and n.image == img:
                nt.nodes.remove(n)


def main():
    cfg = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text())
    scn = U.reset()
    U.cycles(scn, samples=cfg.get("samples", 128))
    obs = U.load_char(cfg["npz"])
    tex = cfg["textures"]
    for name, ob in obs.items():
        U.assign(ob, material_for(name, tex))
    rigs.build(cfg["rig"], obs)
    out = Path(cfg["out"])
    out.mkdir(parents=True, exist_ok=True)
    hide = cfg.get("hide_during_bake", [])
    for name in hide:
        obs[name].hide_render = True
    for name, size in cfg["bake"].items():
        bake_object(obs[name], size, out / f"{name}.exr", cfg.get("samples", 128))
        print("baked", name, flush=True)


if __name__ == "__main__":
    main()
