#!/workspace/venv/bin/python
"""Encode a numbered raea frame directory into an MP4 with a chosen audio track.

Usage:
  python scripts/encode_frames.py FRAME_DIR OUT_MP4 AUDIO_WAV FRAME_COUNT
"""
import re
import subprocess
import sys
from pathlib import Path


def main():
    frame_dir, out, audio, count = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
    names = sorted(p.name for p in frame_dir.iterdir() if re.fullmatch(r"frame[-_]?\d+\.png", p.name))
    if not names:
        raise SystemExit(f"no numbered PNG frames found in {frame_dir}")
    first = names[0]
    m = re.fullmatch(r"(frame)([-_])(\d+)\.png", first)
    sep = m.group(2)
    width = len(m.group(3))
    pattern = frame_dir / f"frame{sep}%0{width}d.png"
    found = []
    for name in names:
        n = int(re.search(r"(\d+)\.png$", name).group(1))
        found.append(n)
    expected = list(range(count))
    if found != expected:
        missing = [n for n in expected if n not in set(found)]
        extra = [n for n in found if n >= count]
        raise SystemExit(f"frame mismatch: found={len(found)} expected={count} missing={missing[:20]} extra={extra[:20]}")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-framerate", "30", "-start_number", "0", "-i", str(pattern),
        "-frames:v", str(count),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    print(f"encoded {count} frames from {pattern} -> {out}")


if __name__ == "__main__":
    main()
