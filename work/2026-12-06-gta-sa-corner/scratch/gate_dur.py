"""the format row's factual edit: it asserts the duration of a 30.0 s film; the film is now
39.0 s (1170 frames at 30 fps).  The tolerance and every other condition stay as they were."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/gate.py"
s = io.open(p).read()
old = 'and abs(fmt["duration"] - 30.0) < 0.02'
assert s.count(old) == 1
io.open(p, "w").write(s.replace(old, 'and abs(fmt["duration"] - 39.0) < 0.02'))
print("ok")
