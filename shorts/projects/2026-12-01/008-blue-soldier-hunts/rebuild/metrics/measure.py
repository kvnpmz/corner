#!/usr/bin/env python3
"""Frozen visual-contract scorer for the port-7882 bunker rebuild.

This tool is the ONLY place that reads reference pixels.  It reads them as
scoring input, decodes them with ffmpeg into memory, and never writes an image.
Reference frames are never supplied to a renderer, scene module, texture,
image plane or camera solver.  Generated frames are supplied as a numbered PNG
sequence (or an explicit JSON manifest).

Dependencies: python3 + numpy + ffmpeg/ffprobe only.  No PIL/cv2/skimage.
Determinism: no randomness, no wall-clock values in reports, integer frame
addressing, fixed filters, fixed colour thresholds, fixed masks.

Exit codes: 0 PASS / self-test ok / guard ok, 2 FAIL/HOLD, 3 bad input,
4 frozen-file or guard failure, 1 internal error.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

VERSION = "1.0"
FPS = 30
REBUILD = Path(__file__).resolve().parents[1]
REPO = REBUILD.parents[4]
DEFAULT_CONTRACT = REBUILD / "visual_contract.json"
DEFAULT_REFERENCE = Path("/workspace/shorts/ref/fs-ytP2dzZs/video.mp4")
DEFAULT_BREAKDOWN = Path(
    "/workspace/shorts/ref/fs-ytP2dzZs/analysis/breakdown.json"
)
DEFAULT_PROJECT = REPO / "shorts/projects/2026-12-01/008-blue-soldier-hunts"
DEFAULT_OUT = REBUILD / "metrics/latest_metrics.json"

EXIT_OK = 0
EXIT_INTERNAL = 1
EXIT_HOLD = 2
EXIT_BAD_INPUT = 3
EXIT_FROZEN = 4

SSIM_RADIUS = 5  # 11x11 uniform window
SSIM_C1 = 0.01 ** 2
SSIM_C2 = 0.03 ** 2
SOBEL_EDGE_THRESHOLD = 0.10
GRAD_NORM = 4.0
CHROMA_BINS = 16
ACTOR_DOWN = 4
ACTOR_MIN_SMALL_AREA = 45  # ~720 reference pixels
MASK_PAD_X = 0.006
MASK_PAD_Y = 0.006
MASK_DILATE = 10

FORBIDDEN_SCENE_PATTERNS = (
    (r"fs-ytP2dzZs", "reference video id"),
    (r"shorts[\\/]ref", "reference tree"),
    (r"analysis[\\/]frames", "extracted reference frames"),
    (r"video\.mp4", "video decode"),
    (r"\.(?:png|jpe?g|webp|gif|bmp)\b", "image file load"),
    (r"imread|imdecode|VideoCapture|VideoFileClip|read_video|load_image", "image/video reader"),
    (r"Image\.open|bpy\.data\.images\.load|imageio|moviepy|cv2\b|PIL\b", "image/video library"),
    (r"\bffmpeg\b|subprocess[^\n]*ffprobe", "media decoder"),
)


class BadInput(Exception):
    pass


class FrozenFailure(Exception):
    pass


def emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    )
    sys.stdout.flush()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path, label: str) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, UnicodeError, ValueError) as exc:
        raise BadInput(f"cannot read {label} {path}: {exc}") from exc


def require_file(path: Path, label: str) -> Path:
    if not path.is_file():
        raise BadInput(f"{label} is not a file: {path}")
    return path


def within_rebuild(path: Path, label: str) -> Path:
    resolved = path.resolve()
    if resolved != REBUILD and REBUILD not in resolved.parents:
        raise BadInput(f"{label} must be inside {REBUILD}: {resolved}")
    return resolved


def run(cmd: list[str], label: str, timeout: int = 120) -> bytes:
    try:
        proc = subprocess.run(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise BadInput(f"{label} failed to start: {exc}") from exc
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace")[-500:]
        raise BadInput(f"{label} failed ({proc.returncode}): {detail}")
    return proc.stdout


def decode_video_frame(video: Path, frame: int, width: int, height: int) -> np.ndarray:
    """Decode exactly one reference frame by integer frame number, in memory."""
    t = frame / FPS
    raw = run(
        [
            "ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t:.6f}",
            "-i", str(video), "-frames:v", "1", "-pix_fmt", "rgb24",
            "-f", "rawvideo", "pipe:1",
        ],
        f"ffmpeg decode reference frame {frame}",
    )
    need = width * height * 3
    if len(raw) != need:
        raise BadInput(f"reference frame {frame}: expected {need} bytes, got {len(raw)}")
    return np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)


def decode_image(path: Path, width: int, height: int) -> np.ndarray:
    raw = run(
        [
            "ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
            "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1",
        ],
        f"ffmpeg decode generated image {path}",
    )
    need = width * height * 3
    if len(raw) != need:
        raise BadInput(f"generated image {path}: expected {need} bytes, got {len(raw)}")
    return np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)


def probe_video(video: Path) -> dict[str, Any]:
    raw = run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration",
            "-of", "json", str(video),
        ],
        "ffprobe reference",
    )
    streams = json.loads(raw.decode("utf-8")).get("streams") or []
    if not streams:
        raise BadInput(f"no video stream in {video}")
    return streams[0]


def resize_rgb(rgb: np.ndarray, height: int, width: int) -> np.ndarray:
    """Deterministic bilinear resize (centre-aligned), uint8 RGB."""
    src_h, src_w = rgb.shape[:2]
    if src_h == height and src_w == width:
        return rgb
    arr = rgb.astype(np.float64)
    ys = (np.arange(height, dtype=np.float64) + 0.5) * src_h / height - 0.5
    xs = (np.arange(width, dtype=np.float64) + 0.5) * src_w / width - 0.5
    y0 = np.clip(np.floor(ys).astype(np.int64), 0, src_h - 1)
    x0 = np.clip(np.floor(xs).astype(np.int64), 0, src_w - 1)
    y1 = np.minimum(y0 + 1, src_h - 1)
    x1 = np.minimum(x0 + 1, src_w - 1)
    wy = (ys - y0)[:, None]
    wx = (xs - x0)[None, :]
    tmp = arr[y0] * (1.0 - wy)[:, :, None] + arr[y1] * wy[:, :, None]
    out = tmp[:, x0, :] * (1.0 - wx)[:, :, None] + tmp[:, x1, :] * wx[:, :, None]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def box_sum(arr: np.ndarray, radius: int) -> np.ndarray:
    """Summed-area 2D window sum; arr HxW, window (2r+1)^2, centred."""
    padded = np.pad(arr, ((radius + 1, radius), (radius + 1, radius)), mode="constant")
    ii = np.cumsum(np.cumsum(padded, axis=0), axis=1)
    d = 2 * radius + 1
    return ii[d:, d:] - ii[:-d, d:] - ii[d:, :-d] + ii[:-d, :-d]


def luminance(rgb: np.ndarray) -> np.ndarray:
    r = rgb[..., 0].astype(np.float64)
    g = rgb[..., 1].astype(np.float64)
    b = rgb[..., 2].astype(np.float64)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def ssim_gray(a: np.ndarray, b: np.ndarray, valid: np.ndarray) -> float:
    """Mean SSIM over valid pixels; 11x11 uniform window, C1/C2 on [0,1]."""
    n = float((2 * SSIM_RADIUS + 1) ** 2)
    ma = box_sum(a, SSIM_RADIUS) / n
    mb = box_sum(b, SSIM_RADIUS) / n
    va = np.maximum(box_sum(a * a, SSIM_RADIUS) / n - ma * ma, 0.0)
    vb = np.maximum(box_sum(b * b, SSIM_RADIUS) / n - mb * mb, 0.0)
    cov = box_sum(a * b, SSIM_RADIUS) / n - ma * mb
    denom = (ma * ma + mb * mb + SSIM_C1) * (va + vb + SSIM_C2)
    score = ((2.0 * ma * mb + SSIM_C1) * (2.0 * cov + SSIM_C2)) / denom
    value = float(np.mean(score[valid]))
    return float(min(1.0, max(0.0, value)))


def sobel(gray: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Normalised Sobel magnitude and edge-density image (same op on both)."""
    p = np.pad(gray, 1, mode="reflect")
    gx = (
        -p[:-2, :-2] - 2.0 * p[1:-1, :-2] - p[2:, :-2]
        + p[:-2, 2:] + 2.0 * p[1:-1, 2:] + p[2:, 2:]
    )
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    mag = np.minimum(1.0, np.hypot(gx, gy) / GRAD_NORM)
    return mag, (mag >= SOBEL_EDGE_THRESHOLD)


