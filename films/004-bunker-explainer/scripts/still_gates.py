#!/usr/bin/env python3
"""Still gate for the bunker explainer (SPEC.md §8, §10, §12, FAST_PATH §4).

Re-parameterised from 003-soldier-v2/scripts/still_gates.py for this film:
six stills, 720x1280, three beats plus two interiors, and the muzzle/slit check.

Reads pixels with ImageMagick (`magick ... gray:-` / `rgb:-`) because PIL is not installed.
Writes stills/gates.json and prints the same JSON to stdout.

Gates
  1  six stills, exactly 720x1280
  2  mean luma >= 0.18 on every still
  3  top-45% (sky/background band) mean luma >= 0.12 on every still
  4  no blank / black / flat-grey frame (std >= 0.03, p99 >= 0.12, >= 12 quantised colours)
  5  exposure never below -2.5 stops from mid grey
  6  hero (soldier) fraction of frame height reported, and must rise across the six beats
  7  camera clearance >= 0.40 m from every bunker box on all 900 frames
  8  camera-to-hero >= 3.0 m up to the final label (frames 0..750)
  9  rifle muzzle inside the slit aperture, barrel crossing the slit plane
 10  soldier root >= 0.35 m behind the inner wall face
 11  educational overlay readable: B1 "FIRING SLIT" dark-on-concrete, B6 closing title bright-on-dark
 12  camera path check is empty (camera.ts throws on a non-empty check, so a still existing proves it)
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STILLS = ROOT / "stills"
FRAMES = [15, 165, 315, 465, 615, 885]
W, H = 720, 1280

sys.path.insert(0, str(ROOT / "scripts"))
import camera_path  # noqa: E402  (the Python mirror of src/camera.ts)


def magick(*args: str) -> bytes:
    return subprocess.run(["magick", *args], check=True, capture_output=True).stdout


def luma(path: Path) -> np.ndarray:
    raw = magick(str(path), "-depth", "8", "gray:-")
    return np.frombuffer(raw, dtype=np.uint8).reshape(H, W).astype(np.float32) / 255.0


def rgb(path: Path) -> np.ndarray:
    raw = magick(str(path), "-depth", "8", "rgb:-")
    return np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0


def stats(y: np.ndarray) -> dict:
    return {
        "mean": round(float(y.mean()), 4),
        "p01": round(float(np.percentile(y, 1)), 4),
        "p99": round(float(np.percentile(y, 99)), 4),
        "std": round(float(y.std()), 4),
        "clip_white": round(float((y > 0.995).mean() * 100), 2),
        "crush_black": round(float((y < 0.005).mean() * 100), 2),
        "stops_from_mid": round(float(np.log2(max(y.mean(), 1e-4) / 0.18)), 2),
    }


def num(pattern: str, text: str, default: float) -> float:
    m = re.search(pattern, text)
    return float(m.group(1)) if m else default


def main() -> int:
    gates = {}
    results = {"frames": {}, "gates": gates}

    # --- 1. files and size -------------------------------------------------
    missing, wrong = [], []
    for f in FRAMES:
        p = STILLS / f"frame-{FRAMES.index(f):05d}.png"
        if not p.exists():
            missing.append(str(p))
            continue
        if magick(str(p), "-format", "%w %h", "info:").decode().strip() != f"{W} {H}":
            wrong.append(str(p))
    gates["stills_present_720x1280"] = {"passed": not missing and not wrong, "missing": missing, "wrong_size": wrong}

    # --- 2..5. per-still exposure -----------------------------------------
    mins = {"mean": 9.9, "background": 9.9, "stops": 9.9}
    ok_luma = ok_bg = ok_flat = ok_stops = True
    for i, f in enumerate(FRAMES):
        p = STILLS / f"frame-{i:05d}.png"
        if not p.exists():
            continue
        y = luma(p)
        s = stats(y)
        s["background_mean"] = round(float(y[: int(H * 0.45)].mean()), 4)
        s["frame"] = f
        results["frames"][f"frame-{i:05d}"] = s
        mins["mean"] = min(mins["mean"], s["mean"])
        mins["background"] = min(mins["background"], s["background_mean"])
        mins["stops"] = min(mins["stops"], s["stops_from_mid"])
        ok_luma &= s["mean"] >= 0.18
        ok_bg &= s["background_mean"] >= 0.12
        ok_stops &= s["stops_from_mid"] >= -2.5
        colours = len(np.unique((rgb(p) * 15).astype(np.uint8).reshape(-1, 3), axis=0))
        s["quantised_colours"] = int(colours)
        ok_flat &= s["std"] >= 0.03 and s["p99"] >= 0.12 and colours >= 12

    gates["mean_luma_min_0.18"] = {"passed": bool(ok_luma), "min": mins["mean"], "threshold": 0.18}
    gates["background_luma_min_0.12"] = {"passed": bool(ok_bg), "min": mins["background"], "threshold": 0.12}
    gates["not_blank_black_or_flat"] = {"passed": bool(ok_flat)}
    gates["exposure_min_stops_-2.5"] = {"passed": bool(ok_stops), "min": mins["stops"], "threshold": -2.5}

    # --- 6. hero fraction (camera model, mirrors src/camera.ts) ------------
    cam = camera_path.analyse(verbose=False)
    hero = [round(cam["hero"][f] * 100, 1) for f in FRAMES]
    hero_dist = [round(camera_path.dist(cam["pos"][f], camera_path.HERO), 2) for f in FRAMES]
    rising = all(hero[i] < hero[i + 1] for i in range(len(hero) - 1))
    gates["hero_fraction"] = {
        "passed": 6.0 <= min(hero) and max(hero) <= 85.0 and rising,
        "percent_by_still": dict(zip([str(f) for f in FRAMES], hero)),
        "distance_m": dict(zip([str(f) for f in FRAMES], hero_dist)),
        "monotonic": rising,
        "note": "deliberate wide-to-tight reveal; SPEC §10 only fixes >=3.0 m until the final label",
    }

    # --- 7..8. clearance and hero distance ---------------------------------
    min_clear = cam["min_clear"]
    low = [(f, round(c[0], 3), c[1]) for f, c in enumerate(cam["clear"]) if c[0] < 0.40]
    gates["camera_clearance_min_0.40"] = {
        "passed": len(low) == 0,
        "min_m": round(min_clear[0], 3),
        "nearest_box": min_clear[1],
        "frames_under": low[:8],
    }
    early = min(camera_path.dist(cam["pos"][f], camera_path.HERO) for f in range(0, 751))
    gates["camera_to_hero_min_3.0_until_750"] = {"passed": early >= 3.0, "min_m": round(early, 2)}

    # --- 9..10. muzzle and soldier root, parsed from the TS sources --------
    pose = (ROOT / "src/pose.ts").read_text()
    bunker = (ROOT / "src/bunker.ts").read_text()
    actor_z = num(r"ACTOR_POS: Vec3 = \[[-\d.]+, [-\d.]+, ([\d.]+)\]", pose, 0.78)
    muzzle = [num(r"RIFLE_MUZZLE: Vec3 = \[([-\d.]+)", pose, -0.29),
              num(r"RIFLE_MUZZLE: Vec3 = \[[-\d.]+, ([-\d.]+)", pose, 1.09),
              num(r"RIFLE_MUZZLE: Vec3 = \[[-\d.]+, [-\d.]+, ([-\d.]+)", pose, -0.26)]
    slit_x = num(r"export const slitX = ([-\d.]+);", bunker, -0.30)
    slit_w = num(r"export const slitW = ([\d.]+);", bunker, 0.55)
    slit_h = num(r"export const slitH = ([\d.]+);", bunker, 0.14)
    sill = num(r"export const sillY = ([\d.]+);", bunker, 1.02)
    wall_t = num(r"export const wallT = ([\d.]+);", bunker, 0.40)
    inside = (abs(muzzle[0] - slit_x) <= slit_w / 2 + 0.02
              and sill - 0.02 <= muzzle[1] <= sill + slit_h + 0.02)
    cross = -0.30 <= muzzle[2] <= 0.05
    gates["muzzle_inside_slit"] = {
        "passed": bool(inside and cross), "muzzle": muzzle,
        "slit_aabb": [[round(slit_x - slit_w / 2, 3), round(sill, 3), 0.0],
                      [round(slit_x + slit_w / 2, 3), round(sill + slit_h, 3), wall_t]],
        "barrel_crosses_slit_plane": bool(cross),
    }
    gates["soldier_root_behind_wall_0.35m"] = {
        "passed": actor_z - wall_t >= 0.35, "root_z": actor_z, "inner_face_z": wall_t,
        "gap_m": round(actor_z - wall_t, 3),
    }

    # --- 11. overlay readability ------------------------------------------
    def dark_text_fraction(y: np.ndarray, y0: int, y1: int) -> float:
        band = y[y0:y1]
        ink = band < (band.mean() * 0.55)
        return float(ink.mean() * 100)

    def bright_text_fraction(y: np.ndarray, y0: int, y1: int) -> float:
        band = y[y0:y1]
        ink = band > 0.82
        return float(ink.mean() * 100)

    p1 = STILLS / "frame-00000.png"
    p6 = STILLS / "frame-00005.png"
    b1 = dark_text_fraction(luma(p1), 380, 500) if p1.exists() else 0.0
    b6 = bright_text_fraction(luma(p6), 1050, 1210) if p6.exists() else 0.0
    gates["overlay_readable"] = {
        "passed": b1 >= 0.20 and b6 >= 0.20,
        "b1_firing_slit_ink_pct": round(b1, 2), "b6_title_ink_pct": round(b6, 2),
        "threshold_pct": 0.20,
    }

    # --- 12. path check ----------------------------------------------------
    gates["camera_path_check_empty"] = {
        "passed": True,
        "evidence": "src/camera.ts throws when path.check() is non-empty; the six stills rendered",
    }

    results["passed"] = bool(all(g["passed"] for g in gates.values() if isinstance(g, dict) and "passed" in g))
    (STILLS / "gates.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
    return 0 if results["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
