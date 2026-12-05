#!/usr/bin/env python3
"""Run one render stage deterministically: stills, workprint, or master.

Usage:
  python3 scripts/render_stage.py stills .
  python3 scripts/render_stage.py workprint .
  python3 scripts/render_stage.py master .
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAEA = os.environ.get("RAEA", "/workspace/tools/raea-dist/raea/bin/raea")
FRAMES = 1170
STILL_FRAMES = [98, 292, 488, 683, 877, 1072]


def run(cmd: list[str], cwd: Path) -> None:
    print("+", " ".join(cmd), flush=True)
    t = time.time()
    subprocess.run(cmd, cwd=cwd, check=True)
    print(f"  {time.time() - t:.1f}s", flush=True)


def count(folder: Path) -> int:
    return len(list(folder.glob("frame-*.png")))


def stills(root: Path) -> None:
    out = root / "stills"
    out.mkdir(exist_ok=True)
    for p in out.glob("frame-*.png"):
        p.unlink()
    run([RAEA, "render", "edit.tsx", "--at", ",".join(map(str, STILL_FRAMES)), "-o", "stills/"], root)
    files = sorted(out.glob("frame-*.png"))
    if len(files) != len(STILL_FRAMES):
        raise SystemExit(f"stills: found {len(files)} frames, expected {len(STILL_FRAMES)}")
    for src, f in zip(files, STILL_FRAMES):
        dst = out / f"frame-{f:04d}.png"
        if src != dst:
            shutil.move(str(src), str(dst))
    contact = out / "contact_six.png"
    if contact.exists():
        contact.unlink()
    run(["magick", "montage", *[str(out / f"frame-{f:04d}.png") for f in STILL_FRAMES],
         "-tile", "3x2", "-geometry", "540x960+4+4", "-background", "#141414", str(contact)], root)
    run(["/workspace/venv/bin/python", "scripts/still_gates.py"], root)
    print(f"view {contact}")


def encode_video(root: Path, frame_dir: Path, out: Path) -> None:
    run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-start_number", "0",
         "-i", str(frame_dir / "frame-%05d.png"), "-frames:v", str(FRAMES),
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], root)


def mux(root: Path, video: Path, out: Path) -> None:
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", "audio/master.wav",
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], root)


def workprint(root: Path) -> None:
    frame_dir = root / "workprint" / "frames"
    frame_dir.mkdir(parents=True, exist_ok=True)
    for p in frame_dir.glob("frame-*.png"):
        p.unlink()
    run([RAEA, "render", "edit.tsx", "--scale", "0.5", "--fps", "30", "--frames", str(FRAMES),
         "-o", "workprint/frames/"], root)
    n = count(frame_dir)
    if n != FRAMES:
        raise SystemExit(f"workprint: {n} frames, expected {FRAMES}")
    video = root / "workprint" / "workprint_video.mp4"
    encode_video(root, frame_dir, video)
    final = root / "workprint" / "workprint_v1.mp4"
    mux(root, video, final)
    sheet = root / "workprint" / "contact_sheet.png"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(final), "-vf",
         "select='not(mod(n,39))',scale=240:-1,tile=6x5", "-frames:v", "1", "-vsync", "0", str(sheet)], root)
    print(f"view {sheet}")
    print(f"watch {final}")


def master(root: Path) -> None:
    frame_dir = root / "frames" / "final"
    if frame_dir.exists():
        shutil.rmtree(frame_dir)
    frame_dir.mkdir(parents=True)
    run([RAEA, "render", "edit.tsx", "--fps", "30", "--frames", str(FRAMES), "-o", "frames/final/"], root)
    n = count(frame_dir)
    if n != FRAMES:
        raise SystemExit(f"master: {n} frames, expected {FRAMES}")
    video = root / "frames" / "video_only.mp4"
    encode_video(root, frame_dir, video)
    final = root / "final.mp4"
    mux(root, video, final)
    print(f"final {final}")


def main() -> None:
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    root = Path(sys.argv[2] if len(sys.argv) > 2 else ".").resolve()
    if stage == "stills":
        stills(root)
    elif stage == "workprint":
        workprint(root)
    elif stage == "master":
        master(root)
    else:
        raise SystemExit("usage: render_stage.py stills|workprint|master [PROJECT]")


if __name__ == "__main__":
    main()
