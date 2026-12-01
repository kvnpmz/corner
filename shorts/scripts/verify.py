#!/usr/bin/env python3
"""Pixel gate: does the frame hold the actor the words name?

No model, no ML. Each actor kind has a flat body colour. Lit copies of that
colour keep their channel ratio, so a cosine test on the normalised RGB finds
the pixels even when brightness changes. Blank frames also fail here.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())
W = CFG.get("words") or {}
V = CFG.get("verify") or {}
NOUNS = W.get("actor_nouns") or {}

PALETTE = {"tank": (0x6F, 0x7D, 0x3F), "car": (0xB4, 0x3A, 0x2F), "human": (0x2F, 0x6F, 0x9F)}


def die(r):
    print("STEP fail verify " + r)
    sys.exit(1)


def hex_rgb(v):
    if isinstance(v, int):
        return ((v >> 16) & 255, (v >> 8) & 255, v & 255)
    s = str(v).strip().lstrip("#").replace("0x", "")
    if len(s) == 6:
        try:
            return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            pass
    return None


def frame_rgb(path: Path, w: int, h: int):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode != 0:
        die("ffmpeg cannot read " + path.name)
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    if a.size != w * h * 3:
        return None
    return a.reshape(h, w, 3).astype(np.float32)


def count_colour(img, rgb, cos, floor):
    v = img.reshape(-1, 3)
    mag = np.linalg.norm(v, axis=1)
    ok = mag > floor
    if not ok.any():
        return 0
    unit = v[ok] / mag[ok, None]
    p = np.array(rgb, dtype=np.float32)
    p = p / (np.linalg.norm(p) + 1e-6)
    return int((unit @ p >= cos).sum())


def main(proj: Path) -> int:
    for need in ("story.json", "look.json"):
        if not (proj / need).exists():
            die("no " + need)
    story = json.loads((proj / "story.json").read_text())
    look = json.loads((proj / "look.json").read_text())
    if look.get("v2") or (proj / "scene" / "EDIT.tsx").exists():
        print("STEP ok verify raea look, palette test skipped")
        return 0
    fmt = look.get("format") or {}
    w, h, fps = int(fmt.get("width", 720)), int(fmt.get("height", 1280)), float(fmt.get("fps", 30))
    frames = sorted((proj / "frames").glob("f_*.png"))
    if not frames:
        die("no frames")

    cos = float(V.get("cos", 0.97))
    floor = float(V.get("floor", 25.0))
    need_px = int(V.get("min_pixels", 150))
    min_std = float(V.get("min_std", 2.0))
    motion_floor = float(V.get("motion_floor", 0.35))

    palette = dict(PALETTE)
    for a in look.get("actors") or []:
        rgb = hex_rgb(a.get("color")) if a.get("color") else None
        if rgb and a.get("kind") in palette:
            palette[a["kind"]] = rgb
    kinds = [a.get("kind") for a in (look.get("actors") or []) if a.get("kind") in palette]

    bad, seen = [], set()
    for sc in story.get("scenes") or []:
        t0, t1 = float(sc["start"]), float(sc["start"]) + float(sc["dur"])
        picks = []
        for t in (t0 + 1.0, (t0 + t1) / 2.0, max(t0, t1 - 1.0)):
            i = max(0, min(len(frames) - 1, int(round(t * fps)) - 1))
            if i not in picks:
                picks.append(i)
        best = {k: 0 for k in kinds}
        blank = True
        for i in picks:
            img = frame_rgb(frames[i], w, h)
            if img is None:
                bad.append("%s frame %s is unreadable" % (sc["id"], frames[i].name))
                continue
            if float(img.std()) >= min_std:
                blank = False
            for k in kinds:
                best[k] = max(best[k], count_colour(img, palette[k], cos, floor))
        if blank:
            bad.append("%s frames are blank" % sc["id"])
        sample = []
        for t in (t0 + 0.6, (t0 + t1) / 2.0, max(t0 + 0.7, t1 - 0.6)):
            i = max(0, min(len(frames) - 2, int(round(t * fps)) - 1))
            if i not in sample:
                sample.append(i)
        diffs = []
        for i in sample:
            a = frame_rgb(frames[i], w, h)
            b = frame_rgb(frames[i + 1], w, h)
            if a is not None and b is not None:
                diffs.append(float(np.abs(a - b).mean()))
        if diffs and max(diffs) < motion_floor:
            bad.append("%s frame motion %.2f below %.2f"
                       % (sc["id"], max(diffs), motion_floor))
        text = str(sc.get("text", "")).lower().split()
        named = [k for k in kinds if any(n.lower() in text for n in NOUNS.get(k) or [])]
        for k in named:
            seen.add(k)
            if best[k] < need_px:
                bad.append("%s words name %s but %d %s pixels are on screen"
                           % (sc["id"], k, best[k], k))

    if bad:
        print("STEP fail verify " + "; ".join(bad[:3]))
        return 1
    print("STEP ok verify %d scenes, %d frames, seen: %s"
          % (len(story.get("scenes") or []), len(frames), " ".join(sorted(seen)) or "-"))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
