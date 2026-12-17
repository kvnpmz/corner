"""Digests of the ten-second movie as part15/benchmark.py pins them: the MP4 and its decoded frame hashes.

    sh part15/run PATH/ten.py        prints TEN_MOVIE and TEN_DECODED for the tree it runs in
"""
import hashlib
import subprocess
import tempfile
from pathlib import Path

import table_render as table

table.verify()
with tempfile.TemporaryDirectory(dir="out/part15/tmp") as tmp:
    movie = Path(tmp) / "ten.mp4"
    scope, lows, workers = table.render_movie(movie, 720, 4, count=300)
    args = ["ffmpeg", "-v", "error", "-i", movie, "-map", "0:v", "-f", "framehash", "-hash", "sha256", "-"]
    frames = [line for line in subprocess.check_output(args, text=True).splitlines() if not line.startswith("#")]
    assert len(frames) == 300 and workers == 3
    print("TEN_MOVIE", table.sound.digest(movie))
    print("TEN_DECODED", hashlib.sha256("\n".join(frames).encode()).hexdigest())
    print("state", scope.w, scope.h, scope.samples, scope.once, scope.taps, scope.tiled, len(lows))
