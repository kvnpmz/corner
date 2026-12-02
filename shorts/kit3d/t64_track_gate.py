"""Option C deliverable gate: a shot's start/mid/end track, not one still.

Runs the t40 instrument (``shorts/scripts/picture_gate.py``) unchanged over the
three samples of one shot: per-sample SSIM and edge agreement, plus the shot's
two-time consistency.  Thresholds are the frozen gate defaults; nothing here
overrides them.

    /workspace/venv/bin/python shorts/kit3d/t64_track_gate.py \
        --ref-video /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 \
        --sample start=shorts/kit3d/out/t64/track/start.png@0.05 \
        --sample mid=shorts/kit3d/out/t64/track/mid.png@2.15 \
        --sample end=shorts/kit3d/out/t64/track/end.png@4.25 \
        --json shorts/kit3d/out/t64/track_gate.json

Exit code is 0 only when the instrument reports no miss.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import picture_gate as pg  # noqa: E402


def sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def parse_samples(items: list[str]) -> list[dict]:
    rows = []
    for item in items:
        spec, _, t = item.rpartition("@")
        if not spec or not t:
            raise SystemExit("bad --sample %r (want tag=path@ref_t)" % item)
        tag, _, path = spec.partition("=")
        rows.append({"shot": "c01", "tag": tag.strip(),
                     "ref_t": round(float(t), 3), "still": path})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ref-video", required=True)
    ap.add_argument("--sample", action="append", default=[],
                    help="tag=path@ref_t (start, mid, end)")
    ap.add_argument("--json", default="")
    args = ap.parse_args(argv)

    samples = parse_samples(args.sample)
    missing = [dict(s) for s in samples if not os.path.isfile(s["still"])]
    report = pg.evaluate([s for s in samples if os.path.isfile(s["still"])],
                         args.ref_video, missing)
    report["deliverable"] = "start/mid/end track (Option C)"
    report["stills"] = {s["tag"]: {"path": s["still"], "ref_t": s["ref_t"],
                                   "sha256": sha256(s["still"])}
                        for s in samples if os.path.isfile(s["still"])}
    report["glb"] = None
    for s in samples:
        j = os.path.splitext(s["still"])[0] + ".json"
        if os.path.isfile(j):
            report["glb"] = json.load(open(j, encoding="utf-8")).get(
                "soldier", {}).get("glb_sha256")
            break

    pg.print_result(report)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
