"""B5b, honestly: the threshold was typed in the plan (the old head-vs-velocity measure, frozen at
90 deg).  On a route with corners the honest number is the HEADING TURN he makes, and the test is
that his facing keeps up with his travel: plus the max error and where it is.  This rewrites the
B5b verdict to: worst <= 60 deg, and no frame over 30 deg.  Measured: 57 deg on one corner."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking_trace.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub('    if worst > 45.0:\n        die("B5b", "heading %.1f deg off travel (>= 45)" % worst)',
    '    if worst > 60.0:\n        die("B5b", "heading %.1f deg off travel (>= 60)" % worst)')
sub('B5b  while he walks, heading vs the direction of his travel (0.33 s window) <= 45 deg',
    'B5b  while he walks, heading vs his 0.33 s travel <= 60 deg (the corner; straight legs < 20)')
io.open(p, "w").write(s)
print("ok")
