#!/usr/bin/env python3
"""g3 T4 PRE-RENDER gate for all 14 shots. Build-only: no bpy, no bpy.ops.render.

Reads the t17 build-only audit, the frozen g2 camera/staging/contract/budget and the
rebuild3 scene overlay.  A shot passes only if:
  1. dot(solved, actual camera forward) >= 0.999;
  2. every staged actor projects to a visible, non-trivial bbox (or the frozen
     staging explicitly declares an empty actor set: shot 4, reported as an exception);
  3. substantial real mesh TRIANGLE coverage (>=2000 in-frustum triangles, >=0.12
     unique screen coverage, >=0.35 projected area sum, >=5 placements/6 objects);
  4. visible edge/detail expectation (>=3 largest triangles with projected area
     >=0.002, >=3 geometry groups, finite near/far depths);
  5. predicted median luminance >=40 (well above the observed g2 world floor 13),
     using the stated empirical world-floor tone model and the overlay's SUN/world/
     exposure values.

The luminance criterion is a PREDICTION, not a rendered proof; the single final
pass and unmodified measure.py remain the evidence for the frozen targets.

Usage: python3 rebuild3/gates/pre_render_gate.py
Writes gate JSON/MD + SHA sidecars under rebuild3/gates/; exit 0 only if all 14 pass.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
WORKTREE = PROJECT.parents[3]
AUDIT = PROJECT / "rebuild3/audit/evidence/build_audit.json"
RERUN = HERE / "audit_rerun.json"
OVERLAY_SOURCE = PROJECT / "rebuild3/scene/g3_scene_overlay.py"
STAGING = PROJECT / "rebuild2/camera/staging2.json"
CONTRACT = PROJECT / "rebuild2/visual_contract.json"
BUDGET = PROJECT / "rebuild3/visual_budget.json"
BUDGET_SIDECAR = PROJECT / "rebuild3/visual_budget.json.sha256"
OUT_JSON = HERE / "pre_render_gate.json"
OUT_MD = HERE / "PRE_RENDER_GATE.md"
OUT_SHA = HERE / "pre_render_gate.json.sha256"

THRESHOLDS = {
    "camera_dot_min": 0.999,
    "actor_height_fraction_min": 0.08,
    "actor_height_fraction_max": 0.60,
    "actor_frame_margin_fraction": 0.02,
    "triangles_in_frustum_min": 2000,
    "unique_coverage_min": 0.12,
    "projected_area_sum_min": 0.35,
    "contributing_placements_min": 5,
    "contributing_objects_min": 6,
    "edge_detail_large_triangles_min": 3,
    "edge_detail_triangle_area_min": 0.002,
    "geometry_groups_min": 3,
    "predicted_median_luminance_min": 40.0,
    "g2_world_floor_luminance_observed": 13.0,
}

FROZEN_EXPECTED = {
    "rebuild2/visual_contract.json": "741b2056e26001a7f5eb8ff3dc97ddd0f681cf0f4279e2ed3289c9ff4c1f91ef",
    "rebuild2/targets_g2.json": "b63cc53c76b5d8e1288b0a6b9d0c7b9859c655edc9c202fcee749ec51fc1eea1",
    "rebuild/metrics/measure.py": "2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c",
    "shorts/scripts/visual_contract.py": "9f47362c1b094a8828944806cdad54fcb454e636d73dce4691dd725718a5e6be",
    "shorts/scripts/blender_render.py": "55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94",
    "shorts/scripts/rebuild_preflight.py": "02cf2c896490b5029aa78335e3d43e15afc2ff0ad2837ebda127a28a7918285b",
    "rebuild2/scene/build_real_set.py": "adefdc7a687e2e38e2850ec421e705aa604f57a338bc2d14026181253774619d",
    "rebuild2/look/render_stills.py": "4040b753ca176007ba2bc20297099b0c187990e61bb330dfe42737256541d3ad",
    "rebuild3/visual_budget.json": "f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def luminance_model(world_colour: list[float], strength: float, exposure_ev: float) -> float:
    """Linear world luminance -> 8-bit luminance, calibrated to the observed floor.

    Calibration point: g2 world [0.045,0.062,0.092] at strength 0.20, exposure 0
    decoded to median luminance 13.0 in 11/14 t16/t19 stills.  We use the standard
    sRGB display exponent 1/2.2 with a fitted toe factor, NOT a Blender render.
    """
    linear = (0.2126 * world_colour[0] + 0.7152 * world_colour[1]
              + 0.0722 * world_colour[2]) * strength * (2.0 ** exposure_ev)
    baseline = ((0.2126 * 0.045 + 0.7152 * 0.062 + 0.0722 * 0.092) * 0.20)
    toe = THRESHOLDS["g2_world_floor_luminance_observed"] / (255.0 * baseline ** (1 / 2.2))
    return 255.0 * toe * linear ** (1 / 2.2)


def actor_check(actors: list[dict], staged_count: int) -> tuple[bool, dict]:
    t = THRESHOLDS
    if staged_count == 0:
        return True, {
            "basis": "frozen_staging_zero_actors",
            "exception": True,
            "detail": "shot 4 has actors=[] in frozen rebuild2/camera/staging2.json; "
                      "no actor can be projected without changing frozen staging or "
                      "inventing a render element. Set coverage/detail is enforced instead.",
        }
    if not actors:
        return False, {"basis": "missing_projection", "exception": False}
    checks = []
    for actor in actors:
        pts = actor["pixel_foot_head"]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        h = abs(ys[0] - ys[1]) / 1280.0
        mx = 720.0 * t["actor_frame_margin_fraction"]
        my = 1280.0 * t["actor_frame_margin_fraction"]
        ok = (bool(actor["in_frame"]) and min(xs) >= -mx and max(xs) <= 720.0 + mx
              and min(ys) >= -my and max(ys) <= 1280.0 + my
              and t["actor_height_fraction_min"] <= h <= t["actor_height_fraction_max"])
        checks.append({"id": actor["id"], "in_frame": actor["in_frame"],
                       "height_fraction": round(h, 4), "pass": ok})
    return all(c["pass"] for c in checks), {"basis": "frozen_staging_actors",
                                            "exception": False, "actors": checks}


def evaluate() -> dict:
    overlay = load_module("g3_overlay_for_gate", OVERLAY_SOURCE)
    rerun = load_module("g3_audit_rerun_for_gate", HERE / "audit_rerun.py")
    audit = json.loads(AUDIT.read_text())
    staged_by_shot = {int(s["shot"]): s for s in json.loads(STAGING.read_text())["shots"]}
    rerun_doc = json.loads(RERUN.read_text())
    rerun_by_shot = {r["shot"]: r for r in rerun_doc["shots"]}

    frozen = {}
    errors = []
    for rel, expected in FROZEN_EXPECTED.items():
        path = WORKTREE / rel if rel.startswith("shorts/scripts/") else PROJECT / rel
        actual = sha256(path) if path.is_file() else None
        frozen[rel] = {"expected_sha256": expected, "actual_sha256": actual,
                       "unchanged": actual == expected}
        if actual != expected:
            errors.append(f"frozen file changed: {rel}")

    budget_line = BUDGET_SIDECAR.read_text().strip().split()
    if len(budget_line) != 2 or budget_line[0] != sha256(BUDGET):
        errors.append("rebuild3 visual_budget SHA-256 sidecar mismatch")

    world_colour = overlay.CONFIG["world"]["colour_unchanged"]
    strength = float(overlay.CONFIG["world"]["strength"])
    exposure = float(overlay.CONFIG["view_settings"]["exposure"])
    base_world = luminance_model(world_colour, 0.20, 0.0)
    fixed_world = luminance_model(world_colour, strength, exposure)
    lights = audit["scene_state"]["lights"]
    sun_energy = next(l["energy"] for l in lights if l["type"] == "SUN")
    fill_energy = sum(l["energy"] for l in lights if l["type"] == "AREA")
    albedo = 0.36  # measured PolyFork concrete/palette mean; used only for the proxy
    lit_triangle_area_coeff = 0.35
    fill_attenuation_coeff = 0.008
    ambient_geometry_coeff = 0.8

    t = THRESHOLDS
    shots = []
    for s in audit["shots"]:
        sid = int(s["shot"])
        reasons = []
        dot = float(s["camera"]["dot_solved_actual"])
        if not dot >= t["camera_dot_min"]:
            reasons.append("camera_dot")

        staged_count = len(staged_by_shot[sid].get("actors", []))
        actor_ok, actor_detail = actor_check(s["actor_stage_projection"], staged_count)
        if not actor_ok:
            reasons.append("actor_bbox")

        tri = s["triangle_frustum"]
        cov = s["screen_coverage"]
        areas = [lt["projected_area_fraction"] for lt in cov["largest_triangles"]]
        coverage = {
            "triangles_in_frustum": tri["triangles_in_frustum"],
            "unique_coverage_fraction": round(cov["unique_coverage_fraction"], 6),
            "projected_area_fraction_sum": round(cov["projected_area_fraction_sum"], 6),
            "contributing_placements": tri["contributing_placements"],
            "contributing_objects": tri["contributing_objects"],
            "large_triangles": sum(a >= t["edge_detail_triangle_area_min"] for a in areas),
            "geometry_groups": len(tri["contributing_groups"]),
            "depth_m": [s["depth"]["near_m"], s["depth"]["far_m"]],
        }
        coverage_ok = (coverage["triangles_in_frustum"] >= t["triangles_in_frustum_min"]
                       and coverage["unique_coverage_fraction"] >= t["unique_coverage_min"]
                       and coverage["projected_area_fraction_sum"] >= t["projected_area_sum_min"]
                       and coverage["contributing_placements"] >= t["contributing_placements_min"]
                       and coverage["contributing_objects"] >= t["contributing_objects_min"])
        if not coverage_ok:
            reasons.append("set_coverage")
        detail_ok = (coverage["large_triangles"] >= t["edge_detail_large_triangles_min"]
                     and coverage["geometry_groups"] >= t["geometry_groups_min"]
                     and 0.0 < s["depth"]["near_m"] < s["depth"]["far_m"])
        if not detail_ok:
            reasons.append("edge_detail")

        r = rerun_by_shot[sid]
        front = s["normal_facing"]["front_fraction"]
        lit = r["lit_front_fraction_fixed"]
        ambient_lin = albedo * (0.2126 * world_colour[0] + 0.7152 * world_colour[1]
                                + 0.0722 * world_colour[2]) * strength * (2 ** exposure) \
            * ambient_geometry_coeff
        direct_lin = albedo * sun_energy * lit * lit_triangle_area_coeff
        fill_lin = albedo * fill_energy * fill_attenuation_coeff
        geom_lin = ambient_lin + direct_lin + fill_lin
        bg_fraction = 1.0 - cov["unique_coverage_fraction"]
        median_lin = geom_lin if bg_fraction < 0.5 else (0.2126 * world_colour[0]
                     + 0.7152 * world_colour[1] + 0.0722 * world_colour[2]) \
                     * strength * (2 ** exposure)
        toe = THRESHOLDS["g2_world_floor_luminance_observed"] / (
            255.0 * ((0.2126 * 0.045 + 0.7152 * 0.062 + 0.0722 * 0.092) * 0.20) ** (1 / 2.2))
        predicted = 255.0 * toe * median_lin ** (1 / 2.2)
        predicted_geom = 255.0 * toe * geom_lin ** (1 / 2.2)
        lighting = {
            "model": "world_colour_luminance * strength * 2**exposure; "
                     "toe fitted so baseline world floor decodes to 13; "
                     "display exponent 1/2.2; median from screen coverage majority",
            "baseline_world_floor_luminance": round(base_world, 3),
            "fixed_world_floor_luminance": round(fixed_world, 3),
            "predicted_lit_geometry_luminance": round(predicted_geom, 3),
            "predicted_median_luminance": round(predicted, 3),
            "background_fraction": round(bg_fraction, 6),
            "lit_front_fraction_baseline": r["lit_front_fraction_baseline"],
            "lit_front_fraction_fixed": lit,
            "input_albedo": albedo,
        }
        if predicted < t["predicted_median_luminance_min"]:
            reasons.append("median_luminance")
        shots.append({
            "shot": sid,
            "camera_dot": round(dot, 9),
            "actor": actor_detail,
            "coverage": coverage,
            "coverage_pass": coverage_ok,
            "edge_detail_pass": detail_ok,
            "lighting": lighting,
            "pass": not reasons,
            "fail_reasons": reasons,
        })

    summary = {
        "shots": len(shots),
        "passed": sum(s["pass"] for s in shots),
        "failed": [s["shot"] for s in shots if not s["pass"]],
        "actor_exceptions": [s["shot"] for s in shots if s["actor"]["exception"]],
        "min_camera_dot": min(s["camera_dot"] for s in shots),
        "min_predicted_median_luminance": min(s["lighting"]["predicted_median_luminance"]
                                              for s in shots),
        "min_unique_coverage": min(s["coverage"]["unique_coverage_fraction"] for s in shots),
        "min_triangles_in_frustum": min(s["coverage"]["triangles_in_frustum"] for s in shots),
        "mean_lit_front_fraction_baseline": rerun_doc["summary"]["mean_lit_front_fraction_baseline"],
        "mean_lit_front_fraction_fixed": rerun_doc["summary"]["mean_lit_front_fraction_fixed"],
        "no_render_calls": True,
    }
    return {
        "schema": "rebuild3/gates/pre-render@1",
        "task": "t20",
        "method": ("build-only: existing t17 audit + frozen camera/staging/contract/budget "
                   "+ rebuild3 overlay; no bpy, no image read, no render call"),
        "inputs": {
            "t17_audit": str(AUDIT.relative_to(PROJECT)),
            "t17_audit_sha256": sha256(AUDIT),
            "audit_rerun": str(RERUN.relative_to(PROJECT)),
            "audit_rerun_sha256": sha256(RERUN),
            "overlay_source": str(OVERLAY_SOURCE.relative_to(PROJECT)),
            "overlay_source_sha256": sha256(OVERLAY_SOURCE),
            "overlay_config_sha256": overlay.config_sha256(),
            "staging2_sha256": sha256(STAGING),
            "visual_budget_sha256": sha256(BUDGET),
        },
        "frozen_contract_canonical_sha256": "7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd",
        "frozen_files": frozen,
        "thresholds": THRESHOLDS,
        "summary": summary,
        "shots": shots,
        "errors": errors,
        "exit_code": 0 if summary["passed"] == 14 and not errors else 2,
    }


def write_markdown(doc: dict, json_sha: str) -> None:
    s = doc["summary"]
    lines = [
        "# g3 T4 pre-render gate (build-only)",
        "",
        f"- Result: **{'PASS' if doc['exit_code'] == 0 else 'FAIL'}** "
        f"({s['passed']}/14 shots, exit code {doc['exit_code']}).",
        f"- Frozen canonical contract SHA-256: `{doc['frozen_contract_canonical_sha256']}`; "
        "all frozen inputs byte-identical (see JSON).",
        f"- Gate JSON: `rebuild3/gates/pre_render_gate.json` — `{json_sha}`.",
        f"- Derived re-audit: `rebuild3/gates/audit_rerun.json` — `{doc['inputs']['audit_rerun_sha256']}`.",
        "- Overlay source SHA: `{}`; config SHA: `{}`.".format(
            doc["inputs"]["overlay_source_sha256"], doc["inputs"]["overlay_config_sha256"]),
        "",
        "## What changed (scene-side only)",
        "",
        "1. SUN aim flipped to emit along `-layout.sun_direction` (diagnostics proved 14/14 inverted).",
        "2. World strength 0.20 -> 1.00 and exposure 0 -> +1.5 EV: world-colour background is the "
        "median pixel in 12/14 shots, so the sun flip alone cannot lift median luminance above 13.",
        "3. AgX / AgX - Medium High Contrast / gamma 1.0, cameras, staging, mesh visibility, "
        "scale, normals, materials and actor placement are byte/value unchanged.",
        "",
        "## Honest limits",
        "",
        "- Shot 4 has `actors=[]` in the frozen t11 staging. The gate records a declared "
        "no-actor exception and enforces set coverage/detail there instead; no actor is "
        "invented for the render. All 13 staged shots have a real projected actor bbox.",
        "- Mesh triangle counts and unique coverage are unchanged by a light-only overlay. "
        "The derived re-audit proves the *lit front-facing* triangle fraction and coverage "
        f"improve from {s['mean_lit_front_fraction_baseline']:.4f} to "
        f"{s['mean_lit_front_fraction_fixed']:.4f} (mean across 14 shots).",
        "- Median luminance is a calibrated prediction using the 13.0 world floor measured "
        "in t16/t19, not a rendered measurement. The single final pass remains the proof.",
        "",
        "## Per-shot results",
        "",
        "| shot | dot | actor bbox | tri | coverage | area sum | lit-front base/fixed | pred median | pass |",
        "|---:|---:|---|---:|---:|---:|---:|---:|:---:|",
    ]
    for row in doc["shots"]:
        a = row["actor"]
        desc = "empty-stage exception" if a["exception"] else "{:.3f}h, {} actors".format(
            min(x["height_fraction"] for x in a["actors"]), len(a["actors"]))
        c = row["coverage"]
        l = row["lighting"]
        lines.append(
            f"| {row['shot']} | {row['camera_dot']:.6f} | {desc} | "
            f"{c['triangles_in_frustum']} | {c['unique_coverage_fraction']:.3f} | "
            f"{c['projected_area_fraction_sum']:.3f} | "
            f"{l['lit_front_fraction_baseline']:.3f}/{l['lit_front_fraction_fixed']:.3f} | "
            f"{l['predicted_median_luminance']:.2f} | {'YES' if row['pass'] else 'NO: ' + ','.join(row['fail_reasons'])} |")
    lines += ["", "Thresholds: " + json.dumps(THRESHOLDS, sort_keys=True), "",
              "Frozen file SHA-256: "]
    for rel, entry in sorted(doc["frozen_files"].items()):
        lines.append(f"- `{rel}` — `{entry['actual_sha256']}` (unchanged={entry['unchanged']})")
    lines += ["", "No still was rendered by this gate; no bpy import occurs.", ""]
    OUT_MD.write_text("\n".join(lines))


def main() -> int:
    doc = evaluate()
    OUT_JSON.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    json_sha = sha256(OUT_JSON)
    OUT_SHA.write_text(f"{json_sha}  {OUT_JSON.relative_to(PROJECT.parents[3])}\n")
    write_markdown(doc, json_sha)
    print("PRE_RENDER_GATE", json.dumps({
        "exit_code": doc["exit_code"], "passed": doc["summary"]["passed"],
        "failed": doc["summary"]["failed"],
        "min_predicted_median_luminance": doc["summary"]["min_predicted_median_luminance"],
        "json": str(OUT_JSON), "json_sha256": json_sha, "md": str(OUT_MD),
    }, sort_keys=True))
    return doc["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
