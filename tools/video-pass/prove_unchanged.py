#!/usr/bin/env python3
"""Prove generated stills are unchanged between two sample manifests.

This is a read-only comparison tool. It never edits the scene, renderer,
profile, thresholds, gate instrument or reference video. It takes two manifests
with entries like {"shot": "c13", "tag": "mid", "still": "/path/still.png"},
matches samples by (shot, tag), and compares each pair by pixels:

  * max absolute BGR channel delta
  * the frozen picture_gate SSIM function over Lab channels

PNG bytes are not used, because Blender metadata makes them unstable. The
default thresholds are strict unchanged: SSIM 1.0 and max delta 0.

Usage:
    /workspace/venv/bin/python tools/video-pass/prove_unchanged.py \
      --before <before_manifest.json> --after <after_manifest.json> \
      --shots c01,c02,c03,c04,c05,c06,c07,c08,c09,c10,c11,c12 \
      --out <worktree>/tmp/t89/unchanged_report.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

TOOL_ROOT = Path(__file__).resolve().parent
SCRIPTS = TOOL_ROOT.parents[1] / "shorts" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import picture_gate as pg  # noqa: E402


def load_manifest(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    samples = data.get("samples")
    if not isinstance(samples, list):
        raise SystemExit("manifest has no samples list: %s" % path)
    return data


def key_of(entry: dict) -> tuple[str, str]:
    shot = str(entry.get("shot") or "").strip()
    tag = str(entry.get("tag") or "").strip()
    if not shot or not tag:
        raise SystemExit("sample missing shot or tag: %r" % entry)
    return shot, tag


def index_samples(data: dict, path: Path) -> dict[tuple[str, str], Path]:
    out = {}
    for entry in data["samples"]:
        key = key_of(entry)
        if key in out:
            raise SystemExit("duplicate sample %s/%s in %s" % (key[0], key[1], path))
        raw = str(entry.get("still") or "").strip()
        if not raw:
            raise SystemExit("sample %s/%s has no still" % key)
        still = Path(raw).expanduser()
        if not still.is_absolute():
            still = (path.parent / still).resolve()
        out[key] = still
    return out


def read_image(path: Path) -> np.ndarray:
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit("cannot read PNG: %s" % path)
    return im


def compare_pair(before: Path, after: Path) -> dict:
    a = read_image(before)
    b = read_image(after)
    if a.shape != b.shape:
        return {"ok": False, "reason": "shape mismatch",
                "before_shape": list(a.shape), "after_shape": list(b.shape),
                "ssim": 0.0, "max_delta": None}
    delta = int(np.abs(a.astype(np.int16) - b.astype(np.int16)).max())
    score = round(float(pg.ssim(a, b)), 6)
    return {"ok": True, "reason": "", "ssim": score, "max_delta": delta}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--before", required=True, help="baseline sample manifest")
    p.add_argument("--after", required=True, help="candidate sample manifest")
    p.add_argument("--shots", default="",
                   help="comma-separated shot ids; default all common shots")
    p.add_argument("--tags", default="start,mid,end",
                   help="comma-separated tags; default start,mid,end")
    p.add_argument("--out", required=True, help="report JSON path")
    p.add_argument("--min-ssim", type=float, default=1.0)
    p.add_argument("--max-delta", type=int, default=0)
    a = p.parse_args(argv)

    before_path = Path(a.before).expanduser().resolve()
    after_path = Path(a.after).expanduser().resolve()
    out_path = Path(a.out).expanduser().resolve()
    before_data = load_manifest(before_path)
    after_data = load_manifest(after_path)
    before = index_samples(before_data, before_path)
    after = index_samples(after_data, after_path)

    want_shots = [x.strip() for x in a.shots.split(",") if x.strip()]
    want_tags = [x.strip() for x in a.tags.split(",") if x.strip()]
    if not want_tags:
        raise SystemExit("no tags selected")

    common = sorted(set(before) & set(after))
    keys = []
    for shot in (want_shots or sorted({k[0] for k in common})):
        for tag in want_tags:
            key = (shot, tag)
            if key in common:
                keys.append(key)

    missing_before = [list(k) for k in keys if k not in before]
    missing_after = [list(k) for k in keys if k not in after]
    pairs = []
    failures = []
    for key in keys:
        got = compare_pair(before[key], after[key])
        row = {"shot": key[0], "tag": key[1],
               "before": str(before[key]), "after": str(after[key]),
               **got}
        pairs.append(row)
        if not got["ok"] or got["ssim"] < a.min_ssim or \
                (got["max_delta"] is None or got["max_delta"] > a.max_delta):
            failures.append(row)

    ordered = sorted(pairs, key=lambda r: (r["ssim"],
                                          -(r["max_delta"] if r["max_delta"] is not None else 10**9)))
    report = {
        "ok": not failures and not missing_before and not missing_after,
        "pairs": len(pairs),
        "failures": len(failures),
        "missing_before": missing_before,
        "missing_after": missing_after,
        "thresholds": {"min_ssim": a.min_ssim, "max_delta": a.max_delta},
        "before_manifest": str(before_path),
        "after_manifest": str(after_path),
        "worst": ordered[:10],
        "pairs_all": pairs,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")

    worst = ordered[0] if ordered else None
    print("UNCHANGED ok=%d pairs=%d failures=%d" %
          (1 if report["ok"] else 0, len(pairs), len(failures)))
    print("MISSING before=%d after=%d" %
          (len(missing_before), len(missing_after)))
    if worst:
        print("WORST %s/%s ssim=%.6f max_delta=%s" %
              (worst["shot"], worst["tag"], worst["ssim"],
               worst["max_delta"]))
    print("REPORT %s" % out_path)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
