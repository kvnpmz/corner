#!/usr/bin/env python3
"""Quantify PolyFork stair-run geometry vs the frozen reference layout anchors.

Read-only: layout.json is NOT edited.  Writes stair_discrepancy.json evidence.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYOUT = HERE.parent / "scene" / "layout.json"
MANIFEST = HERE / "polyfork" / "manifest.json"
OUT = HERE / "stair_discrepancy.json"


def pct(source: float, reference: float) -> float:
    return round((source - reference) / reference * 100.0, 4)


def v(node: dict) -> float:
    return float(node["value"])


def main() -> int:
    layout = json.loads(LAYOUT.read_text())
    stair = layout["stair"]
    manifest = json.loads(MANIFEST.read_text())
    asset = next(a for a in manifest["assets"] if a["id"] == "sanctuary-stair-run-0a2120")

    steps = 20
    source_rise_total = 3.0                       # PolyFork description / SETUP.md
    source_run_total = 8.0                        # PolyFork description and measured bbox Y
    source_rise_step = source_rise_total / steps
    source_going_step = source_run_total / steps
    ref_treads = v(stair["tread_count"])
    ref_rise_step = v(stair["rise"])
    ref_going_step = v(stair["going"])
    ref_rise_total = v(stair["total_rise"])
    ref_run_total = round(ref_treads * ref_going_step, 6)

    report = {
        "source": {
            "asset_id": asset["id"],
            "steps": steps,
            "rise_total_m": source_rise_total,
            "run_total_m": source_run_total,
            "rise_per_step_m": source_rise_step,
            "going_per_step_m": source_going_step,
            "measured_bbox_m_z_up": asset["bbox_m"],
            "bbox_height_m": asset["bbox_m"]["size"][2],
            "bbox_height_note": "3.45 m includes stringer/landing above the 3.0 m walkable rise",
            "source_units_up": "metres, Y-up at source; measured after glTF import as Z-up",
        },
        "reference_layout": {
            "file": str(LAYOUT.relative_to(HERE.parent.parent)),
            "treads": ref_treads,
            "rise_per_step_m": ref_rise_step,
            "going_per_step_m": ref_going_step,
            "total_rise_m": ref_rise_total,
            "total_run_m": ref_run_total,
            "rise_over_going": v(stair["rise_over_going"]),
        },
        "discrepancy_percent_source_minus_reference": {
            "step_count": pct(steps, ref_treads),
            "rise_per_step": pct(source_rise_step, ref_rise_step),
            "going_per_step": pct(source_going_step, ref_going_step),
            "total_rise": pct(source_rise_total, ref_rise_total),
            "total_run": pct(source_run_total, ref_run_total),
            "bbox_height": pct(asset["bbox_m"]["size"][2], ref_rise_total),
        },
        "scale_to_match_reference": {
            "uniform_scale_for_rise": round(ref_rise_total / source_rise_total, 6),
            "uniform_scale_for_run": round(ref_run_total / source_run_total, 6),
            "nonuniform_z_scale_for_rise": round(ref_rise_total / source_rise_total, 6),
            "nonuniform_y_run_scale_for_run": round(ref_run_total / source_run_total, 6),
            "note": "No single uniform scale matches both: rise wants x1.418, run wants x0.3545. Asset has 20 small 0.15/0.40 steps; reference wants 5 large 0.8508/0.5672 treads.",
        },
        "verdict": {
            "winning_anchor": "scene/layout.json stair anchors (rise=0.8508 m, going=0.5672 m, 5 treads, total_rise=4.254 m)",
            "reason": "layout.json is derived from the reference wireboard and is consumed by the frozen contract and camera solve; the PolyFork stair is a detail source, not the dimensional authority. Rebuild the visible stair to the layout anchors (5 treads) or use the asset only for off-path set dressing.",
            "frozen_files_edited": False,
        },
    }
    OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    for k, val in report["discrepancy_percent_source_minus_reference"].items():
        print(f"{k}: {val:+.4f}% (source - reference)/reference")
    print(f"verdict: {report['verdict']['winning_anchor']}")
    print(f"evidence: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
