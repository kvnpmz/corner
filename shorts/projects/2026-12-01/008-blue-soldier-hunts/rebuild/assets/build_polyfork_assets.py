#!/usr/bin/env python3
"""Build-only PolyFork GLB normalisation: Blender 5.0, NO RENDERS.

Run with:
  /usr/sbin/blender -b --factory-startup --python build_polyfork_assets.py

Reads the three CLI-acquired source GLBs in ../ and the 60 MCP-listed
world-war-ii kit parts in kit_parts/.  Writes one normalised GLB per logical
asset into polyfork/ plus manifest.json and probe_import.json.  Every export is
performed twice and the two byte streams must hash identically.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
OUT = HERE / "polyfork"
META = HERE / "source_meta"
SINGLES = ["concrete-pillbox-ea855a", "sanctuary-stair-run-0a2120", "ammo-crate-ee3ec0"]
KIT = "world-war-ii-ba2289"
GLTF_EXPORT_KW = dict(
    export_format="GLB",
    export_yup=True,                 # glTF file is Y-up; bpy import converts to Z-up
    use_selection=True,
    export_apply=False,
    export_materials="EXPORT",
    export_vertex_color="ACTIVE",    # keep COLOR_0 vertex colours, like the source
    export_texcoords=False,
    export_normals=True,
    export_tangents=False,
    export_animations=False,
    export_cameras=False,
    export_lights=False,
    export_skins=False,
    export_extras=False,
    export_unused_images=False,
    export_unused_textures=False,
    export_copyright="",
    check_existing=False,
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def reset() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(path: Path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=False)
    return [o for o in bpy.data.objects if o not in before]


def r6(v):
    return round(float(v), 6)


def measure(objects) -> dict:
    meshes = [o for o in objects if o.type == "MESH"]
    tris = 0
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    material_names: set[str] = set()
    image_nodes: list[str] = []
    for o in meshes:
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        for corner in o.bound_box:
            world = o.matrix_world @ Vector(corner)
            for i in range(3):
                lo[i] = min(lo[i], world[i])
                hi[i] = max(hi[i], world[i])
        for m in o.data.materials:
            if m:
                material_names.add(m.name)
                if m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == "TEX_IMAGE":
                            image_nodes.append(f"{m.name}:{n.name}")
    if not meshes:
        raise RuntimeError("no mesh objects imported")
    return {
        "object_count": len(objects),
        "mesh_count": len(meshes),
        "tri_count": tris,
        "bbox_m": {
            "min": [r6(v) for v in lo],
            "max": [r6(v) for v in hi],
            "size": [r6(hi[i] - lo[i]) for i in range(3)],
        },
        "material_count": len(material_names),
        "materials": sorted(material_names),
        "image_texture_nodes": sorted(image_nodes),
        "color_attributes": sorted({name for o in meshes for name in o.data.color_attributes.keys()}),
    }


def export_selected(path: Path) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(
        (o for o in bpy.data.objects if o.type == "MESH"), None
    )
    bpy.ops.export_scene.gltf(filepath=str(path), **GLTF_EXPORT_KW)


def export_twice(final: Path) -> str:
    tmp = final.with_name(final.stem + "__reexport.glb")
    export_selected(final)
    digest = sha256(final)
    export_selected(tmp)
    digest2 = sha256(tmp)
    tmp.unlink()
    if digest != digest2:
        raise RuntimeError(f"non-deterministic export: {final.name} {digest} != {digest2}")
    return digest


def source_entry(aid: str) -> dict:
    api = json.loads((META / f"api_{aid}.json").read_text())
    raw = HERE / f"{aid}.glb"
    return {
        "id": aid,
        "title": api["title"],
        "source": "PolyFork OFFLINE catalog catalog/catalog.json; GLB via polyfork CLI add",
        "acquire_command": (
            "cd /workspace/tools/polyfork && "
            f"./node_modules/.bin/polyfork add {aid} --dir "
            "<worktree>/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets "
            "--first --json"
        ),
        "source_file": f"../{aid}.glb",
        "source_sha256": sha256(raw),
        "source_bytes": raw.stat().st_size,
        "api": {
            "triangles": api["triangles"],
            "size_m_source_y_up": api["size_m"],
            "origin_y": api["origin_y"],
            "palette": api["palette"],
            "style": api["style"],
            "description": api["description"],
            "license": api["license"],
            "credit": api["credit"],
            "kit": api.get("kit"),
        },
    }


def build_single(aid: str) -> dict:
    reset()
    src = HERE / f"{aid}.glb"
    imported = import_glb(src)
    source_measured = measure(imported)
    final = OUT / f"{aid}.glb"
    digest = export_twice(final)
    reset()
    exported = import_glb(final)
    measured = measure(exported)
    entry = source_entry(aid)
    entry.update({
        "file": f"{aid}.glb",
        "sha256": digest,
        "bytes": final.stat().st_size,
        "object_count": measured["object_count"],
        "mesh_count": measured["mesh_count"],
        "tri_count": measured["tri_count"],
        "tri_count_source_api": entry["api"]["triangles"],
        "bbox_m": measured["bbox_m"],
        "material_notes": {
            "material_count": measured["material_count"],
            "materials": measured["materials"],
            "image_texture_nodes": measured["image_texture_nodes"],
            "vertex_colors": measured["color_attributes"],
            "palette": entry["api"]["palette"],
        },
        "import_transform": {
            "source_units": "m",
            "source_up_axis": "Y (glTF/PolyFork convention; front +Z)",
            "glb_file_up_axis": "Y (glTF spec)",
            "scene_units": "m",
            "scene_up_axis": "Z (Blender after bpy.ops.import_scene.gltf)",
            "scale": [1.0, 1.0, 1.0],
            "note": "1 PolyFork unit = 1 metre; bpy glTF import applies the Y-up to Z-up conversion; no extra rotation or scaling needed.",
        },
        "source_import_probe": source_measured,
        "exported_import_probe": {
            k: v for k, v in measured.items() if k in (
                "object_count", "mesh_count", "tri_count", "bbox_m",
                "material_count", "materials", "image_texture_nodes"
            )
        },
        "deterministic_reexport": True,
    })
    print(f"BUILT {aid} sha256={digest} tris={measured['tri_count']} bbox={measured['bbox_m']['size']}")
    return entry


def build_kit() -> dict:
    kit = json.loads((META / f"kit_{KIT}_parsed.json").read_text())
    index = json.loads((META / "kit_parts_sha256.json").read_text())
    parts = sorted(kit["parts"], key=lambda p: p["id"])
    assert len(parts) == 60 and len(index) == 60
    reset()
    placements = []
    total_api_tris = 0
    for i, part in enumerate(parts):
        aid = part["id"]
        before = set(bpy.data.objects)
        imported = import_glb(META.parent / "kit_parts" / f"{aid}.glb")
        # 16 m grid keeps even the 12 m parts separate in the catalogue GLB.
        # Place via a parent empty rather than rewriting root matrices: glTF's
        # Y-up conversion otherwise double-applies translations on some roots
        # (notably the terrain part).
        col, row = i % 8, i // 8
        slot = bpy.data.objects.new(f"kit_slot__{aid}", None)
        bpy.context.collection.objects.link(slot)
        slot.location = (col * 16.0, row * 16.0, 0.0)
        for o in imported:
            if o.parent is None:
                o.parent = slot
                o.matrix_parent_inverse = Matrix.Identity(4)
            o.name = f"{aid}__{o.name}"
            if o.type == "MESH":
                o.data.name = f"{aid}__{o.data.name}"
        placements.append({"id": aid, "grid_m": [col * 16.0, row * 16.0, 0.0]})
        total_api_tris += int(part["triangles"])
    source_measured = measure([o for o in bpy.data.objects if o.type == "MESH"])
    final = OUT / f"{KIT}.glb"
    digest = export_twice(final)
    reset()
    exported = import_glb(final)
    measured = measure(exported)
    agg = hashlib.sha256()
    for aid in sorted(index):
        agg.update(f"{aid} {index[aid]['sha256']}\n".encode())
    entry = {
        "id": KIT,
        "title": kit["title"],
        "source": "PolyFork MCP list_kits/get_kit (NOT in offline catalog); 60 free CDN GLB parts",
        "acquire_command": (
            "cd /workspace/tools/polyfork && ./node_modules/.bin/polyfork kits \"world war ii\" --json ; "
            "curl -s --max-time 60 -X POST https://polyfork.dev/mcp "
            "-H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' "
            "-d '{\"jsonrpc\":\"2.0\",\"id\":4,\"method\":\"tools/call\","
            "\"params\":{\"name\":\"get_kit\",\"arguments\":{\"id\":\"world-war-ii-ba2289\"}}}' ; "
            "python3 fetch_polyfork_kit.py"
        ),
        "source_file": "kit_parts/*.glb (60 files; see source_meta/kit_parts_sha256.json)",
        "source_sha256": agg.hexdigest(),
        "source_bytes": sum(v["bytes"] for v in index.values()),
        "api": {
            "parts_published": kit["parts_published"],
            "parts_planned": kit["parts_planned"],
            "composition": kit["composition"],
            "palette_agreement": kit["usage"]["parts_are_built_to_agree"],
            "grid_m": kit["usage"]["grid_m"],
            "floor_top_m": kit["usage"]["floor_top_m"],
            "scale": kit["usage"]["scale"],
            "placing": kit["usage"]["placing"],
            "license": "Mesh GLBs: CC BY 4.0 with per-part credit line, or Polyfork licence with no credit and no redistribution (https://polyfork.dev/licensing)",
            "credit": "World War II kit parts by Polyfork (https://polyfork.dev/kit/world-war-ii-ba2289), CC BY 4.0",
        },
        "file": f"{KIT}.glb",
        "sha256": digest,
        "bytes": final.stat().st_size,
        "object_count": measured["object_count"],
        "mesh_count": measured["mesh_count"],
        "tri_count": measured["tri_count"],
        "tri_count_source_api": total_api_tris,
        "bbox_m": measured["bbox_m"],
        "material_notes": {
            "material_count": measured["material_count"],
            "materials_sample": measured["materials"][:12],
            "material_count_total": len(measured["materials"]),
            "image_texture_nodes": measured["image_texture_nodes"],
            "palette": "one shared kit palette/scale; representative part palette from api_ammunition-crate-a5c550.json",
            "palette_representative": json.loads((META / "api_ammunition-crate-a5c550.json").read_text())["palette"],
        },
        "import_transform": {
            "source_units": "m",
            "source_up_axis": "Y (glTF/PolyFork convention; front +Z)",
            "glb_file_up_axis": "Y (glTF spec)",
            "scene_units": "m",
            "scene_up_axis": "Z (Blender after bpy.ops.import_scene.gltf)",
            "scale": [1.0, 1.0, 1.0],
            "note": "1 PolyFork unit = 1 metre; 4 m grid, 90-degree rotations, 3 m floor height; bpy glTF import converts Y-up to Z-up.",
        },
        "kit_placements_in_export": placements,
        "kit_export_semantics": (
            "One instance of each of the 60 free parts on a 16 m catalogue grid. "
            "The authored 553-placement composition lives only in the kit zip, which needs a free "
            "account (polyfork add --kit failed with exit 3: 'This one needs a free account (just an "
            "email). Run: polyfork login'). This GLB is NOT that composed place."
        ),
        "source_import_probe": source_measured,
        "exported_import_probe": {
            k: v for k, v in measured.items() if k in (
                "object_count", "mesh_count", "tri_count", "bbox_m",
                "material_count", "materials", "image_texture_nodes"
            )
        },
        "deterministic_reexport": True,
    }
    print(f"BUILT {KIT} sha256={digest} tris={measured['tri_count']} bbox={measured['bbox_m']['size']}")
    return entry


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    entries = [build_single(aid) for aid in SINGLES] + [build_kit()]
    manifest = {
        "schema": "polyfork-bunker-assets-v1",
        "pipeline": "PolyFork -> Blender 5.0 build-only normalisation -> GLB",
        "blender_version": bpy.app.version_string,
        "conventions": {
            "source_units": "m",
            "source_up_axis": "Y (PolyFork/glTF)",
            "output_units": "m",
            "output_up_axis_in_blender": "Z",
            "glb_file_up_axis": "Y (glTF spec); bpy import converts to Z-up",
            "determinism": "each GLB exported twice; both SHA-256 digests must match",
        },
        "assets": entries,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    probes = {
        e["id"]: {
            "source_import": e["source_import_probe"],
            "exported_import": e["exported_import_probe"],
            "export_sha256": e["sha256"],
        }
        for e in entries
    }
    (HERE / "probe_import.json").write_text(json.dumps(probes, indent=2, sort_keys=True) + "\n")
    print(f"MANIFEST {OUT / 'manifest.json'} assets={len(entries)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
