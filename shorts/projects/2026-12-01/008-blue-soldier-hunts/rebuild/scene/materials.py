"""Procedural-only material library for the t4 bunker set.

No image textures, no reference pixels. Blender 5.0 removed the Musgrave node;
its musgrave-style detail is produced by fractal/ridged ``ShaderNodeTexNoise``
nodes (FBM and HYBRID_MULTIFRACTAL) plus Voronoi grain.

The pure ``MATERIAL_SPECS`` table is the source of truth; ``create_materials``
is a thin bpy translation layer. Keep both in sync when editing.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

# sRGB hex values from the t4 brief.
FAMILY_HEX = {
    "tan": "C8A76A",
    "white_concrete": "E8E2D2",
    "grey_concrete": "77808A",
}

# Texture descriptors are procedural only: type, scale, detail, roughness,
# lacunarity, distortion and an optional voronoi distance metric.
def _tex(kind: str, scale: float, detail: float = 3.0, rough: float = 0.55,
         lacunarity: float = 2.0, distortion: float = 0.0) -> dict[str, Any]:
    return {"node": kind, "scale": scale, "detail": detail, "roughness": rough,
            "lacunarity": lacunarity, "distortion": distortion}


CONCRETE_TEXTURES = [
    _tex("TEX_NOISE", 1.6, 4.0, 0.72, 2.1),          # broad formwork mottling
    _tex("TEX_NOISE", 7.5, 5.0, 0.58, 2.0, 0.18),    # musgrave-style FBM aggregate
    _tex("TEX_VORONOI", 28.0, 1.0, 0.5),             # aggregate grains / pinholes
    _tex("TEX_NOISE", 62.0, 2.0, 0.5),               # fine bump / micro roughness
]

MATERIAL_SPECS: list[dict[str, Any]] = [
    {
        "name": "MAT_Tan_Concrete", "family": "tan", "hex": FAMILY_HEX["tan"],
        "base": (0.78, 0.65, 0.41), "roughness": (0.80, 0.95), "metallic": 0.0,
        "dust": 0.34, "damp": 0.42, "textures": CONCRETE_TEXTURES,
        "role": "major wall / bunker skin",
    },
    {
        "name": "MAT_White_Concrete", "family": "white_concrete",
        "hex": FAMILY_HEX["white_concrete"], "base": (0.91, 0.88, 0.80),
        "roughness": (0.74, 0.91), "metallic": 0.0, "dust": 0.27, "damp": 0.32,
        "textures": CONCRETE_TEXTURES, "role": "treads / cover blocks / parapet",
    },
    {
        "name": "MAT_Grey_Concrete", "family": "grey_concrete",
        "hex": FAMILY_HEX["grey_concrete"], "base": (0.47, 0.50, 0.54),
        "roughness": (0.78, 0.94), "metallic": 0.0, "dust": 0.30, "damp": 0.48,
        "textures": CONCRETE_TEXTURES, "role": "door wall / plinths",
    },
    {
        "name": "MAT_Concrete_ShadowSide", "family": "grey_concrete",
        "hex": "5C646C", "base": (0.30, 0.33, 0.36), "roughness": (0.84, 0.97),
        "metallic": 0.0, "dust": 0.24, "damp": 0.55, "textures": CONCRETE_TEXTURES,
        "role": "recess / soffit / shadow-side concrete",
    },
    {
        "name": "MAT_Courtyard_Asphalt", "family": "asphalt", "hex": "3C3B37",
        "base": (0.20, 0.20, 0.19), "roughness": (0.86, 0.99), "metallic": 0.0,
        "dust": 0.40, "damp": 0.35,
        "textures": [_tex("TEX_NOISE", 2.2, 5.0, 0.7),
                     _tex("TEX_NOISE", 13.0, 4.0, 0.6, 2.2, 0.3),
                     _tex("TEX_VORONOI", 45.0, 1.0, 0.5),
                     _tex("TEX_NOISE", 88.0, 2.0, 0.5)],
        "role": "courtyard floor / dirt",
    },
    {
        "name": "MAT_Damp_Band", "family": "stain", "hex": "363B3B",
        "base": (0.16, 0.18, 0.18), "roughness": (0.86, 0.98), "metallic": 0.0,
        "dust": 0.0, "damp": 0.0,
        "textures": [_tex("TEX_NOISE", 3.5, 5.0, 0.7),
                     _tex("TEX_NOISE", 18.0, 3.0, 0.6, 2.4, 0.25)],
        "role": "darker damp band at wall bases",
    },
    {
        "name": "MAT_Joint_Dark", "family": "joint", "hex": "24272A",
        "base": (0.09, 0.10, 0.11), "roughness": (0.80, 0.96), "metallic": 0.0,
        "dust": 0.0, "damp": 0.0,
        "textures": [_tex("TEX_NOISE", 11.0, 3.0, 0.6),
                     _tex("TEX_NOISE", 55.0, 2.0, 0.5)],
        "role": "formwork board lines / expansion joints / tie holes",
    },
    {
        "name": "MAT_Stain_Dust", "family": "stain", "hex": "6B6458",
        "base": (0.32, 0.29, 0.24), "roughness": (0.90, 1.0), "metallic": 0.0,
        "dust": 0.0, "damp": 0.0, "alpha": (0.12, 0.46),
        "textures": [_tex("TEX_NOISE", 4.0, 5.0, 0.72, 2.2, 0.3),
                     _tex("TEX_NOISE", 21.0, 3.0, 0.6),
                     _tex("TEX_VORONOI", 37.0, 1.0, 0.5)],
        "role": "translucent courtyard stains",
    },
    {
        "name": "MAT_Contact_Shadow", "family": "shadow", "hex": "121518",
        "base": (0.035, 0.04, 0.045), "roughness": (0.95, 1.0), "metallic": 0.0,
        "dust": 0.0, "damp": 0.0, "alpha": (0.22, 0.74),
        "textures": [_tex("TEX_NOISE", 6.0, 4.0, 0.7),
                     _tex("TEX_NOISE", 29.0, 3.0, 0.55)],
        "role": "contact darkness under cover blocks and at step junctions",
    },
    {
        "name": "MAT_Metal_Painted", "family": "metal", "hex": "4B5155",
        "base": (0.24, 0.27, 0.29), "roughness": (0.38, 0.72), "metallic": 0.78,
        "dust": 0.0, "damp": 0.0,
        "textures": [_tex("TEX_NOISE", 5.0, 4.0, 0.6),
                     _tex("TEX_VORONOI", 24.0, 1.0, 0.5),
                     _tex("TEX_NOISE", 58.0, 2.0, 0.5)],
        "role": "door frame / grate bars / hinges",
    },
    {
        "name": "MAT_Rust_Metal", "family": "rust", "hex": "7C4526",
        "base": (0.36, 0.18, 0.08), "roughness": (0.65, 0.95), "metallic": 0.42,
        "dust": 0.0, "damp": 0.0,
        "textures": [_tex("TEX_NOISE", 4.5, 5.0, 0.75, 2.3, 0.3),
                     _tex("TEX_VORONOI", 19.0, 1.0, 0.5),
                     _tex("TEX_NOISE", 71.0, 2.0, 0.5)],
        "role": "rust patches on the door frame",
    },
    {
        "name": "MAT_Door_Interior", "family": "dark", "hex": "101317",
        "base": (0.025, 0.030, 0.036), "roughness": (0.90, 1.0), "metallic": 0.0,
        "dust": 0.0, "damp": 0.0,
        "textures": [_tex("TEX_NOISE", 3.0, 4.0, 0.7),
                     _tex("TEX_NOISE", 26.0, 3.0, 0.6)],
        "role": "dark interior volume of the recessed doorway",
    },
]

SPEC_BY_NAME = {s["name"]: s for s in MATERIAL_SPECS}


def material_spec_digest() -> str:
    """Stable digest of the material design (no bpy required)."""
    payload = json.dumps(MATERIAL_SPECS, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def procedural_node_count(spec: dict) -> int:
    return len(spec["textures"])


def assert_material_specs() -> None:
    """Fail loudly if the procedural/material budget regresses."""
    assert len({s["name"] for s in MATERIAL_SPECS}) == len(MATERIAL_SPECS)
    for s in MATERIAL_SPECS:
        assert procedural_node_count(s) >= 1, s["name"]
        assert len(s["hex"]) == 6 and int(s["hex"], 16) >= 0, s["name"]
    for family, hex_value in FAMILY_HEX.items():
        specs = [s for s in MATERIAL_SPECS if s["family"] == family]
        assert specs, family
        assert any(s["hex"] == hex_value for s in specs), family
        assert all(procedural_node_count(s) >= 3 for s in specs), family
    assert not any("image" in str(t["node"]).lower() for s in MATERIAL_SPECS
                   for t in s["textures"])


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _hex_linear(value: str) -> tuple[float, float, float]:
    return tuple(_srgb_to_linear(int(value[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def _new_texture(nodes, links, geom, desc: dict, index: int):
    kind = desc["node"]
    node_type = {"TEX_NOISE": "ShaderNodeTexNoise",
                 "TEX_VORONOI": "ShaderNodeTexVoronoi",
                 "TEX_WAVE": "ShaderNodeTexWave"}[kind]
    node = nodes.new(node_type)
    node.name = f"PROC_{kind}_{index:02d}"
    node.label = node.name
    if kind == "TEX_VORONOI":
        node.inputs["Scale"].default_value = desc["scale"]
        if "Distance" in node.inputs:
            node.inputs["Distance"].default_value = 0.0
    else:
        node.inputs["Scale"].default_value = desc["scale"]
        node.inputs["Detail"].default_value = desc["detail"]
        node.inputs["Roughness"].default_value = desc["roughness"]
        node.inputs["Lacunarity"].default_value = desc["lacunarity"]
        if "Distortion" in node.inputs:
            node.inputs["Distortion"].default_value = desc["distortion"]
        if kind == "TEX_NOISE" and index % 2 == 1:
            node.noise_type = "HYBRID_MULTIFRACTAL" if index % 4 == 1 else "RIDGED_MULTIFRACTAL"
        elif kind == "TEX_NOISE":
            node.noise_type = "FBM"
    links.new(geom.outputs["Position"], node.inputs["Vector"])
    return node


def _ramp(nodes, name: str, low: tuple, high: tuple, position: float = 0.5):
    node = nodes.new("ShaderNodeValToRGB")
    node.name = name
    node.label = name
    node.color_ramp.elements[0].position = max(0.0, position - 0.22)
    node.color_ramp.elements[0].color = (*low, 1.0)
    node.color_ramp.elements[1].position = min(1.0, position + 0.22)
    node.color_ramp.elements[1].color = (*high, 1.0)
    return node


def _mix(nodes, name: str, blend: str = "MIX"):
    node = nodes.new("ShaderNodeMixRGB")
    node.name = name
    node.label = name
    node.blend_type = blend
    return node


def create_materials() -> dict:
    """Create the full procedural material library in the active Blender scene."""
    import bpy  # imported lazily so the pure spec is testable without bpy

    assert_material_specs()
    result: dict[str, Any] = {}
    for spec in MATERIAL_SPECS:
        mat = bpy.data.materials.new(spec["name"])
        mat.use_nodes = True
        mat.diffuse_color = (*spec["base"], 1.0)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        out.location = (980, 0)
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (700, 0)
        bsdf.inputs["Metallic"].default_value = spec["metallic"]
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        geom = nodes.new("ShaderNodeNewGeometry")
        geom.name = "PROC_WorldPosition"
        geom.location = (-1100, 0)
        texs = [_new_texture(nodes, links, geom, t, i) for i, t in enumerate(spec["textures"])]
        fac = [n.outputs.get("Fac") or n.outputs.get("Distance") for n in texs]

        base_rgb = _hex_linear(spec["hex"])
        dark = tuple(c * 0.68 for c in base_rgb)
        light = tuple(min(1.0, c * 1.12 + 0.02) for c in base_rgb)
        albedo_ramp = _ramp(nodes, "PROC_AlbedoRamp", dark, light, 0.52)
        links.new(fac[0], albedo_ramp.inputs["Fac"])
        albedo_mix = _mix(nodes, "PROC_AlbedoBlend")
        albedo_mix.inputs[1].default_value = (*base_rgb, 1.0)
        links.new(albedo_ramp.outputs["Color"], albedo_mix.inputs[2])
        links.new(albedo_mix.outputs["Color"], bsdf.inputs["Base Color"])

        rough_lo, rough_hi = spec["roughness"]
        rough_ramp = _ramp(nodes, "PROC_RoughnessRamp",
                           (rough_lo,) * 3, (rough_hi,) * 3, 0.5)
        links.new(fac[min(1, len(texs) - 1)], rough_ramp.inputs["Fac"])
        links.new(rough_ramp.outputs["Color"], bsdf.inputs["Roughness"])

        if spec["family"] in ("metal", "rust"):
            rust_ramp = _ramp(nodes, "PROC_RustMask", (0.0, 0.0, 0.0), (1.0, 0.43, 0.12), 0.62)
            links.new(fac[min(1, len(texs) - 1)], rust_ramp.inputs["Fac"])
            rust_mix = _mix(nodes, "PROC_MetalRustBlend")
            rust_mix.inputs[1].default_value = (*base_rgb, 1.0)
            links.new(rust_ramp.outputs["Color"], rust_mix.inputs[2])
            links.new(rust_mix.outputs["Color"], bsdf.inputs["Base Color"])

        bump = nodes.new("ShaderNodeBump")
        bump.name = "PROC_MicroBump"
        bump.inputs["Strength"].default_value = 0.19
        bump.inputs["Distance"].default_value = 0.025
        links.new(fac[-1], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        # Dust/stain gradient close to the floor, plus a darker damp band at
        # wall bases. Both use world Z, so they line up across separate objects.
        if spec["dust"] or spec["damp"]:
            separate = nodes.new("ShaderNodeSeparateXYZ")
            separate.name = "PROC_WorldZ"
            links.new(geom.outputs["Position"], separate.inputs["Vector"])
            if spec["dust"]:
                dust_ramp = _ramp(nodes, "PROC_DustGradient",
                                  (0.0, 0.0, 0.0), (*_hex_linear("B9A58A"),), 0.16)
                dust_ramp.color_ramp.elements[0].position = 0.0
                dust_ramp.color_ramp.elements[1].position = 0.52
                maprange = nodes.new("ShaderNodeMapRange")
                maprange.name = "PROC_DustHeight"
                maprange.inputs["From Min"].default_value = 0.0
                maprange.inputs["From Max"].default_value = 0.85
                links.new(separate.outputs["Z"], maprange.inputs["Value"])
                links.new(maprange.outputs["Result"], dust_ramp.inputs["Fac"])
                dust_mix = _mix(nodes, "PROC_DustBlend")
                dust_mix.inputs[0].default_value = spec["dust"]
                links.new(bsdf.inputs["Base Color"].links[0].from_socket, dust_mix.inputs[1])
                links.new(dust_ramp.outputs["Color"], dust_mix.inputs[2])
                links.new(dust_mix.outputs["Color"], bsdf.inputs["Base Color"])
            if spec["damp"]:
                damp_ramp = nodes.new("ShaderNodeValToRGB")
                damp_ramp.name = "PROC_DampBand"
                damp_ramp.color_ramp.elements[0].position = 0.06
                damp_ramp.color_ramp.elements[0].color = (*_hex_linear("2A2F31"), 1.0)
                damp_ramp.color_ramp.elements[1].position = 0.42
                damp_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
                damp_map = nodes.new("ShaderNodeMapRange")
                damp_map.name = "PROC_DampHeight"
                damp_map.inputs["From Min"].default_value = 0.0
                damp_map.inputs["From Max"].default_value = 0.42
                links.new(separate.outputs["Z"], damp_map.inputs["Value"])
                links.new(damp_map.outputs["Result"], damp_ramp.inputs["Fac"])
                damp_mix = _mix(nodes, "PROC_DampBlend", "MULTIPLY")
                damp_mix.inputs[0].default_value = spec["damp"]
                links.new(bsdf.inputs["Base Color"].links[0].from_socket, damp_mix.inputs[1])
                links.new(damp_ramp.outputs["Color"], damp_mix.inputs[2])
                links.new(damp_mix.outputs["Color"], bsdf.inputs["Base Color"])

        if "alpha" in spec:
            alpha_ramp = _ramp(nodes, "PROC_AlphaRamp",
                               (spec["alpha"][0],) * 3, (spec["alpha"][1],) * 3, 0.5)
            links.new(fac[0], alpha_ramp.inputs["Fac"])
            links.new(alpha_ramp.outputs["Color"], bsdf.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
            mat.blend_method = "BLEND"

        mat["procedural_texture_nodes"] = len(texs)
        mat["family"] = spec["family"]
        mat["source_hex"] = spec["hex"]
        result[spec["name"]] = mat
    return result


def verify_created_materials(materials: dict) -> dict:
    """Audit bpy materials: every set material must have procedural texture nodes."""
    counts = {}
    for name, mat in materials.items():
        texture_nodes = [n for n in mat.node_tree.nodes if n.type in ("TEX_NOISE", "TEX_VORONOI", "TEX_WAVE")]
        counts[name] = len(texture_nodes)
        assert len(texture_nodes) >= 1, f"{name} has no procedural texture node"
        assert not any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes), \
            f"{name} uses an image texture"
    return counts
