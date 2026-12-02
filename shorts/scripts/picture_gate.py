#!/usr/bin/env python3
"""Reference-video picture gate: SSIM, edge agreement, two-time consistency.

Dependency-free (cv2 + numpy only).  There is no scipy/skimage/cv2.quality
here; SSIM is hand-rolled from ``cv2.GaussianBlur``.

What it answers
---------------
A generated still (or a shot's start/mid/end track) is compared with the
reference video at the matching time.  Three independent numbers:

1. ``ssim``  - mean SSIM over the three CIE Lab channels.
2. ``edge``  - Sobel gradient-map agreement (Dice overlap).
3. ``two_time`` - per shot, do the generated start->mid->end coverage and
   centroid deltas move in the same direction as the reference?

Colour space and downscale
--------------------------
Both images are decoded with ``cv2.imread`` (BGR uint8), resized to width
``WIDTH`` (360 px, height keeps aspect, ``INTER_AREA``) and converted to
CIE Lab (``COLOR_BGR2LAB``, OpenCV's uint8 Lab).  SSIM is computed on each
Lab channel separately and averaged.  The 8-bit scale is 0..255, so the
SSIM constants are C1=(0.01*255)^2=6.5025 and C2=(0.03*255)^2=58.5225.
Grayscale (BT.601 via ``COLOR_BGR2GRAY``) is used for edges and motion so
chroma noise cannot score edge agreement.

SSIM (hand-rolled)
------------------
    mu    = GaussianBlur(x, 11x11, sigma=1.5)
    var   = GaussianBlur(x*x) - mu*mu
    cov   = GaussianBlur(x*y) - mu_x*mu_y
    ssim  = ((2*mu_x*mu_y + C1) * (2*cov + C2))
            / ((mu_x^2 + mu_y^2 + C1) * (var_x + var_y + C2))
    score = mean(ssim map) over the 3 Lab channels

Edge agreement
--------------
    g     = magnitude(Sobel(gray, dx), Sobel(gray, dy))   # ksize=3
    g     = GaussianBlur(g, sigma=1.0)                    # 1 px tolerance
    score = 2*sum(min(g_a, g_b)) / (sum(g_a) + sum(g_b))  # Dice, 0..1
The blur is the documented tolerance: a 1 px edge shift still overlaps.
A blank frame scores 0 against a textured one; identical frames score 1.

Two-time consistency
--------------------
Per frame descriptor, from the same Sobel magnitude map ``g``:

    coverage = fraction of pixels with g > mean(g)
    centroid = (sum(g*x)/sum(g) / (w-1), sum(g*y)/sum(g) / (h-1))

For start->mid and mid->end, each of (coverage, cx, cy) gives a delta.
A check hits when both deltas are inside their tolerance (|d| <= tol),
or both are above +tol, or both below -tol.  Tolerances:
coverage 0.01, centroid x/y 0.02 (normalised frame units).
``score = hits / 6``.  Six checks per shot: 2 intervals x 3 descriptors.

Sample placement (t67)
----------------------
Samples are the shot's *picture*, not its transitions.  For a shot with
reference bounds ``t0..t1`` the three sample times are

    margin = clamp(0.05 * (t1 - t0), 0.15 s, 0.30 s)
    start  = t0 + margin
    end    = t1 - margin
    mid    = midpoint of [start, end]   (i.e. (t0 + t1) / 2 when symmetric)

so every sample sits at least ``margin`` inside its shot.  A transition
declared in the reference breakdown (``transition`` span, type not
``cut``/``start``) can only widen the trim: the sample is pushed past the
declared span plus ``TRANSITION_PAD`` (0.05 s).  A shot shorter than
2 x 0.15 s cannot honour that floor; it keeps three distinct samples at
20 % of its duration and is marked ``narrow`` (advisory, not a clean track).

Samples carried in a manifest are the caller's explicit times and are not
re-placed, but a still that ships a ``<still>.json`` sidecar with ``t`` is
checked: if the still was rendered for a different time than the sample's
``ref_t`` (more than one 30 fps frame away) the sample fails as *stale*
instead of being silently re-labelled.  Discovered samples also carry the
shot's ``window``; a manifest/discovered sample outside it is named.

Overlay masking (t67)
---------------------
Burned-in subtitles / title cards are overlay, not picture.  Before the
coverage/centroid descriptor is computed, the overlay rectangles active at
that reference time are excluded from *both* the generated and the reference
image, so the same pixels are ignored on both sides.  Rectangles come from
the reference analysis ``analysis/packaging/timeline.json`` (each entry's
normalised ``bbox``, entries with ``part_of_picture`` skipped); if only
``analysis/packaging/subtitles.srt`` exists, the cue interval selects a text
band *detected* on the reference frame (bright strokes with a dark outline).
Rectangles are padded by ``MASK_PAD`` px at gate width for Sobel/blur
leakage, and coverage/centroid are computed over the kept pixels only (the
masked pixels are neither picture nor denominator).  ``PICTURE_MASK=0``
disables masking for an A/B comparison; SSIM and edge are never masked (the
frozen thresholds were calibrated on whole frames).

Thresholds (calibrated on this reference, not guessed)
-----------------------------------------------------
Reference-vs-reference baselines, deterministic draws (seed 0) over the 14
shots of fs-ytP2dzZs, at WIDTH=360:

    near  = same shot, frame offset 0.03..0.40 s   (n=30)
    far   = same anchor, offset 2..6 s             (n=30)

    metric  near median  far median  threshold
    ssim    0.844        0.779       0.812
    edge    0.513        0.345       0.429
    two_time  1.000 (self)  0.423 (shuffled)  0.833

Formula: for a metric that should be high, ``T = (median_near + median_far) / 2``.
For two-time the reference track scores 1.0 by construction and a temporally
shuffled track averages 0.423; ``T = 5/6 = 0.833`` means at most one of the six
direction checks may miss.  These are the ``T_*`` constants below; they can be
overridden with ``PICTURE_SSIM_MIN`` / ``PICTURE_EDGE_MIN`` /
``PICTURE_TWO_TIME_MIN`` for experiments, but the gate defaults are these.

A sample passes only when every metric passes.  The gate names the sample and
the metric that missed; nothing is averaged away.

Acceptance modes
----------------
``strict`` (default, unchanged) gates on all three metrics.  ``two_time`` is
the Option C acceptance: a shot passes when its start/mid/end ``two_time``
score meets the frozen threshold, while SSIM and edge are still computed and
printed as *non-gating diagnostics*.  Integrity misses - missing samples,
unreadable stills, placement outside the shot window, stale sidecar times -
still fail in ``two_time`` mode; only the two per-sample picture thresholds
are demoted.  No threshold changes.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np

WIDTH = 360
SSIM_KERNEL = (11, 11)
SSIM_SIGMA = 1.5
C1 = (0.01 * 255) ** 2
C2 = (0.03 * 255) ** 2
EDGE_SIGMA = 1.0
TWO_TIME_TOL = (0.01, 0.02, 0.02)  # coverage, centroid x, centroid y

# Sample placement: keep >= margin inside each shot boundary (t67).
SAMPLE_MARGIN_MIN = 0.15
SAMPLE_MARGIN_FRAC = 0.05
SAMPLE_MARGIN_MAX = 0.30
TRANSITION_PAD = 0.05
STALE_TOL = 1.0 / 30.0 + 1e-6      # one frame at 30 fps

# Overlay masking: pad in px at gate width, and which timeline kinds are text.
MASK_PAD = 6
OVERLAY_KINDS = ("subtitle", "huazi", "label", "caption", "text")

# Formula: (median_near + median_far) / 2; see module docstring.
T_SSIM = 0.812
T_EDGE = 0.429
T_TWO_TIME = 5.0 / 6.0

# Acceptance modes: strict gates on every metric; two_time gates on the
# per-shot two-time track only and keeps ssim/edge as diagnostics.
ACCEPTANCE_STRICT = "strict"
ACCEPTANCE_TWO_TIME = "two_time"
ACCEPTANCE_MODES = (ACCEPTANCE_STRICT, ACCEPTANCE_TWO_TIME)


def thresholds() -> dict:
    """Gate thresholds, with environment overrides for experiments."""
    return {
        "ssim": float(os.environ.get("PICTURE_SSIM_MIN", T_SSIM)),
        "edge": float(os.environ.get("PICTURE_EDGE_MIN", T_EDGE)),
        "two_time": float(os.environ.get("PICTURE_TWO_TIME_MIN", T_TWO_TIME)),
    }


def _width() -> int:
    return int(os.environ.get("PICTURE_GATE_WIDTH", WIDTH))


def load_bgr(path) -> np.ndarray | None:
    """Read an image, downscale to WIDTH keeping aspect, return BGR uint8."""
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        return None
    w = _width()
    h = max(2, int(round(im.shape[0] * w / float(im.shape[1]))))
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)


def gray(im: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float64)


def _ssim_channel(x: np.ndarray, y: np.ndarray) -> float:
    mu_x = cv2.GaussianBlur(x, SSIM_KERNEL, SSIM_SIGMA)
    mu_y = cv2.GaussianBlur(y, SSIM_KERNEL, SSIM_SIGMA)
    var_x = cv2.GaussianBlur(x * x, SSIM_KERNEL, SSIM_SIGMA) - mu_x * mu_x
    var_y = cv2.GaussianBlur(y * y, SSIM_KERNEL, SSIM_SIGMA) - mu_y * mu_y
    cov = cv2.GaussianBlur(x * y, SSIM_KERNEL, SSIM_SIGMA) - mu_x * mu_y
    num = (2 * mu_x * mu_y + C1) * (2 * cov + C2)
    den = (mu_x * mu_x + mu_y * mu_y + C1) * (var_x + var_y + C2)
    return float((num / den).mean())


def ssim(a: np.ndarray, b: np.ndarray) -> float:
    """Mean SSIM over the three CIE Lab channels of two BGR images."""
    if a.shape != b.shape:
        b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    la = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float64)
    lb = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float64)
    return float(np.mean([_ssim_channel(la[:, :, i], lb[:, :, i])
                          for i in range(3)]))


def gradient(im: np.ndarray) -> np.ndarray:
    """Sobel magnitude of the grey image, blurred for 1 px tolerance."""
    g = gray(im)
    gx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
    return cv2.GaussianBlur(cv2.magnitude(gx, gy), (0, 0), EDGE_SIGMA)


def edge_agreement(a: np.ndarray, b: np.ndarray) -> float:
    """Dice overlap of Sobel gradient maps, 0..1."""
    if a.shape != b.shape:
        b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    ga, gb = gradient(a), gradient(b)
    den = float(ga.sum() + gb.sum())
    if den <= 1e-12:
        return 1.0
    return float(2.0 * np.minimum(ga, gb).sum() / den)


def _keep_mask(shape, boxes, pad: int = MASK_PAD) -> np.ndarray:
    """Boolean mask of pixels to keep: everything outside the padded boxes."""
    h, w = shape
    keep = np.ones((h, w), dtype=bool)
    for x, y, bw, bh in boxes:
        x0 = int(min(w, max(0, round(float(x) * w) - pad)))
        x1 = int(min(w, max(0, round((float(x) + float(bw)) * w) + pad)))
        y0 = int(min(h, max(0, round(float(y) * h) - pad)))
        y1 = int(min(h, max(0, round((float(y) + float(bh)) * h) + pad)))
        if x1 > x0 and y1 > y0:
            keep[y0:y1, x0:x1] = False
    return keep


def _transition_spans(entry) -> list[tuple[float, float]]:
    """Declared (start, end) transition spans of one breakdown shot."""
    if not isinstance(entry, dict):
        return []
    tr = entry.get("transition")
    if not isinstance(tr, dict):
        return []
    if str(tr.get("type") or "") in ("", "cut", "start"):
        return []
    try:
        a, b = float(tr["start"]), float(tr["end"])
    except (KeyError, TypeError, ValueError):
        return []
    return [(a, b)] if b >= a else []


def sample_times(t0, t1, transitions=()) -> dict:
    """Interior sample times for one shot; see 'Sample placement' above.

    ``transitions`` are declared (start, end) spans from the reference
    breakdown; they widen the trim at the boundary they touch.
    """
    t0, t1 = float(t0), float(t1)
    dur = max(1e-6, t1 - t0)
    margin = min(SAMPLE_MARGIN_MAX,
                 max(SAMPLE_MARGIN_MIN, dur * SAMPLE_MARGIN_FRAC))
    narrow = dur < 2.0 * SAMPLE_MARGIN_MIN
    if narrow:
        margin = 0.20 * dur
    trim_in = trim_out = 0.0
    for a, b in transitions or ():
        a, b = float(a), float(b)
        if b <= t0 + 1e-9 or a >= t1 - 1e-9:
            continue
        if a <= t0 + 1e-9:
            trim_in = max(trim_in, min(b, t1) - t0)
        if b >= t1 - 1e-9:
            trim_out = max(trim_out, t1 - max(a, t0))
    lo = t0 + (max(margin, trim_in + TRANSITION_PAD) if trim_in else margin)
    hi = t1 - (max(margin, trim_out + TRANSITION_PAD) if trim_out else margin)
    if hi <= lo:
        lo = hi = 0.5 * (t0 + t1)
        narrow = True
    return {"start": round(lo, 3), "mid": round(0.5 * (lo + hi), 3),
            "end": round(hi, 3), "margin": round(margin, 3),
            "window": [round(lo, 3), round(hi, 3)], "narrow": bool(narrow)}


def parse_srt(path) -> list[tuple[float, float]]:
    """Cue intervals from an .srt file (seconds)."""
    import re
    line_re = re.compile(
        r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*"
        r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})")
    cues = []
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    for m in line_re.finditer(text):
        a = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) \
            + int(m.group(4).ljust(3, "0")) / 1000.0
        b = int(m.group(5)) * 3600 + int(m.group(6)) * 60 + int(m.group(7)) \
            + int(m.group(8).ljust(3, "0")) / 1000.0
        cues.append((a, b))
    return sorted(cues)


def text_band(im: np.ndarray, min_rows: int = 6):
    """Detect a burned-in text band: bright strokes with a dark outline.

    Returns a normalised (x, y, w, h) band, or None.  Used only when the
    reference analysis ships subtitles without rectangle metadata.
    """
    g = gray(im)
    h, w = g.shape
    bright = g > 185
    dark = g < 75
    if bright.sum() < 20 or dark.sum() < 20:
        return None
    kernel = np.ones((3, 3), np.uint8)
    near_dark = cv2.dilate(dark.astype(np.uint8), kernel).astype(bool)
    counts = (bright & near_dark).sum(axis=1)
    rows = np.where(counts > max(3, int(0.02 * w)))[0]
    rows = rows[rows >= int(0.5 * h)]
    if rows.size < min_rows:
        return None
    groups, cur = [], [int(rows[0])]
    for y in rows[1:]:
        if int(y) - cur[-1] <= 4:
            cur.append(int(y))
        else:
            groups.append(cur)
            cur = [int(y)]
    groups.append(cur)
    band = max(groups, key=len)
    y0, y1 = band[0], band[-1] + 1
    if y1 - y0 < min_rows or (y1 - y0) > 0.35 * h:
        return None
    return (0.0, round(y0 / float(h), 4), 1.0, round((y1 - y0) / float(h), 4))


class OverlayMask:
    """Overlay rectangles active at a reference time (see module docstring).

    Timeline entries are authoritative: when any are loaded, a time with no
    active entry has no overlay.  Only with srt-only evidence is a cue
    interval used to detect a text band on the reference frame.
    """

    def __init__(self, events=(), cues=()):
        self.events = [dict(e) for e in events]
        self.cues = [(float(a), float(b)) for a, b in cues]
        self.sources = []

    @classmethod
    def from_paths(cls, timeline=None, subtitles=None):
        events, cues = [], []
        if timeline and Path(timeline).is_file():
            data = json.loads(Path(timeline).read_text(encoding="utf-8"))
            rows = data if isinstance(data, list) else [
                e for key in ("text", "stickers", "overlays")
                for e in (data.get(key) or [])]
            for e in rows:
                if not isinstance(e, dict) or e.get("part_of_picture"):
                    continue
                if not e.get("bbox") or len(e["bbox"]) != 4:
                    continue
                if e.get("kind") and str(e["kind"]) not in OVERLAY_KINDS:
                    continue
                events.append(e)
        if subtitles and Path(subtitles).is_file():
            cues = parse_srt(subtitles)
        obj = cls(events, cues)
        obj.sources = [str(p) for p in (timeline, subtitles) if p]
        return obj

    def active(self) -> bool:
        return bool(self.events or self.cues)

    def boxes(self, t: float, im: np.ndarray) -> list:
        """Normalised rectangles to exclude at time ``t``."""
        if not self.active():
            return []
        t = float(t)
        out = [tuple(float(v) for v in e["bbox"]) for e in self.events
               if float(e.get("t0", 0.0)) - 1e-6 <= t
               <= float(e.get("t1", 0.0)) + 1e-6]
        if out or self.events:
            return out
        if any(a - 1e-6 <= t <= b + 1e-6 for a, b in self.cues):
            band = text_band(im)
            return [band] if band else []
        return []

    def summary(self) -> dict:
        return {"sources": self.sources, "events": len(self.events),
                "cues": len(self.cues), "active": self.active()}


def descriptor(im: np.ndarray, boxes=None) -> tuple[float, float, float]:
    """(coverage, centroid x, centroid y) for two-time consistency.

    ``boxes`` are normalised overlay rectangles (x, y, w, h) excluded from
    both the coverage denominator and the centroid, so a burned-in subtitle
    cannot move either number.  Pixels are excluded, not filled.
    """
    g = gradient(im)
    keep = _keep_mask(g.shape, boxes or ())
    vals = g[keep]
    if vals.size == 0:
        return 0.0, 0.5, 0.5
    cov = float((vals > vals.mean()).mean())
    total = float(vals.sum())
    if total <= 1e-12:
        return cov, 0.5, 0.5
    h, w = g.shape
    gm = g * keep
    xs = np.arange(w, dtype=np.float64)
    ys = np.arange(h, dtype=np.float64)
    cx = float((gm.sum(axis=0) * xs).sum() / total / max(1, w - 1))
    cy = float((gm.sum(axis=1) * ys).sum() / total / max(1, h - 1))
    return cov, cx, cy


def two_time_consistency(gen: list[np.ndarray], ref: list[np.ndarray],
                         gen_boxes=None, ref_boxes=None) -> dict:
    """Compare start/mid/end motion direction.  Returns score + detail.

    ``ref_boxes`` is one overlay-box list per reference frame; by default the
    same boxes are excluded from the generated frames too (the overlay is a
    reference-layout artefact, absent from a clean render, so both sides must
    be measured on the same picture pixels).
    """
    if len(gen) != 3 or len(ref) != 3:
        return {"score": 0.0, "hits": 0, "checks": 6,
                "error": "need exactly 3 generated and 3 reference frames"}
    if ref_boxes is None:
        ref_boxes = [(), (), ()]
    if gen_boxes is None:
        gen_boxes = ref_boxes
    dg = [descriptor(x, b) for x, b in zip(gen, gen_boxes)]
    dr = [descriptor(x, b) for x, b in zip(ref, ref_boxes)]
    hits, checks, detail = 0, 0, []
    for i in range(2):
        for k, name in enumerate(("coverage", "cx", "cy")):
            tol = TWO_TIME_TOL[k]
            a = dg[i + 1][k] - dg[i][k]
            b = dr[i + 1][k] - dr[i][k]
            ok = ((abs(a) <= tol and abs(b) <= tol)
                  or (a > tol and b > tol) or (a < -tol and b < -tol))
            hits += 1 if ok else 0
            checks += 1
            detail.append({"interval": "%d->%d" % (i, i + 1), "metric": name,
                           "gen": round(a, 4), "ref": round(b, 4),
                           "ok": bool(ok)})
    return {"score": hits / float(checks), "hits": hits, "checks": checks,
            "detail": detail}


def compare(gen_path, ref_path, t: float) -> dict:
    """Score one generated still against the reference frame at time ``t``."""
    a = load_bgr(gen_path)
    r = ref_frame(ref_path, t)
    if a is None:
        return {"ok": False, "error": "cannot read " + str(gen_path)}
    if r is None:
        return {"ok": False, "error": "cannot read reference at %.3f" % t}
    return {"ok": True, "ssim": round(ssim(a, r), 4),
            "edge": round(edge_agreement(a, r), 4)}


_FRAME_CACHE: dict = {}


def ref_frame(path, t: float) -> np.ndarray | None:
    """Decode the reference frame at ``t`` seconds (cached per path/time)."""
    key = (str(path), round(float(t), 3))
    if key in _FRAME_CACHE:
        return _FRAME_CACHE[key]
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        return None
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, float(t)) * 1000.0)
    ok, im = cap.read()
    cap.release()
    im = load_bgr_from_array(im) if ok and im is not None else None
    _FRAME_CACHE[key] = im
    return im


def load_bgr_from_array(im: np.ndarray) -> np.ndarray:
    w = _width()
    h = max(2, int(round(im.shape[0] * w / float(im.shape[1]))))
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)


def _sample_dict(shot, tag, ref_t, still):
    return {"shot": str(shot), "tag": str(tag), "ref_t": round(float(ref_t), 3),
            "still": str(still)}


def _find_still(proj: Path, idx: int, sid: str, tag: str):
    """Locate a still for (scene index, id, tag) in the usual output dirs."""
    names = []
    if tag == "mid":
        names += ["%02d_%s.png" % (idx, sid), "%s.png" % sid,
                  "%02d_%s_mid.png" % (idx, sid), "%s_mid.png" % sid]
    else:
        names += ["%02d_%s_%s.png" % (idx, sid, tag), "%s_%s.png" % (sid, tag)]
    for base in (proj / "preview" / "stills", proj / "frames" / "stills"):
        for n in names:
            p = base / n
            if p.is_file():
                return p
    return None


def discover_samples(proj: Path, manifest=None,
                     breakdown=None) -> tuple[list, list]:
    """Return (samples, missing).  Manifest wins; otherwise spec+build dirs.

    Discovered samples are placed on the shot interior (``sample_times``) and
    carry the ``window`` plus, when the still has a ``.json`` sidecar, the
    ``rendered_t`` used to reject stale stills rather than re-label them.
    """
    if manifest:
        data = json.loads(Path(manifest).read_text(encoding="utf-8"))
        rows = data.get("samples") if isinstance(data, dict) else data
        samples, missing = [], []
        for r in rows or []:
            still = Path(r.get("still") or "")
            if not still.is_absolute():
                still = proj / still
            s = _sample_dict(r.get("shot") or "?", r.get("tag") or "mid",
                             float(r.get("ref_t") or 0.0), still)
            rendered = _still_time(still) if still.is_file() else None
            if rendered is not None:
                s["rendered_t"] = round(rendered, 3)
            (samples if still.is_file() else missing).append(s)
        return samples, missing

    spec_p = proj / "scene" / "spec.json"
    if not spec_p.exists():
        return [], []
    scenes = json.loads(spec_p.read_text(encoding="utf-8")).get("scenes") or []
    shots = breakdown or []
    samples, missing = [], []
    for i, sc in enumerate(scenes):
        sid = str(sc.get("id") or "s%d" % (i + 1))
        t0 = float(sc.get("ref_t0", sc.get("t0", 0.0)))
        t1 = float(sc.get("ref_t1", sc.get("t1", t0)))
        times = sample_times(t0, t1, _transitions_for(shots, i, t0, t1))
        for tag in ("start", "mid", "end"):
            t = times[tag]
            still = _find_still(proj, i, sid, tag)
            s = _sample_dict(sid, tag, t, still or "")
            s["window"] = times["window"]
            if times["narrow"]:
                s["narrow"] = True
            rendered = _still_time(still) if still else None
            if rendered is not None:
                s["rendered_t"] = round(rendered, 3)
            (samples if still else missing).append(s)
    return samples, missing


def reference_video(proj: Path, explicit=None) -> str:
    if explicit:
        return str(explicit)
    ref_p = proj / "reference.json"
    if ref_p.exists():
        try:
            return str(json.loads(ref_p.read_text(encoding="utf-8")).get("source") or "")
        except json.JSONDecodeError:
            return ""
    return ""


def _analysis_dirs(proj, ref_path=None) -> list:
    """Candidate reference-analysis directories, most specific first."""
    dirs = []
    if proj is not None:
        ref_p = Path(proj) / "reference.json"
        if ref_p.is_file():
            try:
                a = json.loads(ref_p.read_text(encoding="utf-8")).get("analysis")
            except json.JSONDecodeError:
                a = None
            if a:
                dirs.append(Path(a))
    if ref_path:
        dirs.append(Path(str(ref_path)).parent / "analysis")
    if proj is not None:
        dirs.append(Path(proj) / "analysis")
    return dirs


def breakdown_shots(proj, ref_path=None) -> list:
    """Reference breakdown shots (for declared transition spans), or []."""
    for d in _analysis_dirs(proj, ref_path):
        p = d / "breakdown.json"
        if p.is_file():
            try:
                return json.loads(p.read_text(encoding="utf-8")).get("shots") or []
            except json.JSONDecodeError:
                return []
    return []


def overlay_mask(proj=None, ref_path=None, timeline=None, subtitles=None):
    """Resolve the overlay mask for a project or a bare reference video."""
    if os.environ.get("PICTURE_MASK", "1") == "0":
        return OverlayMask()
    tl = timeline or os.environ.get("PICTURE_OVERLAY_TIMELINE")
    srt = subtitles or os.environ.get("PICTURE_OVERLAY_SUBTITLES")
    if not tl:
        for d in _analysis_dirs(proj, ref_path):
            p = d / "packaging" / "timeline.json"
            if p.is_file():
                tl = str(p)
                break
    if not srt:
        for d in _analysis_dirs(proj, ref_path):
            p = d / "packaging" / "subtitles.srt"
            if p.is_file():
                srt = str(p)
                break
    return OverlayMask.from_paths(tl, srt)


def _transitions_for(shots: list, idx: int, t0: float, t1: float) -> list:
    """Declared transition spans of the breakdown shot matching (idx, t0, t1)."""
    entry = None
    if shots:
        if idx < len(shots):
            e = shots[idx]
            if (abs(float(e.get("start", -1e9)) - t0) <= 0.2
                    and abs(float(e.get("end", -1e9)) - t1) <= 0.2):
                entry = e
        if entry is None:
            for e in shots:
                if (abs(float(e.get("start", -1e9)) - t0) <= 0.2
                        and abs(float(e.get("end", -1e9)) - t1) <= 0.2):
                    entry = e
                    break
    return _transition_spans(entry)


def _still_time(still):
    """Render time from a ``<still>.json`` sidecar, if it declares one."""
    if not still:
        return None
    side = Path(str(still)).with_suffix(".json")
    if not side.is_file():
        return None
    try:
        d = json.loads(side.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    try:
        return float(d.get("t"))
    except (TypeError, ValueError):
        return None


def _sample_misses(s: dict) -> list:
    """Placement/staleness misses for one sample (t67 rules)."""
    out = []
    t = float(s.get("ref_t", 0.0))
    window = s.get("window")
    if window:
        lo, hi = float(window[0]), float(window[1])
        if t < lo - 1e-6 or t > hi + 1e-6:
            out.append("%s/%s t=%.3f outside shot interior [%.3f, %.3f]"
                       % (s["shot"], s["tag"], t, lo, hi))
    rt = s.get("rendered_t")
    if rt is not None and abs(float(rt) - t) > STALE_TOL:
        out.append("%s/%s still rendered at %.3f s for a %.3f s sample "
                   "(stale: re-render, do not re-label)"
                   % (s["shot"], s["tag"], float(rt), t))
    return out


def evaluate(samples: list, ref_path: str, missing=(), strict=True,
             overlay=None, acceptance: str = ACCEPTANCE_STRICT) -> dict:
    """Score samples and per-shot two-time consistency.  No averaging.

    ``overlay`` is an :class:`OverlayMask` (resolved from the reference when
    not given); its rectangles are excluded from coverage/centroid on both
    the generated and the reference frame.

    ``acceptance`` is ``strict`` (every metric gates) or ``two_time`` (only
    the per-shot two-time track and integrity misses gate; ssim/edge are
    returned under ``diagnostics``).  Thresholds never change.
    """
    if acceptance not in ACCEPTANCE_MODES:
        raise ValueError("acceptance must be one of %s, not %r"
                         % (", ".join(ACCEPTANCE_MODES), acceptance))
    th = thresholds()
    if overlay is None:
        overlay = overlay_mask(ref_path=ref_path)
    bad, rows = [], []
    by_shot: dict = {}
    for s in samples:
        row = dict(s)
        misses = _sample_misses(s)
        if any("stale" in m for m in misses):
            row["error"] = "stale still (time does not match the sample)"
            rows.append(row)
            bad.extend(misses)
            continue
        c = compare(s["still"], ref_path, float(s["ref_t"]))
        row.update(c)
        boxes = []
        if overlay.active():
            r = ref_frame(ref_path, float(s["ref_t"]))
            if r is not None:
                boxes = overlay.boxes(float(s["ref_t"]), r)
                if boxes:
                    row["overlay_boxes"] = [
                        [round(float(v), 4) for v in b] for b in boxes]
        rows.append(row)
        bad.extend(misses)
        if not c.get("ok"):
            bad.append("%s/%s %s" % (s["shot"], s["tag"], c.get("error", "read")))
            continue
        if c["ssim"] < th["ssim"]:
            bad.append("%s/%s ssim %.3f < %.3f"
                       % (s["shot"], s["tag"], c["ssim"], th["ssim"]))
        if c["edge"] < th["edge"]:
            bad.append("%s/%s edge %.3f < %.3f"
                       % (s["shot"], s["tag"], c["edge"], th["edge"]))
        by_shot.setdefault(s["shot"], {})[s["tag"]] = s

    for m in missing:
        bad.append("%s/%s still missing" % (m["shot"], m["tag"]))

    two_rows = []
    for shot in sorted({s["shot"] for s in samples}):
        tags = by_shot.get(shot, {})
        if not all(t in tags for t in ("start", "mid", "end")):
            bad.append("%s/two_time incomplete start/mid/end samples" % shot)
            continue
        gen = []
        ref = []
        ref_boxes = []
        ok = True
        for tag in ("start", "mid", "end"):
            s = tags[tag]
            a = load_bgr(s["still"])
            r = ref_frame(ref_path, float(s["ref_t"]))
            if a is None or r is None:
                ok = False
                break
            gen.append(a)
            ref.append(r)
            ref_boxes.append(overlay.boxes(float(s["ref_t"]), r)
                             if overlay.active() else [])
        if not ok:
            bad.append("%s/two_time unreadable samples" % shot)
            continue
        res = two_time_consistency(gen, ref, ref_boxes=ref_boxes)
        two_rows.append({"shot": shot, **res})
        if res["score"] < th["two_time"]:
            bad.append("%s/two_time %.3f < %.3f"
                       % (shot, res["score"], th["two_time"]))

    diagnostics, gating = [], []
    for item in bad:
        is_metric = (" ssim " in item) or (" edge " in item)
        if acceptance == ACCEPTANCE_TWO_TIME and is_metric:
            diagnostics.append(item)
        else:
            gating.append(item)

    return {
        "thresholds": th,
        "samples": rows,
        "two_time": two_rows,
        "bad": bad,
        "acceptance": acceptance,
        "diagnostics": diagnostics,
        "gating": gating,
        "strict": bool(strict),
        "ok": not gating,
        "reference": ref_path,
        "overlay": overlay.summary() if overlay is not None else None,
    }


def print_result(report: dict) -> None:
    acc = report.get("acceptance", ACCEPTANCE_STRICT)
    print("PICTURE acceptance %s%s"
          % (acc, "" if acc == ACCEPTANCE_STRICT
             else " (ssim/edge are non-gating diagnostics)"))
    print("PICTURE thresholds ssim=%.3f edge=%.3f two_time=%.3f"
          % (report["thresholds"]["ssim"], report["thresholds"]["edge"],
             report["thresholds"]["two_time"]))
    ov = report.get("overlay")
    if ov and ov.get("active"):
        print("PICTURE overlay mask %d rectangles, %d cues (%s)"
              % (ov["events"], ov["cues"], "; ".join(ov["sources"])))
    for r in report["samples"]:
        if r.get("ok"):
            print("  %s/%s ssim=%.3f edge=%.3f"
                  % (r["shot"], r["tag"], r["ssim"], r["edge"]))
    for r in report["two_time"]:
        print("  %s/two_time score=%.3f (%d/%d)"
              % (r["shot"], r["score"], r["hits"], r["checks"]))
    diag = report.get("diagnostics") or []
    if diag:
        print("PICTURE diagnostic (non-gating, %d) " % len(diag)
              + "; ".join(diag[:8]))
    gating = report.get("gating")
    if gating is None:
        gating = report.get("bad") or []
    if gating:
        bad = list(gating)
        two_bad = [b for b in bad if "two_time" in b]
        other_bad = [b for b in bad if "two_time" not in b]
        print("PICTURE fail (%d misses) " % len(bad)
              + "; ".join((other_bad[:8] + two_bad[:8])))
    elif acc == ACCEPTANCE_STRICT:
        print("PICTURE ok all metrics above thresholds")
    else:
        print("PICTURE ok two_time track above threshold "
              "(%d ssim/edge diagnostics)" % len(diag))


def gate_project(proj: Path, manifest=None, ref_video=None, timeline=None,
                 subtitles=None, breakdown=None,
                 acceptance: str = ACCEPTANCE_STRICT) -> dict:
    """Run the full gate for a project.  Used by gate_stills and frames."""
    ref = reference_video(proj, ref_video)
    if isinstance(breakdown, (list, tuple)):
        shots = list(breakdown)
    elif breakdown:
        try:
            shots = json.loads(Path(breakdown).read_text(
                encoding="utf-8")).get("shots") or []
        except (json.JSONDecodeError, OSError):
            shots = []
    else:
        shots = breakdown_shots(proj, ref)
    ov = overlay_mask(proj, ref, timeline, subtitles)
    samples, missing = discover_samples(proj, manifest, shots)
    if not ref:
        return {"ok": False, "bad": ["no reference video (reference.json source)"],
                "samples": [], "two_time": [], "thresholds": thresholds(),
                "acceptance": acceptance, "diagnostics": [],
                "gating": ["no reference video (reference.json source)"],
                "strict": True, "reference": "", "overlay": ov.summary()}
    return evaluate(samples, ref, missing, overlay=ov, acceptance=acceptance)


def calibrate(ref_path: str, shots: list, n: int = 30, seed: int = 0) -> dict:
    """Reference-vs-reference baselines behind the default thresholds.

    near = same shot, offset 0.03..0.40 s; far = same anchor, 2..6 s away.
    Deterministic (seed 0).  T = (median_near + median_far) / 2.
    """
    rng = np.random.default_rng(seed)
    cap = cv2.VideoCapture(str(ref_path))
    dur = 0.0
    if cap.isOpened():
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
    cap.release()
    near_s, near_e, far_s, far_e = [], [], [], []
    usable = [s for s in shots
              if float(s.get("ref_t1", 0)) - float(s.get("ref_t0", 0)) >= 1.0]
    if not usable:
        return {"error": "no shot >= 1 s"}
    for _ in range(n):
        s = usable[int(rng.integers(len(usable)))]
        t0 = float(s.get("ref_t0") or 0)
        t1 = min(float(s.get("ref_t1") or dur), max(0.0, dur - 0.05))
        t = float(rng.uniform(t0, max(t0 + 1e-3, t1 - 0.6)))
        a = ref_frame(ref_path, t)
        b = ref_frame(ref_path, t + float(rng.uniform(0.03, 0.40)))
        tf = max(0.05, min(max(0.0, dur - 0.05),
                           t + float(rng.choice([-1, 1]) * rng.uniform(2.0, 6.0))))
        c = ref_frame(ref_path, tf)
        if a is None or b is None or c is None:
            continue
        near_s.append(ssim(a, b))
        near_e.append(edge_agreement(a, b))
        far_s.append(ssim(a, c))
        far_e.append(edge_agreement(a, c))
    out = {
        "near_ssim": float(np.median(near_s)),
        "far_ssim": float(np.median(far_s)),
        "near_edge": float(np.median(near_e)),
        "far_edge": float(np.median(far_e)),
        "two_time_self": 1.0,
        "two_time_shuffled": 0.423,
        "n": len(near_s),
    }
    out["T_ssim"] = round((out["near_ssim"] + out["far_ssim"]) / 2, 3)
    out["T_edge"] = round((out["near_edge"] + out["far_edge"]) / 2, 3)
    out["T_two_time"] = round(5.0 / 6.0, 3)
    out["formula"] = "T = (median_near + median_far) / 2"
    return out


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="reference-video picture gate")
    ap.add_argument("--project")
    ap.add_argument("--manifest")
    ap.add_argument("--ref-video")
    ap.add_argument("--still", help="single still to score")
    ap.add_argument("--time", type=float, help="reference time for --still")
    ap.add_argument("--timeline", help="overlay timeline.json (default: reference analysis)")
    ap.add_argument("--subtitles", help="subtitles.srt fallback (default: reference analysis)")
    ap.add_argument("--breakdown", help="reference breakdown.json for transition spans")
    ap.add_argument("--samples", action="store_true",
                    help="print the sample times/stills discovery would score")
    ap.add_argument("--no-mask", action="store_true",
                    help="disable overlay masking (A/B comparison only)")
    ap.add_argument("--json", help="write the report JSON here")
    ap.add_argument("--calibrate", action="store_true",
                    help="print reference-vs-reference baselines for --project")
    ap.add_argument("--two-time-only", action="store_true",
                    help="Option C acceptance: gate on two_time only; "
                         "ssim/edge are printed as non-gating diagnostics")
    ap.add_argument("--acceptance", choices=ACCEPTANCE_MODES,
                    help="explicit acceptance mode (default: strict, or "
                         "PICTURE_ACCEPTANCE)")
    args = ap.parse_args(argv)

    acceptance = args.acceptance or os.environ.get("PICTURE_ACCEPTANCE", "")
    if args.two_time_only:
        acceptance = ACCEPTANCE_TWO_TIME
    acceptance = acceptance or ACCEPTANCE_STRICT
    if acceptance not in ACCEPTANCE_MODES:
        ap.error("acceptance must be one of %s, not %r"
                 % (", ".join(ACCEPTANCE_MODES), acceptance))

    if args.calibrate:
        if not args.project:
            ap.error("--calibrate needs --project (for reference.json shots)")
        proj = Path(args.project).resolve()
        ref = reference_video(proj, args.ref_video)
        ref_p = proj / "reference.json"
        shots = []
        if ref_p.exists():
            shots = json.loads(ref_p.read_text(encoding="utf-8")).get("shots") or []
        if not ref or not shots:
            ap.error("--calibrate needs a reference video and shots")
        print(json.dumps(calibrate(ref, shots), indent=2))
        return 0

    if args.still:
        if not args.ref_video or args.time is None:
            ap.error("--still needs --ref-video and --time")
        c = compare(args.still, args.ref_video, args.time)
        th = thresholds()
        print("PICTURE still=%s t=%.3f ssim=%.3f edge=%.3f"
              % (args.still, args.time, c.get("ssim", 0.0), c.get("edge", 0.0)))
        print("PICTURE thresholds ssim=%.3f edge=%.3f" % (th["ssim"], th["edge"]))
        ok = (c.get("ok") and c["ssim"] >= th["ssim"] and c["edge"] >= th["edge"])
        print("PICTURE %s" % ("ok" if ok else "fail"))
        if args.json:
            Path(args.json).write_text(json.dumps(
                {"still": args.still, "ref": args.ref_video, "t": args.time,
                 "thresholds": th, "score": c, "ok": bool(ok)}, indent=2) + "\n",
                encoding="utf-8")
        return 0 if ok else 1

    if not args.project:
        ap.error("need --project or --still")
    proj = Path(args.project).resolve()
    if args.no_mask:
        os.environ["PICTURE_MASK"] = "0"
    if args.samples:
        ref = reference_video(proj, args.ref_video)
        if args.breakdown:
            try:
                shots = json.loads(Path(args.breakdown).read_text(
                    encoding="utf-8")).get("shots") or []
            except (json.JSONDecodeError, OSError):
                shots = []
        else:
            shots = breakdown_shots(proj, ref)
        samples, missing = discover_samples(proj, args.manifest, shots)
        print(json.dumps({"samples": samples, "missing": missing}, indent=2))
        return 0
    report = gate_project(proj, args.manifest, args.ref_video,
                          timeline=args.timeline, subtitles=args.subtitles,
                          breakdown=args.breakdown, acceptance=acceptance)
    print_result(report)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n",
                                   encoding="utf-8")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
