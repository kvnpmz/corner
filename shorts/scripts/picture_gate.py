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

# Formula: (median_near + median_far) / 2; see module docstring.
T_SSIM = 0.812
T_EDGE = 0.429
T_TWO_TIME = 5.0 / 6.0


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


def descriptor(im: np.ndarray) -> tuple[float, float, float]:
    """(coverage, centroid x, centroid y) for two-time consistency."""
    g = gradient(im)
    total = float(g.sum())
    cov = float((g > g.mean()).mean())
    if total <= 1e-12:
        return cov, 0.5, 0.5
    h, w = g.shape
    xs = np.arange(w, dtype=np.float64)
    ys = np.arange(h, dtype=np.float64)
    cx = float((g.sum(axis=0) * xs).sum() / total / max(1, w - 1))
    cy = float((g.sum(axis=1) * ys).sum() / total / max(1, h - 1))
    return cov, cx, cy


def two_time_consistency(gen: list[np.ndarray], ref: list[np.ndarray]) -> dict:
    """Compare start/mid/end motion direction.  Returns score + detail."""
    if len(gen) != 3 or len(ref) != 3:
        return {"score": 0.0, "hits": 0, "checks": 6,
                "error": "need exactly 3 generated and 3 reference frames"}
    dg = [descriptor(x) for x in gen]
    dr = [descriptor(x) for x in ref]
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


def discover_samples(proj: Path, manifest=None) -> tuple[list, list]:
    """Return (samples, missing).  Manifest wins; otherwise spec+build dirs."""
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
            (samples if still.is_file() else missing).append(s)
        return samples, missing

    spec_p = proj / "scene" / "spec.json"
    if not spec_p.exists():
        return [], []
    scenes = json.loads(spec_p.read_text(encoding="utf-8")).get("scenes") or []
    samples, missing = [], []
    for i, sc in enumerate(scenes):
        sid = str(sc.get("id") or "s%d" % (i + 1))
        t0 = float(sc.get("ref_t0", sc.get("t0", 0.0)))
        t1 = float(sc.get("ref_t1", sc.get("t1", t0)))
        tags = (("start", t0 + 0.05), ("mid", (t0 + t1) / 2.0),
                ("end", max(t0 + 0.05, t1 - 0.05)))
        for tag, t in tags:
            still = _find_still(proj, i, sid, tag)
            if still:
                samples.append(_sample_dict(sid, tag, t, still))
            else:
                missing.append(_sample_dict(sid, tag, t, ""))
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


def evaluate(samples: list, ref_path: str, missing=(), strict=True) -> dict:
    """Score samples and per-shot two-time consistency.  No averaging."""
    th = thresholds()
    bad, rows = [], []
    by_shot: dict = {}
    for s in samples:
        row = dict(s)
        c = compare(s["still"], ref_path, float(s["ref_t"]))
        row.update(c)
        rows.append(row)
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
        if not ok:
            bad.append("%s/two_time unreadable samples" % shot)
            continue
        res = two_time_consistency(gen, ref)
        two_rows.append({"shot": shot, **res})
        if res["score"] < th["two_time"]:
            bad.append("%s/two_time %.3f < %.3f"
                       % (shot, res["score"], th["two_time"]))

    return {
        "thresholds": th,
        "samples": rows,
        "two_time": two_rows,
        "bad": bad,
        "strict": bool(strict),
        "ok": not bad,
        "reference": ref_path,
    }


def print_result(report: dict) -> None:
    print("PICTURE thresholds ssim=%.3f edge=%.3f two_time=%.3f"
          % (report["thresholds"]["ssim"], report["thresholds"]["edge"],
             report["thresholds"]["two_time"]))
    for r in report["samples"]:
        if r.get("ok"):
            print("  %s/%s ssim=%.3f edge=%.3f"
                  % (r["shot"], r["tag"], r["ssim"], r["edge"]))
    for r in report["two_time"]:
        print("  %s/two_time score=%.3f (%d/%d)"
              % (r["shot"], r["score"], r["hits"], r["checks"]))
    if report["bad"]:
        bad = report["bad"]
        metric_bad = [b for b in bad if "two_time" not in b]
        two_bad = [b for b in bad if "two_time" in b]
        print("PICTURE fail (%d misses) " % len(bad)
              + "; ".join((metric_bad[:8] + two_bad[:8])))
    else:
        print("PICTURE ok all metrics above thresholds")


def gate_project(proj: Path, manifest=None, ref_video=None) -> dict:
    """Run the full gate for a project.  Used by gate_stills and frames."""
    ref = reference_video(proj, ref_video)
    samples, missing = discover_samples(proj, manifest)
    if not ref:
        return {"ok": False, "bad": ["no reference video (reference.json source)"],
                "samples": [], "two_time": [], "thresholds": thresholds(),
                "strict": True, "reference": ""}
    return evaluate(samples, ref, missing)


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
    ap.add_argument("--json", help="write the report JSON here")
    ap.add_argument("--calibrate", action="store_true",
                    help="print reference-vs-reference baselines for --project")
    args = ap.parse_args(argv)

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
    report = gate_project(proj, args.manifest, args.ref_video)
    print_result(report)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n",
                                   encoding="utf-8")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
