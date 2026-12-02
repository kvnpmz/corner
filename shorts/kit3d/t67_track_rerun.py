"""t67: re-run t64's start/mid/end track through the fixed picture_gate.

Reuses the three stills t64 already rendered (no new frames).  The instrument
is used as imported: thresholds are the frozen 0.812 / 0.429 / 0.833, the
sample placement and the overlay mask come from ``picture_gate`` itself.

Reports, per triple (``track`` and ``track2``, the t64 deliverable):

* the per-sample SSIM/edge at the time each still was rendered,
* the shot's interior window from the t67 placement rule,
* the two-time score with the overlay mask on both images (and, for contrast,
  the unmasked score),
* the reference's masked interior descriptor deltas (0.05 / 2.15 / 4.085) as a
  diagnostic only -- the generated end still is at 4.25, so this is *not*
  scored against the generated track.

    /workspace/venv/bin/python shorts/kit3d/t67_track_rerun.py \
        --json shorts/kit3d/out/t67/track_rerun.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "shorts", "scripts"))

import picture_gate as pg  # noqa: E402

REF = "/workspace/shorts/ref/fs-ytP2dzZs/video.mp4"
SPEC = "/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/scene/spec.json"
TRIPLE = (("start", 0.05), ("mid", 2.15), ("end", 4.25))
TRACKS = ("track", "track2")
INTERIOR = (0.05, 2.15, 4.085)


def sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def sidecar(still: str) -> dict:
    p = os.path.splitext(still)[0] + ".json"
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def shot_bounds(path: str) -> tuple[float, float]:
    if os.path.isfile(path):
        scenes = json.load(open(path, encoding="utf-8")).get("scenes") or []
        for sc in scenes:
            if sc.get("id") == "c01":
                return (float(sc.get("ref_t0", sc.get("t0", 0.0))),
                        float(sc.get("ref_t1", sc.get("t1", 0.0))))
    return (0.0, 4.3)


def sharpness(t: float) -> dict:
    im = pg.ref_frame(REF, t)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float64)
    gx = cv2.Sobel(g, cv2.CV_64F, 1, 0, 3)
    gy = cv2.Sobel(g, cv2.CV_64F, 0, 1, 3)
    return {"t": t,
            "laplacian_var": round(float(cv2.Laplacian(g, cv2.CV_64F, 3).var()), 1),
            "gx_over_gy": round(float(np.abs(gx).mean()
                                      / max(1e-9, np.abs(gy).mean())), 3)}


def deltas(rows: list) -> list:
    out = []
    for i in range(2):
        for k, name in enumerate(("coverage", "cx", "cy")):
            out.append({"interval": "%d->%d" % (i, i + 1), "metric": name,
                        "delta": round(rows[i + 1][k] - rows[i][k], 4)})
    return out


def score_track(track: str, ref: str, ov) -> dict:
    base = os.path.join(ROOT, "shorts", "kit3d", "out", "t64", track)
    samples = []
    stills = {}
    for tag, t in TRIPLE:
        still = os.path.join(base, tag + ".png")
        samples.append({"shot": "c01", "tag": tag, "ref_t": t, "still": still})
        meta = sidecar(still)
        stills[tag] = {"path": os.path.relpath(still, ROOT),
                       "rendered_t": meta.get("t"), "sha256": sha256(still)}
    masked = pg.evaluate(samples, ref, overlay=ov)
    plain = pg.evaluate(samples, ref, overlay=pg.OverlayMask())
    return {
        "stills": stills,
        "samples": [{"tag": r["tag"], "ref_t": r["ref_t"],
                     "ssim": r.get("ssim"), "edge": r.get("edge"),
                     "overlay_boxes": r.get("overlay_boxes", [])}
                    for r in masked["samples"]],
        "two_time_masked": masked["two_time"][0] if masked["two_time"] else None,
        "two_time_plain": plain["two_time"][0] if plain["two_time"] else None,
        "bad": masked["bad"],
        "ok": masked["ok"],
        "overlay": masked["overlay"],
        "thresholds": masked["thresholds"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ref-video", default=REF)
    ap.add_argument("--spec", default=SPEC)
    ap.add_argument("--json", default="")
    args = ap.parse_args(argv)

    t0, t1 = shot_bounds(args.spec)
    window = pg.sample_times(t0, t1)
    ov = pg.overlay_mask(ref_path=args.ref_video)

    tracks = {name: score_track(name, args.ref_video, ov) for name in TRACKS}

    interior_plain, interior_masked, interior_boxes = [], [], []
    for t in INTERIOR:
        im = pg.ref_frame(args.ref_video, t)
        interior_plain.append(pg.descriptor(im))
        interior_boxes.append(ov.boxes(t, im))
        interior_masked.append(pg.descriptor(im, interior_boxes[-1]))

    sharp = [sharpness(t) for t in (3.9, 4.0, 4.05, 4.085, 4.1, 4.15, 4.2, 4.25)]

    report = {
        "ref": args.ref_video,
        "spec": args.spec,
        "glb": None,
        "thresholds": pg.thresholds(),
        "sampling_rule": {
            "shot": [t0, t1],
            "window": window["window"],
            "start": window["start"], "mid": window["mid"],
            "end": window["end"], "margin": window["margin"],
            "narrow": window["narrow"],
            "t64_samples_outside_window": [
                t for _, t in TRIPLE
                if t < window["window"][0] - 1e-6
                or t > window["window"][1] + 1e-6],
        },
        "tracks": tracks,
        "reference_interior": {
            "times": list(INTERIOR),
            "boxes": [[[round(v, 4) for v in b] for b in bs]
                      for bs in interior_boxes],
            "descriptor_plain": [[round(v, 4) for v in d]
                                 for d in interior_plain],
            "descriptor_masked": [[round(v, 4) for v in d]
                                  for d in interior_masked],
            "deltas_masked": deltas(interior_masked),
            "note": "reference-only diagnostic: the generated end still is at "
                    "4.25 s, so it cannot score against the 4.085 s interior",
        },
        "sharpness_guard": sharp,
        "new_frames_rendered": 0,
    }
    glb = None
    for name in TRACKS:
        for tag in ("start", "mid", "end"):
            side = sidecar(os.path.join(ROOT, "shorts", "kit3d", "out",
                                        "t64", name, tag + ".png"))
            glb = side.get("soldier", {}).get("glb_sha256") or glb
    report["glb"] = glb

    text = json.dumps(report, indent=2)
    print(text)
    if args.json:
        os.makedirs(os.path.dirname(args.json), exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
