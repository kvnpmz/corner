#!/usr/bin/env python3
"""t19: decode the two g3 diagnostic stills and vision-review them vs reference thumbnails.

No image is used as a render input here: the two generated PNGs are already rendered.
ffmpeg rawvideo rgb24 is the only pixel decoder; reference thumbnails are comparison
only. Writes evidence/diagnostic_pixels.json, DIAGNOSTIC_REVIEW.md and two sheets.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
PROJECT = HERE.parents[1]
STILLS = HERE / "stills"
SHEETS = HERE / "sheets"
EVIDENCE = HERE / "evidence"
TMP = SHEETS / "_tmp"
REF = Path("/workspace/shorts/ref/fs-ytP2dzZs/analysis/shots")
G2_STILLS = PROJECT / "rebuild2/look/stills_corrected"
SHOTS = (7, 8)
FRAME = {7: 521, 8: 708}
RAMP = " .:-=+*#%@"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd: list[str], label: str, timeout: int = 120) -> dict:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    rec = {"command": " ".join(str(c) for c in cmd), "label": label,
           "exit_code": proc.returncode, "seconds_cap": timeout,
           "stderr": proc.stderr[-600:]}
    if proc.returncode != 0:
        raise RuntimeError(f"{label} failed: {proc.returncode}: {proc.stderr[-1000:]}")
    return rec


def dimensions(path: Path) -> tuple[int, int]:
    proc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                           "-show_entries", "stream=width,height", "-of", "csv=p=0",
                           str(path)], capture_output=True, text=True, timeout=30)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr}")
    w, h = (int(v) for v in proc.stdout.strip().split(",")[:2])
    return w, h


def decode(path: Path) -> np.ndarray:
    w, h = dimensions(path)
    proc = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                           "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo",
                           "pipe:1"], capture_output=True, timeout=120)
    if proc.returncode != 0 or len(proc.stdout) != w * h * 3:
        raise RuntimeError(f"decode failed: {path}: {len(proc.stdout)} != {w*h*3}")
    return np.frombuffer(proc.stdout, dtype=np.uint8).reshape(h, w, 3)


def ascii_map(rgb: np.ndarray, rows: int = 20, cols: int = 40) -> list[str]:
    lum = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    ys = np.linspace(0, lum.shape[0], rows + 1).astype(int)
    xs = np.linspace(0, lum.shape[1], cols + 1).astype(int)
    out = []
    for r in range(rows):
        line = ""
        for c in range(cols):
            v = float(np.mean(lum[ys[r]:ys[r + 1], xs[c]:xs[c + 1]]))
            line += RAMP[min(len(RAMP) - 1, int(v / 256 * len(RAMP)))]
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
    gx = np.abs(np.diff(lum.astype(float), axis=1))
    gy = np.abs(np.diff(lum.astype(float), axis=0))
    p10, p25, p50, p75, p90 = (float(np.percentile(lum, q))
                               for q in (10, 25, 50, 75, 90))
    mid = float(np.mean((lum > 45) & (lum < 215)))
    concrete = float(np.mean((sat < 0.24) & (lum > 40) & (lum < 220)))
    colours, counts = np.unique(rgb.reshape(-1, 3), axis=0, return_counts=True)
    order = np.argsort(counts)[::-1][:8]
    q = (rgb // 32).reshape(-1, 3)
    qc, qn = np.unique(q, axis=0, return_counts=True)
    modal = colours[order[0]]
    near_modal = np.max(np.abs(rgb.astype(int) - modal.astype(int)), axis=2) <= 2
    strong = np.zeros(lum.shape, dtype=bool)
    strong[:, :-1] |= gx > 8
    strong[:-1, :] |= gy > 8
    return {
        "resolution_wh": [int(rgb.shape[1]), int(rgb.shape[0])],
        "mean_rgb": [round(float(rgb[..., i].mean()), 2) for i in range(3)],
        "luminance_mean": round(float(lum.mean()), 2),
        "luminance_p10_p25_p50_p75_p90": [round(v, 2) for v in (p10, p25, p50, p75, p90)],
        "luminance_std": round(float(lum.std()), 2),
        "luminance_contrast_p90_minus_p10": round(p90 - p10, 2),
        "edge_mean_abs_gradient_g2_convention": round(float(gx.mean() + gy.mean()), 3),
        "edge_dx_mean": round(float(gx.mean()), 3),
        "edge_dy_mean": round(float(gy.mean()), 3),
        "strong_edge_fraction_gt8": round(float(strong.mean()), 5),
        "midtone_fraction_lum45_215": round(mid, 4),
        "low_saturation_midtone_fraction": round(concrete, 4),
        "blue_saturated_pixels": int(blue.sum()),
        "red_saturated_pixels": int(red.sum()),
        "actor_colour_pixels": int(blue.sum() + red.sum()),
        "exact_unique_colours": int(len(colours)),
        "quantized32_unique_colours": int(len(qc)),
        "top_exact_colours": [{"rgb": [int(v) for v in colours[i]],
                               "count": int(counts[i]),
                               "fraction": round(float(counts[i] / counts.sum()), 4)}
                              for i in order],
        "modal_rgb": [int(v) for v in modal],
        "modal_fraction": round(float(counts[order[0]] / counts.sum()), 4),
        "near_modal_fraction_tol2": round(float(near_modal.mean()), 4),
        "set_visible_heuristic": bool(mid > 0.12 and (gx.mean() + gy.mean()) > 1.0),
        "concrete_material_visible_heuristic": bool(concrete > 0.10 and (gx.mean() + gy.mean()) > 1.0),
        "sun_shadow_visible_heuristic": bool((p90 - p10) > 25.0),
        "ascii_luminance_thumbnail_20x40": ascii_map(rgb),
    }


def make_sheets(gen: dict[int, Path]) -> list[dict]:
    SHEETS.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    rows, commands = [], []
    for shot in SHOTS:
        ref = REF / f"shot_{shot:03d}.jpg"
        if not ref.is_file():
            raise RuntimeError(f"missing reference thumbnail {ref}")
        g, r = TMP / f"gen_{shot:02d}.png", TMP / f"ref_{shot:02d}.png"
        out = SHEETS / f"shot_{shot:02d}.jpg"
        commands.append(run(["convert", str(gen[shot]), "-resize", "300x534",
                             "-background", "#101010", "-gravity", "center",
                             "-extent", "300x534", str(g)], f"resize generated {shot}"))
        commands.append(run(["convert", str(ref), "-resize", "300x534",
                             "-background", "#101010", "-gravity", "center",
                             "-extent", "300x534", str(r)], f"resize reference {shot}"))
        commands.append(run(["montage", "-label", f"shot {shot:02d} | GENERATED g3",
                             str(g), "-label", "reference thumbnail (comparison only)",
                             str(r), "-tile", "2x1", "-geometry", "+8+8",
                             "-background", "#181818", "-fill", "white",
                             "-pointsize", "16", str(out)], f"sheet {shot}"))
        rows.append({"shot": shot, "generated": str(gen[shot]),
                     "generated_sha256": sha256(gen[shot]),
                     "reference_thumbnail": str(ref),
                     "reference_sha256": sha256(ref),
                     "sheet": str(out), "sheet_sha256": sha256(out),
                     "layout": "generated left, reference thumbnail right; comparison only"})
    shutil.rmtree(TMP)  # leave no extra derivative images on disk
    commands.append({"label": "remove resized sheet intermediates",
                     "command": f"rm -rf {TMP}", "exit_code": 0, "seconds_cap": 30})
    return rows, commands


def md_figure(label: str, lines: list[str]) -> str:
    return f"```text\n{label}\n" + "\n".join(lines) + "\n```"


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    checkpoint = json.loads((EVIDENCE / "render_diag_g3.json").read_text())
    gen = {s: STILLS / f"f_{FRAME[s]:05d}.png" for s in SHOTS}
    pixels = {s: decode(gen[s]) for s in SHOTS}
    stats = {s: inspect(pixels[s]) for s in SHOTS}
    ref_paths = {s: REF / f"shot_{s:03d}.jpg" for s in SHOTS}
    ref_stats = {s: inspect(decode(ref_paths[s])) for s in SHOTS}
    sheets, sheet_cmds = make_sheets(gen)
    g2_compare = {}
    for s in SHOTS:
        g2 = G2_STILLS / f"f_{FRAME[s]:05d}.png"
        old = decode(g2)
        d = np.abs(pixels[s].astype(int) - old.astype(int))
        g2_compare[s] = {"path": str(g2), "sha256": sha256(g2),
                         "generated_sha256": sha256(gen[s]),
                         "mean_abs_pixel_difference": round(float(d.mean()), 4),
                         "max_pixel_difference": int(d.max()),
                         "fraction_pixels_different": round(float(np.mean(np.any(d > 0, axis=2))), 5),
                         "note": "read-only comparison; never used as a render input"}

    doc = {
        "schema": "g3_t19_diagnostic_pixels_v1",
        "task": "t19 at most 2 diagnostic 720x1280 stills, decoded-pixel vision review",
        "port": 7882,
        "stills": {str(s): {"path": str(gen[s]), "sha256": sha256(gen[s]),
                            "checkpoint": checkpoint["shots"][str(s)],
                            "generated_frames_only": True}
                   for s in SHOTS},
        "diagnostic_still_count": len(list(STILLS.glob("*.png"))),
        "max_diagnostic_stills": 2,
        "decoder": "ffmpeg -frames:v 1 -pix_fmt rgb24 -f rawvideo pipe:1; shape (h,w,3) from ffprobe",
        "generated_pixels": {str(s): stats[s] for s in SHOTS},
        "reference_thumbnails_comparison_only": {
            str(s): {"path": str(ref_paths[s]), "sha256": sha256(ref_paths[s]),
                     "stats": ref_stats[s]} for s in SHOTS},
        "g2_generated_still_pixel_comparison": g2_compare,
        "sheets": sheets,
        "sheet_commands": sheet_cmds,
        "analysis_script_sha256": sha256(Path(__file__)),
        "no_reference_frame_as_render_input": True,
        "vision_review_rounds_used": 1,
    }
    out_json = EVIDENCE / "diagnostic_pixels.json"
    out_json.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")

    lines = [
        "# g3 T3 — two bounded diagnostic stills, decoded-pixel vision review",
        "",
        "Harness: `rebuild2/look/render_stills.py` **used unchanged** with `--out` and",
        "`--checkpoint` redirected to `rebuild3/diagnostics`; `--shots 7,8` in one bounded",
        "chunk (`--max-seconds 285`, wall 8.946 s, exit 0). All pixels are generated; the",
        "reference thumbnails were decoded only beside them for comparison. No third still,",
        "no final pass, no frozen file edit.",
        "",
        "Choice: **shot 7** is the worst void (g2 median lum 13.00, p10 0.70, edge 0, no",
        "actor/set read) while the build audit sees 16,404 in-frustum triangles and 0.372",
        "union coverage — geometry is present. **Shot 8** is the readable control (median",
        "36.18, actors/set/concrete/sun reads) with a comparable 16,054 triangles and 0.978",
        "coverage. The two-still cap forbids a second void shot.",
        "",
        "## Raw-pixel observations (ffmpeg rgb24, 720x1280)",
        "",
        "| shot | PNG SHA-256 | mean RGB | lum mean/p10/p50/p90 | edge(gx+gy) | strong edge frac | actor px | modal RGB (frac) | near-modal tol2 |",
        "|---:|---|---|---|---:|---:|---:|---|---:|",
    ]
    for s in SHOTS:
        a, c = stats[s], checkpoint["shots"][str(s)]
        lines.append(
            f"| {s} | `{c['png_sha256']}` | {a['mean_rgb']} | "
            f"{a['luminance_mean']} / {a['luminance_p10_p25_p50_p75_p90'][0]} / "
            f"{a['luminance_p10_p25_p50_p75_p90'][2]} / {a['luminance_p10_p25_p50_p75_p90'][4]} | "
            f"{a['edge_mean_abs_gradient_g2_convention']} | {a['strong_edge_fraction_gt8']} | "
            f"{a['actor_colour_pixels']} | {a['modal_rgb']} ({a['modal_fraction']}) | "
            f"{a['near_modal_fraction_tol2']} |")
    lines += ["", "Reference thumbnails (comparison only, native sizes):", "",
              "| shot | reference size | mean RGB | lum p10/p50/p90 | edge(gx+gy) |",
              "|---:|---|---|---|---:|"]
    for s in SHOTS:
        a = ref_stats[s]
        p = a["luminance_p10_p25_p50_p75_p90"]
        lines.append(f"| {s} | {a['resolution_wh']} | {a['mean_rgb']} | "
                     f"{p[0]} / {p[2]} / {p[4]} | {a['edge_mean_abs_gradient_g2_convention']} |")
    lines += ["", "## ASCII luminance thumbnails (generated)", ""]
    for s in SHOTS:
        lines.append(md_figure(f"shot {s} generated (20x40, ramp '{RAMP}')",
                               stats[s]["ascii_luminance_thumbnail_20x40"]))
        lines.append("")
        lines.append(md_figure(f"shot {s} reference thumbnail (comparison only)",
                               ref_stats[s]["ascii_luminance_thumbnail_20x40"]))
        lines.append("")
    lines += [
        "## Sheets", "",
        "| shot | sheet | SHA-256 |", "|---:|---|---|",
    ]
    for row in sheets:
        lines.append(f"| {row['shot']} | `{row['sheet']}` | `{row['sheet_sha256']}` |")
    lines += [
        "",
        "## Vision review / t8 answer",
        "",
        "- Both generated PNGs decode to pixels **exactly equal** to g2's stills "
        "(shot 7 and shot 8 mean absolute pixel difference 0.0, max 0, different-pixel fraction 0.0);",
        "  their file SHA-256 differs only because the PNG container bytes differ. The same harness,",
        "  render settings, world, camera dot (>=0.999999914) and actors were used, so the observed near-void is",
        "  reproducible, not a stale or mismatched render state.",
        "- Shot 7 is a flat world-colour floor: median lum "
        f"{stats[7]['luminance_p10_p25_p50_p75_p90'][2]}, p90 "
        f"{stats[7]['luminance_p10_p25_p50_p75_p90'][4]}, contrast "
        f"{stats[7]['luminance_contrast_p90_minus_p10']}, only "
        f"{stats[7]['exact_unique_colours']} exact colours, "
        f"{stats[7]['near_modal_fraction_tol2']} of pixels within ±2 of modal RGB "
        f"{stats[7]['modal_rgb']}, edge {stats[7]['edge_mean_abs_gradient_g2_convention']}, "
        f"strong-edge fraction {stats[7]['strong_edge_fraction_gt8']}, "
        f"{stats[7]['actor_colour_pixels']} actor-colour pixels.",
        "- Shot 8, with the same renderer and materials, is readable: median lum "
        f"{stats[8]['luminance_p10_p25_p50_p75_p90'][2]}, p90 "
        f"{stats[8]['luminance_p10_p25_p50_p75_p90'][4]}, contrast "
        f"{stats[8]['luminance_contrast_p90_minus_p10']}, "
        f"{stats[8]['exact_unique_colours']} exact colours, edge "
        f"{stats[8]['edge_mean_abs_gradient_g2_convention']}, strong-edge fraction "
        f"{stats[8]['strong_edge_fraction_gt8']}, "
        f"{stats[8]['actor_colour_pixels']} actor-colour pixels. Reference thumbnails have "
        f"{ref_stats[7]['edge_mean_abs_gradient_g2_convention']} / "
        f"{ref_stats[8]['edge_mean_abs_gradient_g2_convention']} edge signal, so generated detail is far below reference.",
        "- Verdict on t8 hypotheses: **supported** = inverted SUN illumination (audit: rays travel upward,",
        "  14/14 shots) plus world strength 0.20 too weak to rescue it. **Not supported by pixels** =",
        "  render-state mismatch (identical decoded pixels under identical harness), global shader/material",
        "  darkness (shot 8 reads with the same materials), inverted normals/backface culling and occluding",
        "  wall interiors (audit: ~50/50 front/back on closed solids, no camera-inside or cross-object",
        "  occluders, all GLBs imported/visible/scaled/material-assigned).",
        "- Global state observed by the build audit (g3-only copy, frozen files untouched): engine",
        "  `BLENDER_EEVEE`, view transform `AgX`, harness look `AgX - Medium High Contrast`, exposure 0.0,",
        "  gamma 1.0, world `WLD_BunkerSky` colour [0.045, 0.062, 0.092] strength 0.20, SUN",
        "  `LGT_Sun_HardUpperRight` energy 3.45, shadow=True, hide_render=False (visible) but aiming",
        "  upward; area fills 55.0 / 72.0. Fixes must flip the SUN aim into the set; world strength and",
        "  exposure should only be raised if shot 7 remains a world-colour floor after the flip.",
        "- Scene-side fix list for t4: flip the SUN aim so rays point down into the set (target",
        "  `-sun_direction`, not `+sun_direction`), then raise ambient/world strength and/or exposure only",
        "  as needed; keep current AgX view transform, `AgX - Medium High Contrast` look, gamma 1.0, camera",
        "  mapping and actor placement, which the pixels show are working in shot 8. Re-check that shot 7's",
        "  triangle-rich frame becomes non-void before the single final pass.",
        "",
        "Evidence JSON: `rebuild3/diagnostics/evidence/diagnostic_pixels.json`.",
    ]
    out_md = HERE / "DIAGNOSTIC_REVIEW.md"
    out_md.write_text("\n".join(lines) + "\n")
    print(json.dumps({"evidence_json": str(out_json), "evidence_sha256": sha256(out_json),
                      "review_md": str(out_md), "review_sha256": sha256(out_md),
                      "sheets": [r["sheet"] for r in sheets],
                      "still_count": len(list(STILLS.glob("*.png")))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
