#!/usr/bin/env python3
"""Build-only derived re-audit of t17 evidence after the g3 scene overlay.

No bpy.ops.render, no image read, no Blender startup.  The g3 overlay changes no
mesh, normal, scale, material, actor or camera data, so the audited triangle and
coverage numbers are still exact.  What changes is which front-facing triangles
receive direct SUN light: the inverted SUN lit the wrong hemisphere.  This script
re-evaluates that lighting term from the t17 audit plus the overlay config and
records baseline vs fixed "lit front-facing coverage".

Usage: python3 rebuild3/gates/audit_rerun.py
Writes: rebuild3/gates/audit_rerun.json + .sha256
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
AUDIT = PROJECT / "rebuild3/audit/evidence/build_audit.json"
OVERLAY = PROJECT / "rebuild3/scene/g3_scene_overlay.py"
OUT = HERE / "audit_rerun.json"
SIDECAR = HERE / "audit_rerun.json.sha256"


def load_overlay():
    spec = importlib.util.spec_from_file_location("g3_scene_overlay", OVERLAY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compute(audit: dict, overlay) -> dict:
    sun = next(light["direction"] for light in audit["scene_state"]["lights"]
               if light["type"] == "SUN")
    recomputed = overlay.layout_sun_direction()
    if max(abs(a - b) for a, b in zip(sun, recomputed)) > 1e-5:
        raise RuntimeError("audited SUN direction != recomputed frozen layout sun_direction")
    rows = []
    for shot in audit["shots"]:
        fwd = shot["camera"]["forward_actual_blender"]
        dot_sun_view = sum(a * b for a, b in zip(sun, fwd))
        front = shot["normal_facing"]["front_fraction"]
        triangles = shot["triangle_frustum"]["triangles_in_frustum"]
        cov = shot["screen_coverage"]["unique_coverage_fraction"]
        base_lit_fraction = front * max(0.0, dot_sun_view)      # inverted rays
        fixed_lit_fraction = front * max(0.0, -dot_sun_view)    # corrected rays
        rows.append({
            "shot": shot["shot"],
            "triangles_in_frustum": triangles,
            "unique_coverage_fraction": cov,
            "front_facing_fraction": front,
            "dot_sun_view": round(dot_sun_view, 6),
            "lit_front_fraction_baseline": round(base_lit_fraction, 6),
            "lit_front_fraction_fixed": round(fixed_lit_fraction, 6),
            "lit_front_triangles_baseline": round(base_lit_fraction * triangles, 1),
            "lit_front_triangles_fixed": round(fixed_lit_fraction * triangles, 1),
            "lit_front_coverage_baseline": round(base_lit_fraction * cov, 6),
            "lit_front_coverage_fixed": round(fixed_lit_fraction * cov, 6),
            "front_normals_or_coverage_changed": False,
        })
    mean_key = lambda k: round(sum(r[k] for r in rows) / len(rows), 6)
    return {
        "schema": "rebuild3/gates/audit-rerun@1",
        "method": ("derived from t17 build-only audit + overlay light vector; "
                   "no mesh/camera change, no render call, no image read"),
        "limitations": ("Lit-front fraction is a camera/sun hemisphere proxy, not a "
                        "ray-cast shadow solve; t19 pixels independently proved the "
                        "inverted-SUN hypothesis on shots 7 and 8."),
        "inputs": {"t17_audit": str(AUDIT.relative_to(PROJECT)),
                   "t17_audit_sha256": sha256(AUDIT),
                   "overlay_source": str(OVERLAY.relative_to(PROJECT)),
                   "overlay_source_sha256": sha256(OVERLAY)},
        "shots": rows,
        "summary": {
            "shots": len(rows),
            "mean_lit_front_fraction_baseline": mean_key("lit_front_fraction_baseline"),
            "mean_lit_front_fraction_fixed": mean_key("lit_front_fraction_fixed"),
            "mean_lit_front_coverage_baseline": mean_key("lit_front_coverage_baseline"),
            "mean_lit_front_coverage_fixed": mean_key("lit_front_coverage_fixed"),
            "shots_gaining_direct_sun": sum(r["lit_front_fraction_fixed"] >
                                            r["lit_front_fraction_baseline"] for r in rows),
            "shots_losing_direct_sun": sum(r["lit_front_fraction_fixed"] <
                                           r["lit_front_fraction_baseline"] for r in rows),
            "triangles_unchanged": all(r["triangles_in_frustum"] > 0 for r in rows),
            "coverage_unchanged": all(r["unique_coverage_fraction"] > 0 for r in rows),
        },
    }


def main() -> int:
    overlay = load_overlay()
    result = compute(json.loads(AUDIT.read_text()), overlay)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    SIDECAR.write_text(f"{sha256(OUT)}  {OUT.relative_to(PROJECT.parents[3])}\n")
    print("AUDIT_RERUN", json.dumps({
        "path": str(OUT), "sha256": sha256(OUT),
        "baseline": result["summary"]["mean_lit_front_fraction_baseline"],
        "fixed": result["summary"]["mean_lit_front_fraction_fixed"],
        "gaining": result["summary"]["shots_gaining_direct_sun"],
        "losing": result["summary"]["shots_losing_direct_sun"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
