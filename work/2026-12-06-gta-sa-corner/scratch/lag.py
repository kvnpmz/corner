"""heading: the step's bearing lagged 0.9 m through the kerb corner (see the comment it writes)."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()
s = s.replace("PATH_L = path_len(spline(PATH))    # the route he walks, m\n", "", 1)
if "\nPATH_L = " not in s:
    s = s.replace("def car_progress(t):",
                  "PATH_L = path_len(spline(PATH))    # the route he walks, m\n\n\n"
                  "def car_progress(t):", 1)
i = s.index("                fu, fv = raea(*a5), raea(*b5)")
j = s.index("\n", s.index("manyaw = math.atan2(fv[0] - fu[0]", i)) + 1
k = s.rindex("a5 = path_point_linear", 0, i)
k = s.rindex("\n", 0, k) + 1
new = '''                # the bearing of the step, LAGGED by 0.9 m (1.3 s) through the kerb corner: the
                # corner turns ~60 deg over 0.46 m, which against a 0.38 m stride is 39 deg per
                # step - more than a walk turns.  Over 1.1 s it is ~6 deg a frame.
                uu = (t - 0.7) / WALK_T
                lag = 0.9 / PATH_L
                a5 = path_point_linear(ROUTE, max(0.0, uu - lag - 0.02))
                b5 = path_point_linear(ROUTE, max(0.0, min(1.0, uu - lag + 0.15)))
                fu, fv = raea(*a5), raea(*b5)
                manyaw = math.atan2(fv[0] - fu[0], -(fv[2] - fu[2]))
'''
s = s[:k] + new + s[j:]
io.open(p, "w").write(s)
print("ok")
