"""Reproduce the cut at frame 1649 with full x264 lookahead on the first reel.

The original push-in informed rate control before the cut. Recreate its last 62
frames from motion data, discard them, and render the revised ending separately.
Nothing here reads a finished movie or a previous render.
"""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

from storage import local, output

SPLIT = 1649
COUNT = 1711
MIX = local("audio/part9/mix.wav")


def ff(*args):
    sp.run(["ffmpeg", "-nostdin", "-n", "-v", "error", "-xerror", *args], check=True)


def render_part(mode, movie):
    import play as p
    from encode import encode

    p.setup(720, 4)
    p.data()
    assert p.N == COUNT and p.start["meet"] == SPLIT
    if mode == "first":
        # The pre-cut poses and cameras are shared with the approved timeline.
        # This temporary timeline is never written to the editorial logs.
        handles = json.loads(local("part9/reference/encoder_lookahead.json").read_text())
        shot = handles["shot"]
        assert (shot["start"], shot["end"]) == (SPLIT, COUNT)
        for actor, values in handles["actors"].items():
            p.curves[actor][SPLIT:] = values
        for i in range(SPLIT, COUNT):
            p.cut[i] = shot
            p.lenses[i] = p.lens(i, shot)
        encode(p.render, movie, 720, 0, COUNT, MIX)
    elif mode == "ending":
        encode(p.render, movie, 720, SPLIT, COUNT, MIX)
        p.log()
    else:
        raise ValueError(mode)


def packet_table(path):
    rows = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_data_hash", "sha256",
        "-show_entries", "packet=pts,dts,data_hash,flags", "-of", "json", path
    ]))["packets"]
    return rows


def join(folder, first, ending, result):
    packets = packet_table(first)
    tail = packet_table(ending)
    assert len(packets) == COUNT and len(tail) == COUNT - SPLIT
    assert packets[SPLIT]["flags"].startswith("K") and tail[0]["flags"].startswith("K")
    assert max(r["pts"] for r in packets[:SPLIT]) < packets[SPLIT]["pts"]
    prefix = folder / "prefix.mp4"
    ff("-i", first, "-map", "0:v:0", "-frames:v", str(SPLIT), "-c:v", "copy", "-an", prefix)
    plan = folder / "video.ffconcat"
    plan.write_text(f"ffconcat version 1.0\nfile prefix.mp4\nduration {SPLIT / 30:.9f}\nfile {ending.name}\n")
    joined = folder / "joined.mp4"
    ff("-f", "concat", "-auto_convert", "0", "-i", plan, "-i", MIX,
       "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
       "-ar", "48000", "-movflags", "+faststart", joined)
    # The approved file went through a separate audio remux after the video join.
    # Match that muxer's sample table and metadata, always copying the H.264.
    ff("-i", joined, "-i", MIX, "-map", "0:v:0", "-map", "1:a:0",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
       "-movflags", "+faststart", result)
    video = packet_table(result)
    assert video[:SPLIT] == packets[:SPLIT]
    assert [r["data_hash"] for r in video[SPLIT:]] == [r["data_hash"] for r in tail]
    for group in (video[:SPLIT], video[SPLIT:]):
        key = hashlib.sha256(b"".join(bytes.fromhex(p["data_hash"].split(":")[1]) for p in group))
        print("Joined", len(group), "H.264 packets", key.hexdigest(), flush=True)


def run():
    if output("out/part9.mp4").exists():
        raise FileExistsError("Build a fresh candidate in a separate working tree.")
    if len(sys.argv) == 3:
        render_part(sys.argv[1], output(sys.argv[2]))
        return
    assert len(sys.argv) == 1
    with tempfile.TemporaryDirectory(dir=output("out/part9")) as temp:
        folder = Path(temp)
        first, ending, result = (folder / k for k in ["first.mp4", "ending.mp4", "cut.mp4"])
        for mode, path in [("first", first), ("ending", ending)]:
            sp.run([sys.executable, "-B", __file__, mode, path], check=True)
        join(folder, first, ending, result)
        result.replace(output("out/part9/candidate.mp4"))


if __name__ == "__main__":
    run()
