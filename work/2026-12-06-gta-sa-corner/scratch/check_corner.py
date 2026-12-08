"""the corner arc, solved as a tangent arc and checked, not eyeballed: centre O such that the
east-going line y = 69.75 and the car-mouth point E are both tangent/on the circle (O = (Ex, yE - R)),
the entry is O + (-R, 0) and the exit O + (0, +R).  If the arc's entry is east of E the route cannot
be the one intended, and this script says so instead of writing it."""
import io
import math
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
A = (-9.20, 68.20)
Ey = 0.0
E = (-2.35, 71.55)          # seat line
M = (-4.62, 69.75)          # corner point on the pavement line
R = 1.5
O = (E[0], E[1] - R)        # exit at top of the circle; tangent there is horizontal, so the exit
                            # must be the TOP of the arc -> the arc turns only 90 deg if E is due
                            # north of the entry... it is not.  Solve the 90-deg arc that starts
                            # heading east on y = M[1] and ends heading north on x = E[0]:
Oc = (E[0] - R, M[1] - R)
entry = (Oc[0], M[1])
exit_ = (E[0], Oc[1])
print("arc centre", Oc, "entry east of M?", entry[0] > M[0], "entry", entry, "exit", exit_)
s = io.open(p).read()
if entry[0] <= M[0]:
    print("arc lies west of the corner: cannot connect a straight pavement line to E.  NOT written.")
    raise SystemExit(1)
