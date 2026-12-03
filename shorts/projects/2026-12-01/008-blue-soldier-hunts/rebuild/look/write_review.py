#!/usr/bin/env python3
"""Write image-based review round JSON from the single rendered still set."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

P = Path(__file__).resolve().parent
M = json.loads((P / "latest_metrics.json").read_text())
VI = json.loads((P / "vision_inspection.json").read_text())
PRE = json.loads((P / "preflight_zero_render.json").read_text())
TARGETS = json.loads((P.parent / "visual_contract.v3.json").read_text())["targets"]
FRAMES = [r["render_frame"] for r in PRE["rows"]]

OBS = {
 1: "Uniform blue-black void with one faint diagonal bright wedge at lower left; no treads/nosing, landing edge, actor or hard upper-right shadow. Reference is a bright tan stair/actor composition.",
 2: "Dark field with a faint triangular wedge and a tiny bright vertical sliver near centre-left; no recognisable whip blur, cover face or actor silhouette. Reference thumbnail is bright tan with a small moving figure.",
 3: "Almost entirely flat blue-black; no red crouching actor at the stair foot and no cover block behind it. Reference is bright concrete/tan with a small red silhouette.",
 4: "Flat dark frame except a thin bright diagonal at bottom-left; stair treads, risers and nosing are not readable. Reference is a close bright stair push-in.",
 5: "Uniform dark void; creeping blue actor, soffit and stair landings are absent at 1 s glance. Reference shows a lit tan stair/soffit with the blue figure.",
 6: "Uniform dark void; recessed doorway, jambs/lintel and laser-line composition are not visible. Reference is dark but shows a lit doorway recess.",
 7: "Uniform dark void; neither red corner, blue run nor grey wall cut reads. Preflight's out-of-frame red actor persists; reference is a bright multi-cut sequence.",
 8: "Uniform dark void; no cover block behind the actor and no tan/grey material separation. Preflight's 1018 px blue actor is not visible as a coherent silhouette. Reference shows red behind cover.",
 9: "Dark field with one bright wall-like patch at right; whip back to stairs is not readable. Reference is a bright stair/stage transition.",
 10: "Uniform dark void; roof push-in, parapet top and cast shadow are absent. Reference is a bright high-angle roof composition.",
 11: "Uniform dark void; no blue aim silhouette, red below or parapet track. Reference shows a lit roof aim with both figures.",
 12: "Uniform dark void; no blue run along parapet and no cover recession. Reference shows a bright parapet track with readable silhouettes.",
 13: "Uniform dark void; no leap/fall silhouette and no upper-right hard shadow. Reference shows a tan leap composition.",
 14: "Uniform dark void; no doorway explosion/flash and no thrown-back red figure. Reference is a bright tan flash/push-in.",
}
COMMON = ("Material variation, procedural concrete detail, contact shadows and hard upper-right sun "
          "are not visible in the generated frame. Thumbnail read fails: the frame is ~100% "
          "dark blue world background (mean RGB ~8/14/21) versus a bright tan/grey reference.")
per_shot = []
for i, f in enumerate(FRAMES, 1):
    s = next(x for x in M["per_shot"] if int(x["shot"]) == i)
    obs = next(x for x in VI["shots"] if int(x["shot"]) == i)
    per_shot.append({
        "shot": i, "render_frame": f,
        "still": str(P / f"stills_v3/f_{f:05d}.png"),
        "still_sha256": hashlib.sha256((P / f"stills_v3/f_{f:05d}.png").read_bytes()).hexdigest(),
        "sheet": str(P / f"sheets/shot_{i:02d}.jpg"),
        "what_you_see": OBS[i],
        "generated_colour_stats": obs["generated_stats"],
        "reference_colour_stats_comparison_only": obs["reference_stats"],
        "metrics": {"ssim_min": s["ssim_min"], "edge_agreement_min": s["edge_agreement_min"],
                    "actor_iou_min": s["actor_iou_min"], "thumbnail_min": s["thumbnail_min"],
                    "edge_ratio_sample_min": s["edge_ratio_sample_min"],
                    "mean_gradient_ratio": s["mean_gradient_ratio"]},
        "frozen_targets": {"ssim_min": TARGETS[f"shot_{i:02d}_ssim_min"],
                           "edge_min": TARGETS[f"shot_{i:02d}_edge_agreement_min"],
                           "actor_iou_min": TARGETS[f"shot_{i:02d}_actor_iou_min"],
                           "thumbnail_min": TARGETS[f"shot_{i:02d}_thumbnail_min"]},
        "pass": False,
        "failure_reason": "observed frame is essentially empty world background; all frozen per-shot SSIM/edge/IoU/thumbnail targets missed",
    })
doc = {
    "round": 1, "max_rounds": 3, "still_passes_used": 5, "images_reviewed": len(FRAMES),
    "review_method": ("Opened all 14 rendered stills and their per-shot comparison sheets beside "
                      "reference thumbnails via ImageMagick pixel decode, auto-level luminance maps "
                      "and colour histograms. Reference thumbnails were comparison only, never render inputs."),
    "overall_what_you_see": COMMON,
    "measure_score_exit_code": 2,
    "overall_metrics": {k: M["helper_metrics"][k] for k in (
        "overall_ssim", "overall_edge", "overall_actor_iou", "overall_chroma",
        "overall_thumbnail", "per_shot_min_ssim", "per_shot_min_edge")},
    "frozen_overall_targets": {"overall_ssim": 0.55, "overall_edge": 0.8, "overall_actor_iou": 0.45,
                               "overall_chroma": 0.82, "overall_thumbnail": 0.6,
                               "per_shot_min_ssim": 0.45, "per_shot_min_edge": 0.6},
    "per_shot": per_shot,
    "verdict": "HOLD — 0/14 shots pass on image evidence and frozen metrics",
    "known_structural_causes": [
        "t5 cameras look toward +Y (shot 1 forward ~[-0.388,+0.870,-0.305]) while the built courtyard occupies y=-6.077..0; most shots see empty world background.",
        "shot 7 red actor preflight out-of-frame and shot 8 blue actor 1018 px persist.",
        "shot 2->3 whip continuity 9.113 m from the mandatory t5 shot-3 override remains a staging exception.",
    ],
}
(P / "review_round_1.json").write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
print(json.dumps({"round": 1, "shots": len(per_shot), "passing": sum(1 for x in per_shot if x["pass"])}, indent=2))