def chroma_planes(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    r = rgb[..., 0].astype(np.float64)
    g = rgb[..., 1].astype(np.float64)
    b = rgb[..., 2].astype(np.float64)
    cb = (128.0 - 0.168736 * r - 0.331264 * g + 0.5 * b) / 128.0
    cr = (128.0 + 0.5 * r - 0.418688 * g - 0.081312 * b) / 128.0
    return cb, cr


def chroma_distance(a: np.ndarray, b: np.ndarray, valid: np.ndarray) -> float:
    """0.5*mean chroma L1 + 0.5*Cb/Cr histogram total variation."""
    ca, ra = chroma_planes(a)
    cb, rb = chroma_planes(b)
    mean_l1 = float(np.mean(np.minimum(1.0, np.abs(ca - cb) + np.abs(ra - rb))[valid]))
    edges = np.linspace(-1.0, 1.0, CHROMA_BINS + 1)
    ha = np.histogram2d(ca[valid], ra[valid], bins=[edges, edges])[0].astype(np.float64)
    hb = np.histogram2d(cb[valid], rb[valid], bins=[edges, edges])[0].astype(np.float64)
    ha /= max(1.0, float(ha.sum()))
    hb /= max(1.0, float(hb.sum()))
    tv = 0.5 * float(np.abs(ha - hb).sum())
    return float(min(1.0, 0.5 * mean_l1 + 0.5 * tv))


def thumbnail_retention(
    a: np.ndarray, b: np.ndarray, invalid: np.ndarray
) -> dict[str, float]:
    """Sobel edge density retained after deterministic 1/8 block downscale."""
    h, w = a.shape
    th, tw = h // 8, w // 8
    ah = h - th * 8
    aw = w - tw * 8
    ga = a[: th * 8, : tw * 8].reshape(th, 8, tw, 8).mean(axis=(1, 3))
    gb = b[: th * 8, : tw * 8].reshape(th, 8, tw, 8).mean(axis=(1, 3))
    valid = ~invalid[: th * 8, : tw * 8].reshape(th, 8, tw, 8).any(axis=(1, 3))
    if ah or aw:  # non-multiple of 8: crop deterministically, report coverage
        pass
    _, ea = sobel(ga)
    _, eb = sobel(gb)
    da = float(np.mean(ea[valid])) if valid.any() else 0.0
    db = float(np.mean(eb[valid])) if valid.any() else 0.0
    return {
        "ref_density": da,
        "generated_density": db,
        "retention": float(db / da) if da > 1e-9 else 0.0,
        "valid_fraction": float(np.mean(valid)),
    }


def build_mask(breakdown: dict[str, Any], shot_index: int, shot: dict[str, Any],
               height: int, width: int) -> np.ndarray:
    """Union of packaging overlay bboxes for the shot, padded and dilated.

    Mask rule (identical on both frames):
      1. take every breakdown.packaging.text_cues cue whose [t0,t1] overlaps
         [shot.t0-0.25 s, shot.t1+0.25 s];
      2. add breakdown.shots[shot-1].overlay.boxes bboxes;
      3. bbox = [x,y,w,h] normalised; pad by 0.006*W / 0.006*H;
      4. dilate the union by a 21x21 square (integral-image OR);
      5. set masked pixels to zero in BOTH frames and exclude them from all
         means, SSIM, edges, chroma histograms and thumbnail scoring.
    """
    mask = np.zeros((height, width), dtype=np.bool_)
    t0 = float(shot["ref_t0"])
    t1 = float(shot["ref_t1"])
    cues = (((breakdown.get("packaging") or {}).get("text_cues")) or [])
    for cue in cues:
        if not isinstance(cue, dict) or not isinstance(cue.get("bbox"), list):
            continue
        ct0 = float(cue.get("t0", 1e9))
        ct1 = float(cue.get("t1", -1e9))
        if ct1 < t0 - 0.25 or ct0 > t1 + 0.25:
            continue
        _paint_bbox(mask, cue["bbox"], width, height)
    overlay = ((breakdown.get("shots") or [])[shot_index].get("overlay") or {})
    for box in overlay.get("boxes") or []:
        if isinstance(box, dict) and isinstance(box.get("bbox"), list):
            _paint_bbox(mask, box["bbox"], width, height)
    invalid = box_sum(mask.astype(np.int32), MASK_DILATE) > 0
    return invalid


def _paint_bbox(mask: np.ndarray, bbox: list[Any], width: int, height: int) -> None:
    x, y, w, h = (float(v) for v in bbox[:4])
    x0 = int(math.floor((x - MASK_PAD_X) * width))
    x1 = int(math.ceil((x + w + MASK_PAD_X) * width))
    y0 = int(math.floor((y - MASK_PAD_Y) * height))
    y1 = int(math.ceil((y + h + MASK_PAD_Y) * height))
    x0 = max(0, min(width, x0))
    x1 = max(0, min(width, x1))
    y0 = max(0, min(height, y0))
    y1 = max(0, min(height, y1))
    if x1 > x0 and y1 > y0:
        mask[y0:y1, x0:x1] = True


def color_actor_mask(rgb: np.ndarray, valid: np.ndarray, color: str) -> np.ndarray:
    """Deterministic saturated-blue / saturated-red actor key, norm RGB."""
    r = rgb[..., 0].astype(np.float64) / 255.0
    g = rgb[..., 1].astype(np.float64) / 255.0
    b = rgb[..., 2].astype(np.float64) / 255.0
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    if color == "blue":
        key = (b > 1.4 * r) & (b > 1.15 * g) & (sat > 0.42) & (b > 0.10)
    elif color == "red":
        key = (r > 1.60 * g) & (r > 1.50 * b) & (sat > 0.42) & (r > 0.12)
    else:
        raise BadInput(f"unknown actor colour {color}")
    return bool_array(key & valid)


def bool_array(a: Any) -> np.ndarray:
    return np.asarray(a, dtype=bool)


def connected_boxes(mask: np.ndarray) -> list[list[float]]:
    """8-connected components on a 1/4-scale mask; normalised boxes."""
    h, w = mask.shape
    small = mask[: h // ACTOR_DOWN * ACTOR_DOWN, : w // ACTOR_DOWN * ACTOR_DOWN]
    small = small.reshape(h // ACTOR_DOWN, ACTOR_DOWN, w // ACTOR_DOWN, ACTOR_DOWN)
    small = small.any(axis=(1, 3))
    sh, sw = small.shape
    seen = np.zeros((sh, sw), dtype=bool)
    found: list[list[float]] = []
    for sy in range(sh):
        for sx in range(sw):
            if seen[sy, sx] or not small[sy, sx]:
                continue
            stack = [(sy, sx)]
            seen[sy, sx] = True
            area = 0
            minx = maxx = sx
            miny = maxy = sy
            while stack:
                y, x = stack.pop()
                area += 1
                minx, maxx = min(minx, x), max(maxx, x)
                miny, maxy = min(miny, y), max(maxy, y)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if area >= ACTOR_MIN_SMALL_AREA:
                found.append([
                    minx * ACTOR_DOWN / w,
                    miny * ACTOR_DOWN / h,
                    (maxx + 1) * ACTOR_DOWN / w,
                    (maxy + 1) * ACTOR_DOWN / h,
                ])
    found.sort(key=lambda box: -(box[2] - box[0]) * (box[3] - box[1]))
    return found[:2]


def actor_boxes(rgb: np.ndarray, valid: np.ndarray) -> dict[str, Any]:
    boxes: dict[str, list[list[float]]] = {}
    for color in ("blue", "red"):
        key = color_actor_mask(rgb, valid, color)
        boxes[color] = connected_boxes(key)
    return {
        "boxes": boxes,
        "key_pixels": {color: int(v.sum()) for color, v in (
            ("blue", color_actor_mask(rgb, valid, "blue")),
            ("red", color_actor_mask(rgb, valid, "red")),
        )},
    }


def iou(a: list[float], b: list[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return float(inter / union) if union > 1e-12 else 0.0


def actor_iou(ref: dict[str, Any], gen: dict[str, Any]) -> float:
    pairs = []
    for color in ("blue", "red"):
        rb = ref["boxes"].get(color, [])
        gb = gen["boxes"].get(color, [])
        for a in rb:
            best = max([iou(a, b) for b in gb], default=0.0)
            pairs.append(best)
    n = max(
        sum(len(v) for v in ref["boxes"].values()),
        sum(len(v) for v in gen["boxes"].values()),
    )
    if n == 0:
        return 1.0
    return float(min(1.0, sum(pairs) / n))


def sample_frames(shots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Three nominal times per shot: start+0.2, mid, end-0.2 (frame-clamped)."""
    rows: list[dict[str, Any]] = []
    for idx, shot in enumerate(shots, 1):
        t0, t1 = float(shot["ref_t0"]), float(shot["ref_t1"])
        f0 = math.ceil(t0 * FPS - 1e-9)
        f1 = math.ceil(t1 * FPS - 1e-9) - 1
        if f1 < f0:
            raise BadInput(f"shot {idx} has no frames")
        nominal = [t0 + 0.2, (t0 + t1) / 2.0, t1 - 0.2]
        frames = []
        for t in nominal:
            f = int(math.floor(t * FPS + 0.5))
            frames.append(max(f0, min(f1, f)))
        distinct = sorted(set(frames))
        while len(distinct) < 3:
            for middle in range((f0 + f1) // 2, f1 + 1):
                if middle not in distinct:
                    distinct.append(middle)
                    break
            distinct = sorted(set(distinct))
        for frame in distinct:
            rows.append({
                "shot": idx,
                "ref_t0": t0,
                "ref_t1": t1,
                "frame": frame,
                "time": round(frame / FPS, 6),
                "nominal_time": round(nominal[distinct.index(frame) % 3], 6),
            })
    return rows


def edge_agreement(ratio: float, low: float, high: float) -> float:
    """Hard band: 1.0 only inside [low, high], 0.0 outside (v2 correction)."""
    return 1.0 if low <= ratio <= high else 0.0


def mean(values: list[float]) -> float:
    return float(sum(values) / len(values)) if values else 0.0


def metric_values(
    spec: dict[str, Any], per_shot: list[dict[str, Any]], overall: dict[str, Any]
) -> dict[str, float]:
    """Flat higher-is-better mirror of every numeric target in the contract.

    Per-shot observed values are the MINIMUM over that shot's 3 samples, so a
    single bad sample cannot be hidden by averaging.  Verdict keys are emitted
    at the report top level and into --metrics-out for visual_contract.py.
    """
    ov = spec["targets"]["overall"]
    low = float(ov["min"]["edge_density_ratio"])
    high = float(ov["max"]["edge_density_ratio"])
    values: dict[str, float] = {
        "overall_ssim": float(overall["mean_ssim"]),
        "overall_edge": edge_agreement(float(overall["edge_density_ratio"]), low, high),
        "per_shot_min_ssim": min(float(s["ssim_min"]) for s in per_shot),
        "per_shot_min_edge": min(float(s["edge_agreement_min"]) for s in per_shot),
        "two_time": float(overall["two_time_ssim"]),
        "overall_actor_iou": float(overall["actor_iou_mean"]),
        "overall_thumbnail": float(overall["thumbnail_edge_retention"]),
        "overall_chroma": 1.0 - float(overall["chroma_hist_distance"]),
    }
    for target in spec["targets"]["per_shot"]:
        shot = int(target["shot"])
        s = next(row for row in per_shot if int(row["shot"]) == shot)
        prefix = f"shot_{shot:02d}_"
        values[prefix + "ssim_min"] = float(s["ssim_min"])
        values[prefix + "edge_agreement_min"] = float(s["edge_agreement_min"])
        values[prefix + "actor_iou_min"] = float(s["actor_iou_min"])
        values[prefix + "thumbnail_min"] = float(s["thumbnail_min"])
    return values


def internal_verdict(spec: dict[str, Any], values: dict[str, float]) -> tuple[bool, list[str]]:
    """One source of truth: compare emitted values to frozen targets + floors.

    This is the exact comparison visual_contract.py evaluate performs on the
    emitted flat metrics, plus the hard 0.40 sample floor / chroma ceiling /
    gradient band that have no higher-is-better helper mirror.
    """
    failures: list[str] = []
    for key, target in sorted(spec["targets"]["helper_targets"].items()):
        observed = values.get(key)
        if observed is None or float(observed) < float(target):
            failures.append(f"{key}: measured {observed!r} < target {float(target)!r}")
    floors = spec["targets"]["absolute_floors"]
    if float(values.get("internal_min_sample_ssim", 1.0)) < floors["per_shot_ssim_hard_floor"]:
        failures.append("a sample is below the absolute 0.40 SSIM floor")
    if float(values.get("internal_max_chroma_distance", 0.0)) > floors["chroma_hist_distance_max"]:
        failures.append("a sample exceeds the chroma/histogram ceiling")
    grad = float(values.get("internal_mean_gradient_ratio", 1.0))
    if not floors.get("mean_gradient_ratio_min", 0.0) <= grad <= floors.get("mean_gradient_ratio_max", 2.0):
        failures.append("mean gradient ratio outside frozen band")
    return (not failures), failures


def read_contract(contract_path: Path, spec_path: Path | None) -> tuple[dict[str, Any], dict[str, Any]]:
    contract = load_json(require_file(contract_path, "--contract"), "--contract")
    spec: Any = None
    note = contract.get("note")
    if isinstance(note, str):
        try:
            parsed = json.loads(note)
            if isinstance(parsed, dict) and parsed.get("schema") == "bunker_rebuild_visual_contract_spec_v1":
                spec = parsed
        except ValueError:
            spec = None
    if spec is None and spec_path is not None:
        spec = load_json(require_file(spec_path, "--spec"), "--spec")
    if not isinstance(spec, dict):
        raise FrozenFailure("contract has no embedded visual contract spec and no --spec supplied")
    pinned = (((spec.get("provenance") or {}).get("frozen_tool_shas")) or {}).get("metrics/measure.py")
    expected = pinned.get("sha256") if isinstance(pinned, dict) else None
    if not isinstance(expected, str):
        raise FrozenFailure("spec does not pin metrics/measure.py sha256")
    actual = sha256_file(Path(__file__).resolve())
    if actual != expected:
        raise FrozenFailure(f"metrics/measure.py differs from frozen sha: {actual} != {expected}")
    return contract, spec


def score(args: argparse.Namespace) -> int:
    contract: dict[str, Any] | None = None
    spec: dict[str, Any] | None = None
    if args.contract:
        contract, spec = read_contract(Path(args.contract), Path(args.spec) if args.spec else None)

    reference = require_file(Path(args.reference), "--reference")
    breakdown = load_json(require_file(Path(args.breakdown), "--breakdown"), "--breakdown")
    project = load_json(require_file(Path(args.project) / "reference.json", "--project"), "reference.json")
    shots = project.get("shots") or []
    if len(shots) != 14:
        raise BadInput(f"expected 14 reference shots, got {len(shots)}")

    probe = probe_video(reference)
    width, height = int(probe["width"]), int(probe["height"])
    rows = sample_frames(shots)
    if spec is not None:
        expected_rows = spec.get("sampling", {}).get("sample_frames")
        if expected_rows != [
            {k: row[k] for k in ("shot", "frame", "time")} for row in rows
        ]:
            raise FrozenFailure("sample frames differ from frozen spec")

    manifest: dict[tuple[int, int], Path] = {}
    if args.manifest:
        raw = load_json(require_file(Path(args.manifest), "--manifest"), "--manifest")
        entries = raw.get("frames") if isinstance(raw, dict) else raw
        if not isinstance(entries, list):
            raise BadInput("manifest must contain a frames list")
        for entry in entries:
            if not isinstance(entry, dict):
                raise BadInput("manifest frame entry must be an object")
            key = (int(entry["shot"]), int(entry["frame"]))
            path = Path(entry["path"])
            if not path.is_absolute():
                path = Path(args.manifest).resolve().parent / path
            manifest[key] = path

    def generated_path(row: dict[str, Any]) -> Path:
        if (row["shot"], row["frame"]) in manifest:
            return require_file(manifest[(row["shot"], row["frame"])], "manifest frame path")
        if not args.generated_dir:
            raise BadInput("--generated-dir or --manifest is required for score")
        name = args.pattern % (int(row["frame"]) + int(args.frame_offset))
        return require_file(Path(args.generated_dir) / name, "generated frame")

    samples: list[dict[str, Any]] = []
    for row in rows:
        shot_idx = int(row["shot"])
        invalid = build_mask(breakdown, shot_idx - 1, shots[shot_idx - 1], height, width)
        ref_rgb = decode_video_frame(reference, int(row["frame"]), width, height)
        gen_rgb = resize_rgb(decode_image(generated_path(row), width, height), height, width)
        masked = invalid[..., None]
        ref_z = np.where(masked, 0, ref_rgb).astype(np.float64)
        gen_z = np.where(masked, 0, gen_rgb).astype(np.float64)
        valid = ~invalid
        ref_g = luminance(ref_z)
        gen_g = luminance(gen_z)
        _, ref_edge = sobel(ref_g)
        _, gen_edge = sobel(gen_g)
        ref_mag, _ = sobel(ref_g)
        gen_mag, _ = sobel(gen_g)
        d_ref = float(np.mean(ref_edge[valid]))
        d_gen = float(np.mean(gen_edge[valid]))
        edge_ratio = float(d_gen / d_ref) if d_ref > 1e-9 else 0.0
        mag_ref = float(np.mean(ref_mag[valid]))
        mag_gen = float(np.mean(gen_mag[valid]))
        mag_ratio = float(mag_gen / mag_ref) if mag_ref > 1e-9 else 0.0
        ref_actor = actor_boxes(ref_z, valid)
        gen_actor = actor_boxes(gen_z, valid)
        thumb = thumbnail_retention(ref_g, gen_g, invalid)
        next_frame = min(int(row["frame"]) + 1, math.ceil(shots[shot_idx - 1]["ref_t1"] * FPS - 1e-9) - 1)
        next_rgb = resize_rgb(decode_image(generated_path({
            "shot": shot_idx, "frame": next_frame
        }), width, height), height, width) if next_frame != row["frame"] else gen_rgb
        next_g = luminance(np.where(masked, 0, next_rgb).astype(np.float64))
        t_consistency = ssim_gray(gen_g, next_g, valid)
        samples.append({
            "shot": shot_idx,
            "frame": int(row["frame"]),
            "time": row["time"],
            "masked_fraction": float(np.mean(invalid)),
            "ssim": ssim_gray(ref_g, gen_g, valid),
            "edge_density_ref": d_ref,
            "edge_density_generated": d_gen,
            "edge_density_ratio": edge_ratio,
            "mean_gradient_ref": mag_ref,
            "mean_gradient_generated": mag_gen,
            "mean_gradient_ratio": mag_ratio,
            "actor_iou": actor_iou(ref_actor, gen_actor),
            "actor_boxes_reference": ref_actor["boxes"],
            "actor_boxes_generated": gen_actor["boxes"],
            "actor_key_pixels_reference": ref_actor["key_pixels"],
            "actor_key_pixels_generated": gen_actor["key_pixels"],
            "chroma_hist_distance": chroma_distance(ref_z, gen_z, valid),
            "thumbnail_edge_density_ref": thumb["ref_density"],
            "thumbnail_edge_density_generated": thumb["generated_density"],
            "thumbnail_edge_retention": thumb["retention"],
            "two_time_ssim": t_consistency,
        })

    per_shot: list[dict[str, Any]] = []
    for shot_idx in range(1, 15):
        group = [s for s in samples if s["shot"] == shot_idx]
        shot_target = next((t for t in spec["targets"]["per_shot"] if t["shot"] == shot_idx), {}) if spec else {}
        low = float(shot_target.get("edge_ratio_min", 0.75))
        high = float(shot_target.get("edge_ratio_max", 1.35))
        edge_scores = [edge_agreement(s["edge_density_ratio"], low, high) for s in group]
        per_shot.append({
            "shot": shot_idx,
            "ssim": mean([s["ssim"] for s in group]),
            "ssim_min": min(s["ssim"] for s in group),
            "min_sample_ssim": min(s["ssim"] for s in group),
            "edge_density_ratio": mean([s["edge_density_ratio"] for s in group]),
            "edge_ratio_sample_min": min(s["edge_density_ratio"] for s in group),
            "edge_ratio_sample_max": max(s["edge_density_ratio"] for s in group),
            "edge_agreement": mean(edge_scores),
            "edge_agreement_min": min(edge_scores),
            "mean_gradient_ratio": mean([s["mean_gradient_ratio"] for s in group]),
            "actor_iou": mean([s["actor_iou"] for s in group]),
            "actor_iou_min": min(s["actor_iou"] for s in group),
            "chroma_hist_distance": mean([s["chroma_hist_distance"] for s in group]),
            "chroma_hist_distance_max": max(s["chroma_hist_distance"] for s in group),
            "thumbnail_edge_retention": mean([s["thumbnail_edge_retention"] for s in group]),
            "thumbnail_min": min(s["thumbnail_edge_retention"] for s in group),
            "two_time_ssim": mean([s["two_time_ssim"] for s in group]),
            "sample_count": len(group),
        })

    ov_targets = spec["targets"]["overall"] if spec else {}
    ov_low = float(ov_targets.get("min", {}).get("edge_density_ratio", 0.90))
    ov_high = float(ov_targets.get("max", {}).get("edge_density_ratio", 1.20))
    ov_ratio = mean([s["edge_density_ratio"] for s in per_shot])
    overall = {
        "mean_ssim": mean([s["ssim"] for s in per_shot]),
        "edge_density_ratio": ov_ratio,
        "edge_agreement": edge_agreement(ov_ratio, ov_low, ov_high),
        "mean_gradient_ratio": mean([s["mean_gradient_ratio"] for s in per_shot]),
        "actor_iou_mean": mean([s["actor_iou"] for s in per_shot]),
        "chroma_hist_distance": mean([s["chroma_hist_distance"] for s in per_shot]),
        "thumbnail_edge_retention": mean([s["thumbnail_edge_retention"] for s in per_shot]),
        "two_time_ssim": mean([s["two_time_ssim"] for s in per_shot]),
        "masked_fraction_mean": mean([s["masked_fraction"] for s in samples]),
        "min_shot_ssim": min(s["ssim"] for s in per_shot),
    }
    helper_metrics = metric_values(spec, per_shot, overall) if spec else {}
    helper_metrics.update({
        "internal_min_sample_ssim": min(s["ssim"] for s in samples),
        "internal_max_chroma_distance": max(s["chroma_hist_distance"] for s in samples),
        "internal_mean_gradient_ratio": overall["mean_gradient_ratio"],
        "per_shot_ssim": {str(s["shot"]): s["ssim_min"] for s in per_shot},
        "per_shot_edge": {str(s["shot"]): s["edge_agreement_min"] for s in per_shot},
    }) if spec else {}

    failures: list[str] = []
    passed: bool | None = None
    if spec is not None:
        missing_keys = sorted(set(spec["targets"]["helper_targets"]) - set(helper_metrics))
        if missing_keys:
            raise FrozenFailure("scorer does not emit contract target keys: " + ", ".join(missing_keys))
        passed, failures = internal_verdict(spec, helper_metrics)
        for s in per_shot:
            target = next((t for t in spec["targets"]["per_shot"] if t["shot"] == s["shot"]), None)
            if target is None:
                failures.append(f"shot {s['shot']} has no frozen per-shot target")
                continue
            if not (target["edge_ratio_min"] <= s["edge_ratio_sample_min"]
                    and s["edge_ratio_sample_max"] <= target["edge_ratio_max"]):
                failures.append(f"shot {s['shot']} has a sample outside the hard edge-ratio band")
            if not (target["mean_gradient_ratio_min"] <= s["mean_gradient_ratio"]
                    <= target["mean_gradient_ratio_max"]):
                failures.append(f"shot {s['shot']} mean gradient ratio outside target band")
            if s["chroma_hist_distance_max"] > target["chroma_hist_max"]:
                failures.append(f"shot {s['shot']} chroma distance above target")
        passed = not failures

    report = {
        "schema": "bunker_rebuild_visual_metrics_v2",
        "metrics": helper_metrics,
        "contract": str(contract_path) if contract_path else None,
        "contract_sha256": sha256_file(Path(args.contract)) if contract_path else None,
        "measure_sha256": sha256_file(Path(__file__).resolve()),
        "reference": {"path": str(reference), "sha256": sha256_file(reference),
                      "width": width, "height": height, "fps": FPS},
        "mask": {
            "source": "breakdown.packaging.text_cues + breakdown.shots[i].overlay.boxes",
            "rule": "union of bboxes overlapping shot +/-0.25 s, pad 0.006 W/H, dilate 21x21, zeroed in both frames and excluded from every metric",
        },
        "samples": samples,
        "per_shot": per_shot,
        "overall": overall,
        "helper_metrics": helper_metrics,
        "pass": passed,
        "failures": failures,
    }
    report.update(helper_metrics)  # top-level keys for visual_contract.py evaluate
    if args.out:
        out = within_rebuild(Path(args.out), "--out")
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(report, handle, sort_keys=True, indent=1, ensure_ascii=True)
            handle.write("\n")
        report["out"] = str(out)
    if args.metrics_out:
        metrics_out = within_rebuild(Path(args.metrics_out), "--metrics-out")
        metrics_out.parent.mkdir(parents=True, exist_ok=True)
        with metrics_out.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(helper_metrics, handle, sort_keys=True, indent=1, ensure_ascii=True)
            handle.write("\n")
    emit(report)
    return EXIT_OK if passed is None or passed else EXIT_HOLD


def self_test(_args: argparse.Namespace) -> int:
    """Two synthetic images: identical => SSIM 1.0, edge ratio 1.0."""
    rng = np.random.default_rng(20261203)
    base = np.zeros((80, 64, 3), dtype=np.uint8)
    base[:, :, 0] = rng.integers(30, 220, size=(80, 64), dtype=np.uint8)
    base[:, :, 1] = rng.integers(30, 220, size=(80, 64), dtype=np.uint8)
    base[:, :, 2] = rng.integers(30, 220, size=(80, 64), dtype=np.uint8)
    base[20:30, 10:40, :] = (20, 90, 160)  # blue actor-like patch
    identical = base.copy()
    valid = np.ones((80, 64), dtype=bool)
    ga, gb = luminance(base), luminance(identical)
    _, ea = sobel(ga)
    _, eb = sobel(gb)
    ssim = ssim_gray(ga, gb, valid)
    ratio = float(np.mean(eb[valid]) / max(1e-12, np.mean(ea[valid])))
    mag_a, _ = sobel(ga)
    mag_b, _ = sobel(gb)
    mag_ratio = float(np.mean(mag_b[valid]) / max(1e-12, np.mean(mag_a[valid])))
    thumb = thumbnail_retention(ga, gb, ~valid)
    ca = actor_boxes(base.astype(np.float64), valid)
    cb = actor_boxes(identical.astype(np.float64), valid)
    iou_value = actor_iou(ca, cb)
    chroma = chroma_distance(base.astype(np.float64), identical.astype(np.float64), valid)
    result = {
        "schema": "bunker_rebuild_visual_metrics_selftest_v1",
        "images": "two identical deterministic synthetic RGB arrays (80x64)",
        "ssim": ssim,
        "edge_density_ratio": ratio,
        "mean_gradient_ratio": mag_ratio,
        "actor_box_iou": iou_value,
        "chroma_hist_distance": chroma,
        "thumbnail_edge_retention": thumb["retention"],
        "sane": bool(ssim == 1.0 and abs(ratio - 1.0) < 1e-9
                     and abs(mag_ratio - 1.0) < 1e-9
                     and iou_value == 1.0 and chroma == 0.0
                     and abs(thumb["retention"] - 1.0) < 1e-9),
    }
    emit(result)
    return EXIT_OK if result["sane"] else EXIT_HOLD


def _strip_comments(text: str, suffix: str) -> str:
    """Remove comments/docstrings only; keep executable string literals."""
    text = re.sub(r'""".*?"""', " ", text, flags=re.S)
    text = re.sub(r"'''.*?'''", " ", text, flags=re.S)
    if suffix == ".py":
        return re.sub(r"(?m)(?<![A-Za-z0-9_\"'])#.*$", " ", text)
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"(?m)//.*$", " ", text)


def guard(args: argparse.Namespace) -> int:
    contract, spec = read_contract(Path(args.contract), Path(args.spec) if args.spec else None)
    offenders: list[str] = []
    sidecar = REBUILD / "visual_contract.sha256"
    if not sidecar.is_file():
        offenders.append(f"missing sidecar {sidecar}")
    else:
        lines = {}
        for line in sidecar.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 2:
                lines[parts[1]] = parts[0]
        frozen = spec.get("provenance", {}).get("frozen_files") or spec.get("frozen_files") or {}
        rels = (
            frozen.get("contract", ""),
            frozen.get("measure", ""),
            frozen.get("spec", ""),
        )
        if not all(rels):
            offenders.append("spec has no complete frozen_files list")
        for rel in rels:
            if not rel:
                continue
            expected = lines.get(rel)
            if not (REPO / rel).is_file():
                offenders.append(f"frozen file missing: {rel}")
                continue
            actual = sha256_file(REPO / rel)
            if expected != actual or expected is None:
                offenders.append(f"sidecar mismatch for {rel}")
    for record in spec["provenance"]["render_input_files"]:
        path = Path(record["path"])
        if not path.is_absolute():
            path = REPO / path
        if not path.is_file():
            offenders.append(f"render input missing: {path}")
        elif sha256_file(path) != record["sha256"]:
            offenders.append(f"render input hash changed: {path}")
    appendix = REBUILD / "render_inputs.json"
    if appendix.is_file():
        extra = load_json(appendix, "render_inputs.json")
        for record in extra.get("files", []):
            path = Path(record["path"])
            if not path.is_absolute():
                path = REPO / path
            if not path.is_file() or sha256_file(path) != record.get("sha256"):
                offenders.append(f"post-freeze render input hash changed or missing: {path}")
    scene_roots = []
    for raw in (args.scene_dir or spec["guard"]["scene_roots"]):
        path = Path(raw)
        scene_roots.append(path if path.is_absolute() else REPO / path)
    checked = 0
    for root in scene_roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if path.suffix not in (".py", ".ts", ".tsx", ".js", ".jsx") or not path.is_file():
                continue
            checked += 1
            text = _strip_comments(path.read_text(encoding="utf-8", errors="replace"), path.suffix)
            for pattern, label in FORBIDDEN_SCENE_PATTERNS:
                if re.search(pattern, text, flags=re.I):
                    offenders.append(f"{path}: {label} ({pattern})")
    result = {
        "ok": not offenders,
        "scene_modules_checked": checked,
        "render_inputs_checked": len(spec["provenance"]["render_input_files"]),
        "offenders": offenders,
        "contract": str(Path(args.contract)),
    }
    emit(result)
    return EXIT_OK if not offenders else EXIT_FROZEN


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sc = sub.add_parser("score", help="score generated frames against reference")
    sc.add_argument("--reference", default=str(DEFAULT_REFERENCE))
    sc.add_argument("--breakdown", default=str(DEFAULT_BREAKDOWN))
    sc.add_argument("--project", default=str(DEFAULT_PROJECT))
    sc.add_argument("--contract", default=str(DEFAULT_CONTRACT))
    sc.add_argument("--spec")
    sc.add_argument("--generated-dir")
    sc.add_argument("--pattern", default="frame_%06d.png")
    sc.add_argument("--frame-offset", type=int, default=0)
    sc.add_argument("--manifest")
    sc.add_argument("--out", default=str(DEFAULT_OUT))
    sc.add_argument("--metrics-out", help="flat verdict metrics JSON for visual_contract.py evaluate (must be inside rebuild/)")
    sc.set_defaults(func=score)
    st = sub.add_parser("self-test", help="synthetic identical-image sanity check")
    st.set_defaults(func=self_test)
    gd = sub.add_parser("guard", help="verify frozen files and scene-module inputs")
    gd.add_argument("--contract", default=str(DEFAULT_CONTRACT))
    gd.add_argument("--spec")
    gd.add_argument("--scene-dir", action="append")
    gd.set_defaults(func=guard)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        return int(args.func(args))
    except FrozenFailure as exc:
        emit({"ok": False, "status": "FROZEN", "error": str(exc)})
        return EXIT_FROZEN
    except BadInput as exc:
        emit({"ok": False, "status": "BAD_INPUT", "error": str(exc)})
        return EXIT_BAD_INPUT
    except Exception as exc:  # pragma: no cover - defensive
        emit({"ok": False, "status": "INTERNAL", "error": repr(exc)})
        return EXIT_INTERNAL


if __name__ == "__main__":
    sys.exit(main())
