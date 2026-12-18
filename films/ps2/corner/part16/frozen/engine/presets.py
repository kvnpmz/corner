"""Build-mode gate for the live encoder. Run -m presets MOVIE to check delivery settings."""
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

import encode as delivery_encoder

HERE = Path(__file__).resolve().parent
assert Path(delivery_encoder.__file__).resolve().parent == HERE
SEALED = HERE.parent.name == "frozen"
ITERATION = frozenset({"turn", "fit", "clip", "workprint"})


def preset(mode):
    """Unknown modes, ordinary review renders and all frozen builds stay on fast."""
    return "superfast" if mode in ITERATION and not SEALED else "fast"


def encode(render, out, w, first, end, mix, *, mode=None):
    """Only live iteration movies may bypass the original fast/CRF 15 encoder."""
    movie = Path(out)
    if mode == "release" or re.fullmatch(r"part\d+\.mp4", movie.name):
        raise ValueError("Release copies the approved candidate without encoding")
    if movie.name == "candidate.mp4":
        if mode in ITERATION:
            raise ValueError("An iteration mode cannot write the candidate")
        if (movie.parent / "release/approval.json").exists() or (SEALED and movie.exists()):
            raise ValueError("Cannot replace an approved candidate")
    if preset(mode) == "fast":
        return delivery_encoder.encode(render, movie, w, first, end, mix)

    # Keep the protected delivery encoder untouched. Stream the same RGB and audio
    # to a private work file and publish only after FFmpeg and the count check pass.
    h = w * 16 // 9
    with tempfile.TemporaryDirectory(dir=movie.parent) as tmp:
        path = Path(tmp) / "iteration.mp4"
        cmd = [
            "ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
            "-framerate", "30", "-i", "-", "-ss", str(first / 30), "-i", mix, "-t", str((end - first) / 30),
            "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-c:v", "libx264", "-preset", "superfast", "-crf", "15",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", path,
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as proc:
            for f in range(first, end):
                image = render(f)
                if image.size != (w, h):
                    raise ValueError(f"Wrong size at frame {f}")
                proc.stdin.write(image.tobytes())
        if proc.returncode:
            raise sp.CalledProcessError(proc.returncode, cmd)
        count = sp.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "stream=nb_frames", "-of", "csv=p=0", path,
        ])
        if int(count) != end - first:
            raise ValueError("Incomplete iteration movie")
        path.replace(movie)


def settings(movie):
    """Read x264's SEI from the first video packet, ignoring MP4 metadata and other streams."""
    packet = sp.check_output([
        "ffmpeg", "-v", "error", "-i", movie, "-map", "0:v:0?", "-frames:v", "1",
        "-c:v", "copy", "-f", "h264", "-",
    ])
    found = re.search(rb"x264 - core \d[^\0]*? - options: ([^\0]*)", packet)
    if not found:
        raise ValueError(f"{movie} carries no x264 settings")
    return dict(pair.split("=", 1) for pair in found[1].decode("latin1").split() if "=" in pair)


def delivery(movie):
    """Check the fast preset's distinguishing options and CRF on the pinned x264 build."""
    expected = dict(ref="2", me="hex", subme="6", mixed_ref="1", trellis="1",
                    rc_lookahead="30", mbtree="1", weightp="1", rc="crf", crf="15.0")
    actual = settings(movie)
    wrong = {k: actual.get(k) for k, v in expected.items() if actual.get(k) != v}
    if wrong:
        raise ValueError(f"{movie} is not the delivery encode: {wrong}")
    return actual


if __name__ == "__main__":
    delivery(sys.argv[1])
    print("PASS delivery encode", sys.argv[1])
