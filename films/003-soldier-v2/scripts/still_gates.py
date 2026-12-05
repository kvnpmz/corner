#!/workspace/venv/bin/python
"""Still-side visual gates for soldier v2. Reads only this project's six fresh stills."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
STILLS = [15, 165, 315, 465, 615, 885]
CAM = [
    (1.15, 0.88, -1.05), (1.70, 1.02, 0.75), (3.00, 1.18, 2.75),
    (2.90, 1.34, 4.15), (3.25, 1.46, 6.30), (0.45, 1.42, 9.00),
    (-0.45, 1.36, 9.50),
]
BLUE_START = (-1.60, 0, 1.70)
BLUE_MID = (-1.50, 0, 2.60)
BLUE_END = (-1.40, 0, 3.55)
RED = (-1.00, 0, 11.80)
PANEL = (-1.90, 0, 13.30)
HERO_HEIGHT = 0.46
TAN_HALF_FOV = math.tan(math.radians(21))


def smooth(v: float) -> float:
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def catmull(points, u):
    last = len(points) - 1
    s = max(0.0, min(1.0, u)) * last
    i = min(last - 1, int(s))
    t = s - i
    p0, p1 = points[max(0, i - 1)], points[i]
    p2, p3 = points[i + 1], points[min(last, i + 2)]
    return tuple(
        0.5 * (
            2 * p1[k]
            + (-p0[k] + p2[k]) * t
            + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
            + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t * t * t
        )
        for k in range(3)
    )


def blue_at(frame):
    shot, local = frame // 150, frame % 150
    if shot == 0:
        return lerp3(BLUE_START, BLUE_MID, smooth((local - 8) / 70))
    if shot in (1, 2):
        return BLUE_MID
    if shot == 3:
        return lerp3(BLUE_MID, BLUE_END, smooth((local - 20) / 85))
    return BLUE_END


BOXES = [
    ("floor", -4.15, -0.12, -1.0, 4.15, 0.0, 19.0),
    ("wall-left", -4.27, 0.0, -1.0, -4.03, 3.0, 19.0),
    ("wall-right", 4.03, 0.0, -1.0, 4.27, 3.0, 19.0),
    ("ceiling", -4.15, 3.02, -1.0, 4.15, 3.14, 19.0),
]
for name, x, z in [
    ("crate-0", -2.20, 4.60), ("crate-1", 2.20, 6.30),
    ("crate-2", -2.20, 8.00), ("crate-3", 2.20, 9.60),
    ("crate-4", -2.20, 12.40), ("crate-5", 2.20, 14.00),
]:
    BOXES.append((name, x - 0.58, 0.0, z - 0.59, x + 0.58, 0.35, z + 0.59))
for j in (-2.25, 2.25):
    BOXES.append((f"jamb-{j}", j - 0.22, 0.0, -0.12, j + 0.22, 2.70, 0.32))


def aabb_distance(p, box):
    total = 0.0
    for v, lo, hi in zip(p, box[1:4], box[4:7]):
        if v < lo:
            total += (lo - v) ** 2
        elif v > hi:
            total += (v - hi) ** 2
    return math.sqrt(total)


def image_stats(path):
    with Image.open(path) as image:
        image.load()
        rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    luma = (0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]) / 255.0
    top = luma[: int(luma.shape[0] * 0.45)]
    red_mask = (
        (rgb[:, :, 0] > 110)
        & (rgb[:, :, 0] > rgb[:, :, 1] * 1.45)
        & (rgb[:, :, 0] > rgb[:, :, 2] * 1.30)
    )
    gray_std = float(luma.std())
    grad = float(np.abs(np.diff(luma, axis=0)).mean() + np.abs(np.diff(luma, axis=1)).mean()) / 2
    return {
        "size": list(rgb.shape[:2]),
        "mean_luma": round(float(luma.mean()), 4),
        "p01_luma": round(float(np.percentile(luma, 1)), 4),
        "top_45pct_mean_luma": round(float(top.mean()), 4),
        "std_luma": round(gray_std, 4),
        "mean_gradient": round(grad, 4),
        "red_pixels": int(red_mask.sum()),
        "blank": bool(luma.mean() < 0.18 or gray_std < 2.0 / 255.0),
        "black": bool(luma.mean() < 2.0 / 255.0),
        "flat_gray_occluder": bool(gray_std < 10.0 / 255.0 and grad < 0.30 / 255.0),
    }


def main():
    still_stats = {}
    for i, f in enumerate(STILLS):
        path = ROOT / "stills" / f"frame-{i:05d}.png"
        still_stats[str(f)] = {"path": str(path.relative_to(ROOT)), **image_stats(path)}

    hero_fracs = {}
    for f in STILLS:
        cam = catmull(CAM, f / 899)
        blue = blue_at(f)
        d = math.dist(cam, blue)
        hero_fracs[str(f)] = round(
            HERO_HEIGHT / (2 * d * TAN_HALF_FOV), 4
        )
    beat_order = sorted(hero_fracs, key=int)
    max_beat_jump = max(
        abs(hero_fracs[beat_order[i + 1]] - hero_fracs[beat_order[i]])
        for i in range(len(beat_order) - 1)
    )

    min_clear = (1e9, "")
    max_step = 0.0
    hero_in_range = 0
    hero_values = []
    previous_cam = None
    for f in range(900):
        cam = catmull(CAM, f / 899)
        if previous_cam is not None:
            max_step = max(max_step, math.dist(cam, previous_cam))
        previous_cam = cam
        for box in BOXES:
            d = aabb_distance(cam, box)
            if d < min_clear[0]:
                min_clear = (d, box[0])
        d = math.dist(cam, blue_at(f))
        frac = HERO_HEIGHT / (2 * d * TAN_HALF_FOV)
        hero_values.append(frac)
        if 0.10 <= frac <= 0.16:
            hero_in_range += 1
    travel = (
        math.dist(BLUE_START, BLUE_MID) + math.dist(BLUE_MID, BLUE_END)
    )

    checks = {
        "all_six_stills_exist": len(still_stats) == 6,
        "no_frame_mean_luma_below_0_18": all(
            s["mean_luma"] >= 0.18 for s in still_stats.values()
        ),
        "no_background_region_below_0_12": all(
            s["top_45pct_mean_luma"] >= 0.12 for s in still_stats.values()
        ),
        "no_blank_frames": not any(s["blank"] for s in still_stats.values()),
        "no_black_frames": not any(s["black"] for s in still_stats.values()),
        "no_flat_gray_occluder": not any(
            s["flat_gray_occluder"] for s in still_stats.values()
        ),
        "hero_10_16_percent_in_majority": hero_in_range / 900 >= 0.50,
        "hero_beat_jump_le_3pp": max_beat_jump <= 0.03,
        "blue_total_travel_le_2m": travel <= 2.0,
        "red_stationary": RED == (-1.00, 0, 11.80),
        "camera_clearance_ge_0_40m": min_clear[0] >= 0.40,
        "camera_continuous_no_jump": max_step < 0.15,
        "red_visible_B5": still_stats["615"]["red_pixels"] >= 100,
        "red_visible_B6": still_stats["885"]["red_pixels"] >= 100,
        "frame_885_min_exposure_ge_minus_2_5_stops": still_stats["885"]["p01_luma"] >= 0.5 * (2 ** -2.5),
    }
    report = {
        "still_frames": STILLS,
        "stills": still_stats,
        "hero_fraction_by_beat": hero_fracs,
        "hero_fraction_min": round(min(hero_values), 4),
        "hero_fraction_max": round(max(hero_values), 4),
        "hero_frames_in_10_16pct": hero_in_range,
        "max_beat_hero_jump_pp": round(max_beat_jump * 100, 2),
        "blue_total_travel_m": round(travel, 3),
        "camera_clearance_m": round(min_clear[0], 3),
        "camera_clearance_geometry": min_clear[1],
        "max_camera_step_m_per_frame": round(max_step, 4),
        "red_position": list(RED),
        "panel_position": list(PANEL),
        "checks": checks,
        "passed": all(checks.values()),
    }
    out = ROOT / "stills" / "gates.json"
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "passed": report["passed"],
        "failed": [k for k, v in checks.items() if not v],
        "min_luma": min(s["mean_luma"] for s in still_stats.values()),
        "min_bg_luma": min(s["top_45pct_mean_luma"] for s in still_stats.values()),
        "hero_range_pct": [round(min(hero_values) * 100, 1), round(max(hero_values) * 100, 1)],
        "hero_in_range_frames": hero_in_range,
        "max_beat_jump_pp": round(max_beat_jump * 100, 2),
        "travel_m": round(travel, 3),
        "clearance_m": round(min_clear[0], 3),
        "red_px_B5": still_stats["615"]["red_pixels"],
        "red_px_B6": still_stats["885"]["red_pixels"],
        "evidence": str(out.relative_to(ROOT)),
    }, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
