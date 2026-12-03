#!/usr/bin/env python3
"""Build-only import validation for the PolyFork GLB set. NO RENDERS.

Run:
  /usr/sbin/blender -b --factory-startup --python import_check.py

For every manifest entry this imports the GLB into an empty Blender 5.0 scene,
checks object/mesh counts, triangle count within +/-2% of the manifest, material
presence, absence of image textures, file SHA-256 and measured bbox, then prints
a deterministic scene digest.  Writes import_check_report.json and exits non-zero
on any failure.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "polyfork"
MANIFEST = ASSETS / "manifest.json"
REPORT = HERE / "import_check_report.json"
TRI_TOL = 0.02
BBOX_TOL = 0.02


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def reset() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def measure(objects) -> dict:
    meshes = [o for o in objects if o.type == "MESH"]
    tris = 0
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    mats: set[str] = set()
    tex_nodes: list[str] = []
    missing_material: list[str] = []
    for o in meshes:
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        if not o.data.materials or any(m is None for m in o.data.materials):
            missing_material.append(o.name)
        for corner in o.bound_box:
            world = o.matrix_world @ Vector(corner)
            for i in range(3):
                lo[i] = min(lo[i], world[i])
                hi[i] = max(hi[i], world[i])
        for m in o.data.materials:
            if m:
                mats.add(m.name)
                if m.use_nodes:
                    for node in m.node_tree.nodes:
                        if node.type == "TEX_IMAGE":
                            tex_nodes.append(f"{m.name}:{node.name}")
    file_images = sorted(
        i.filepath for i in bpy.data.images
        if i.source == "FILE" and i.filepath
    )
    return {
        "object_count": len(objects),
        "mesh_count": len(meshes),
        "tri_count": tris,
        "bbox_m": {
            "min": [round(v, 6) for v in lo],
            "max": [round(v, 6) for v in hi],
            "size": [round(hi[i] - lo[i], 6) for i in range(3)],
        },
        "material_count": len(mats),
        "materials": sorted(mats),
        "image_texture_nodes": sorted(tex_nodes),
        "file_images": file_images,
        "missing_material": sorted(missing_material),
    }


def check(entry: dict) -> dict:
    errors: list[str] = []
    path = ASSETS / entry["file"]
    if not path.exists():
        return {"id": entry["id"], "ok": False, "errors": [f"missing {path}"]}
    digest = sha256(path)
    if digest != entry["sha256"]:
        errors.append(f"sha256 {digest} != manifest {entry['sha256']}")
    reset()
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=False)
    objects = [o for o in bpy.data.objects if o not in before]
    got = measure(objects)

    if got["object_count"] != entry["object_count"]:
        errors.append(f"object count {got['object_count']} != {entry['object_count']}")
    if got["mesh_count"] != entry["mesh_count"]:
        errors.append(f"mesh count {got['mesh_count']} != {entry['mesh_count']}")
    want_tris = entry["tri_count"]
    delta = abs(got["tri_count"] - want_tris) / max(1, want_tris)
    if delta > TRI_TOL:
        errors.append(f"tri count {got['tri_count']} vs manifest {want_tris} ({delta:.4%} > 2%)")
    if got["material_count"] < 1:
        errors.append("no materials present")
    if got["missing_material"]:
        errors.append(f"meshes without material: {got['missing_material']}")
    if got["image_texture_nodes"]:
        errors.append(f"image texture nodes: {got['image_texture_nodes']}")
    if got["file_images"]:
        errors.append(f"file images required: {got['file_images']}")
    for axis, (a, b) in enumerate(zip(got["bbox_m"]["size"], entry["bbox_m"]["size"])):
        if b and abs(a - b) / b > BBOX_TOL:
            errors.append(f"bbox axis {axis}: {a} vs manifest {b} (>2%)")

    return {
        "id": entry["id"],
        "file": entry["file"],
        "sha256": digest,
        "ok": not errors,
        "errors": errors,
        "tri_count": got["tri_count"],
        "tri_delta_percent": round(delta * 100.0, 6),
        "object_count": got["object_count"],
        "mesh_count": got["mesh_count"],
        "bbox_m": got["bbox_m"],
        "materials": got["materials"],
        "image_texture_nodes": got["image_texture_nodes"],
        "file_images": got["file_images"],
    }


def main() -> int:
    manifest = json.loads(MANIFEST.read_text())
    results = [check(e) for e in sorted(manifest["assets"], key=lambda x: x["id"])]
    digest = hashlib.sha256()
    for r in results:
        digest.update(
            f"{r['id']}|{r.get('sha256','')}|{r.get('object_count','')}|"
            f"{r.get('mesh_count','')}|{r.get('tri_count','')}|"
            f"{json.dumps(r.get('bbox_m', {}), sort_keys=True)}|"
            f"{','.join(r.get('materials', []))}\n".encode()
        )
    scene_digest = digest.hexdigest()
    ok = all(r["ok"] for r in results)
    report = {
        "tool": "import_check.py",
        "blender_version": bpy.app.version_string,
        "manifest": str(MANIFEST.relative_to(HERE)),
        "assets_checked": len(results),
        "passed": sum(1 for r in results if r["ok"]),
        "ok": ok,
        "scene_digest": scene_digest,
        "results": results,
    }
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    for r in results:
        print(
            f"IMPORT_CHECK {r['id']} ok={r['ok']} objects={r.get('object_count')} "
            f"meshes={r.get('mesh_count')} tris={r.get('tri_count')} "
            f"delta={r.get('tri_delta_percent')}% sha256={r.get('sha256')}"
        )
        for err in r["errors"]:
            print(f"  ERROR {err}")
    print(f"SCENE_DIGEST {scene_digest}")
    print(f"IMPORT_CHECK_RESULT ok={ok} passed={report['passed']}/{report['assets_checked']} exit={0 if ok else 1}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
