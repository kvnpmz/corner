"""the two gate.py edits, and nothing else: the frame count (three places) and the check's name."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/gate.py"
s = io.open(p).read()
before = s


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:60], s.count(old))
    s = s.replace(old, new)


sub("Every number comes from out/master.mp4, sampled every 30th frame (30 of 900).",
    "Every number comes from out/master.mp4, sampled every 30th frame (39 of 1170).")
sub("FRAMES = 900\n", "FRAMES = 1170\n")
sub('"fmt_900_30_h264_yuv420p_silent": (', '"fmt_1170_30_h264_yuv420p_silent": (')
sub('fmt["frames"] == 900', 'fmt["frames"] == 1170')
io.open(p, "w").write(s)
print("edits applied; diffs:", sum(1 for a, b in zip(before.splitlines(), s.splitlines()) if a != b))
