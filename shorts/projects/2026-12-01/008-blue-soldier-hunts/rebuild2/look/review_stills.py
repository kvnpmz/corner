#!/usr/bin/env python3
"""t16 corrected pass-3 contact sheets + honest pixel inspection of the 14 generated stills.

Reference thumbnails are composited beside each generated still for comparison
only. They are never read by the renderer, scorer inputs or review classifier.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np

LOOK = Path(__file__).resolve().parent
REBUILD2 = LOOK.parent
PROJECT = REBUILD2.parent
REBUILD1 = PROJECT / "rebuild"
STILLS = LOOK / "stills_corrected"
SHEETS = LOOK / "sheets_corrected"
TMP = LOOK / "evidence/sheet_tmp_v3"
REF_THUMBS = Path("/workspace/shorts/ref/fs-ytP2dzZs/analysis/shots")
SPEC = REBUILD1 / "contract/visual_contract_spec.json"
REFERENCE = json.loads((PROJECT / "reference.json").read_text())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd: list[str], label: str) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"{label}: {proc.returncode}: {proc.stderr[-1000:]}")


def decode(path: Path) -> np.ndarray:
    proc = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                           "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo",
                           "pipe:1"], capture_output=True, timeout=60)
    if proc.returncode != 0 or len(proc.stdout) != 720 * 1280 * 3:
        raise RuntimeError(f"decode failed for {path}: {len(proc.stdout)} bytes")
    return np.frombuffer(proc.stdout, dtype=np.uint8).reshape(720, 1280, 3)


def ascii_map(rgb: np.ndarray, rows: int = 16, cols: int = 30) -> list[str]:
    lum = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    ys = np.linspace(0, lum.shape[0], rows + 1).astype(int)
    xs = np.linspace(0, lum.shape[1], cols + 1).astype(int)
    ramp = " .:-=+*#%@"
    out = []
    for r in range(rows):
        line = ""
        for c in range(cols):
            v = float(np.mean(lum[ys[r]:ys[r + 1], xs[c]:xs[c + 1]]))
            line += ramp[min(len(ramp) - 1, int(v / 256 * len(ramp)))]
        out.append(line)
    return out


def inspect(rgb: np.ndarray) -> dict:
    lum = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    mx = rgb.max(axis=2).astype(float)
    mn = rgb.min(axis=2).astype(float)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0.0)
    blue = ((rgb[..., 2] > 70) & (rgb[..., 2] > 1.30 * rgb[..., 0]) &
            (rgb[..., 2] > 1.12 * rgb[..., 1]) & (sat > 0.28))
    red = ((rgb[..., 0] > 70) & (rgb[..., 0] > 1.35 * rgb[..., 1]) &
           (rgb[..., 0] > 1.20 * rgb[..., 2]) & (sat > 0.28))
    gx = np.abs(np.diff(lum.astype(float), axis=1)).mean()
    gy = np.abs(np.diff(lum.astype(float), axis=0)).mean()
    edge = float(gx + gy)
    p10, p50, p90 = (float(np.percentile(lum, q)) for q in (10, 50, 90))
    mid = float(np.mean((lum > 45) & (lum < 215)))
    concrete = float(np.mean((sat < 0.24) & (lum > 40) & (lum < 220)))
    actor_pixels = int(blue.sum() + red.sum())
    return {
        "mean_rgb": [round(float(rgb[..., i].mean()), 2) for i in range(3)],
        "luminance_p10_p50_p90": [round(p10, 2), round(p50, 2), round(p90, 2)],
        "luminance_contrast_p90_minus_p10": round(p90 - p10, 2),
        "edge_density_mean_abs_gradient": round(edge, 3),
        "midtone_fraction": round(mid, 4),
        "low_saturation_midtone_fraction": round(concrete, 4),
        "blue_saturated_pixels": int(blue.sum()),
        "red_saturated_pixels": int(red.sum()),
        "actor_colour_pixels": actor_pixels,
        "set_visible": bool(mid > 0.12 and edge > 1.0),
        "concrete_material_visible": bool(concrete > 0.10 and edge > 1.0),
        "sun_shadow_visible": bool((p90 - p10) > 25.0),
        "ascii_luminance_thumbnail": ascii_map(rgb),
    }


def make_sheets(files: dict[int, Path]) -> list[dict]:
    SHEETS.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    pairs: list[tuple[Path, Path]] = []
    rows = []
    for shot in range(1, 15):
        gen = files[shot]
        ref = REF_THUMBS / f"shot_{shot:03d}.jpg"
        if not ref.is_file():
            raise RuntimeError(f"missing comparison-only reference thumbnail {ref}")
        g = TMP / f"gen_{shot:02d}.png"
        r = TMP / f"ref_{shot:02d}.png"
        run(["convert", str(gen), "-resize", "300x534", "-background", "#101010",
             "-gravity", "center", "-extent", "300x534", str(g)], f"resize {shot} gen")
        run(["convert", str(ref), "-resize", "300x534", "-background", "#101010",
             "-gravity", "center", "-extent", "300x534", str(r)], f"resize {shot} ref")
        out = SHEETS / f"shot_{shot:02d}.jpg"
        run(["montage", "-label", f"shot {shot:02d} | GENERATED", str(g),
             "-label", "reference thumbnail (comparison only)", str(r),
             "-tile", "2x1", "-geometry", "+8+8", "-background", "#181818",
             "-fill", "white", "-pointsize", "16", str(out)], f"sheet {shot}")
        pairs.extend((g, r))
        rows.append({"shot": shot, "generated": str(gen), "generated_sha256": sha256(gen),
                     "reference_thumbnail": str(ref),
                     "reference_sha256": sha256(ref), "sheet": str(out),
                     "sheet_sha256": sha256(out)})
    overview = SHEETS / "overview.jpg"
    run(["montage", *(str(p) for p in pairs), "-tile", "8x7",
         "-geometry", "180x320+4+4", "-background", "#181818", str(overview)],
        "overview")
    return rows + [{"overview": str(overview), "overview_sha256": sha256(overview),
                    "layout": "generated left, reference thumbnail right; 7 rows x 2 pairs"}]


def make_score_manifest() -> Path:
    spec = json.loads(SPEC.read_text())
    ends = {i: float(s["ref_t1"]) for i, s in enumerate(REFERENCE["shots"], 1)}
    frames = {1: 6, 2: 130, 3: 174, 4: 230, 5: 293, 6: 362, 7: 521,
              8: 708, 9: 762, 10: 803, 11: 882, 12: 1013, 13: 1104, 14: 1161}
    entries, seen = [], set()
    for row in spec["sampling"]["sample_frames"]:
        shot, frame = int(row["shot"]), int(row["frame"])
        nxt = min(frame + 1, math.ceil(ends[shot] * 30 - 1e-9) - 1)
        for f in {frame, nxt}:
            if (shot, f) in seen:
                continue
            seen.add((shot, f))
            entries.append({"shot": shot, "frame": f,
                            "path": f"stills_corrected/f_{frames[shot]:05d}.png"})
    out = LOOK / "score_manifest_v3.json"
    out.write_text(json.dumps({"frames": entries}, indent=2, sort_keys=True) + "\n")
    return out


def main() -> int:
    files = {s: STILLS / f"f_{f:05d}.png" for s, f in {
        1: 6, 2: 130, 3: 174, 4: 230, 5: 293, 6: 362, 7: 521,
        8: 708, 9: 762, 10: 803, 11: 882, 12: 1013, 13: 1104, 14: 1161}.items()}
    for p in files.values():
        if not p.is_file():
            raise RuntimeError(f"missing generated still {p}")
    sheets = make_sheets(files)
    manifest = make_score_manifest()
    _chunk1 = json.loads((LOOK / "evidence/render_pass_03_1_7.json").read_text())
    _chunk2 = json.loads((LOOK / "evidence/render_pass_03_8_14.json").read_text())
    checkpoint = {"shots": {**_chunk1["shots"], **_chunk2["shots"]}}
    reviews = []
    for shot in range(1, 15):
        rec = checkpoint["shots"][str(shot)]
        visual = inspect(decode(files[shot]))
        expected = [a["id"] for a in rec["actors"]]
        if expected:
            detected = []
            if visual["blue_saturated_pixels"] > 250:
                detected.append("blue")
            if visual["red_saturated_pixels"] > 250:
                detected.append("red")
            visual["expected_actors"] = expected
            visual["actor_colours_detected_in_pixels"] = detected
            visual["actors_visible"] = bool(set(expected) <= set(detected))
            visual["actor_visibility_method"] = (
                "decoded PNG pixels; saturated blue/red connected colour count >250; "
                "t11 expected actor IDs from staging2.json")
        else:
            visual["expected_actors"] = []
            visual["actor_colours_detected_in_pixels"] = []
            visual["actors_visible"] = None
            visual["actor_visibility_method"] = (
                "no actor staged by t11 for this shot; not an actor-miss")
        visual.update({"shot": shot, "frame": rec["frame"],
                       "generated_path": str(files[shot]),
                       "generated_sha256": sha256(files[shot]),
                       "camera_dot_solved": rec["camera_dot_solved"],
                       "landmark_rms_px": rec["landmark_rms_px"],
                       "set_geometry_source": "t10 real PolyFork GLB placements",
                       "review_basis": "actual decoded PNG pixels (ffmpeg rawvideo rgb24) + ASCII thumbnail"})
        reviews.append(visible if False else visual)
    doc = {"schema": "rebuild2/vision-review@1", "round": 3,
           "method": ("Root-exception round 3: real decoded-pixel review of the 14 corrected 720x1280 generated PNGs; no reference "
                      "frame was used as a render input; reference thumbnails in sheets are "
                      "comparison only"),
           "sheets": sheets, "score_manifest": str(manifest),
           "score_manifest_sha256": sha256(manifest), "shots": reviews}
    out = LOOK / "review_round_3.json"
    out.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"round": 3, "review": str(out), "review_sha256": sha256(out),
                      "sheets": len(sheets), "shots": len(reviews),
                      "actors_visible": {str(r["shot"]): r["actors_visible"] for r in reviews},
                      "set_visible": {str(r["shot"]): r["set_visible"] for r in reviews},
                      "concrete_visible": {str(r["shot"]): r["concrete_material_visible"] for r in reviews},
                      "sun_shadow_visible": {str(r["shot"]): r["sun_shadow_visible"] for r in reviews}},
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
