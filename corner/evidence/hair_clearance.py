"""does the MakeHuman skull poke through the hair shell?  usage: python3 evidence/hair_clearance.py
For every skull vertex whose ray from C meets the shell (i.e. under the hair), cast a ray from the head centre through it and
find the shell's radius along that ray (ray/triangle).  pokes = skull radius > shell radius."""
import sys, numpy as np
sys.path.insert(0, "kit")
import cast
specs = dict(carl=1.82, lenny=1.71, driver=1.76, wes=1.79, rosa=1.66)
for nm, h in specs.items():
    f = cast.Figure(nm, height=h)
    hv = f.parts[0][0]; sv, sf = f.parts[-1][0], f.parts[-1][1]
    c = np.array([0.0, f.crown - 0.5 * f.head_h, 0.5 * (hv[:, 2].max() + hv[:, 2].min())])
    A, B, C = sv[sf[:, 0]], sv[sf[:, 1]], sv[sf[:, 2]]
    top = hv                     # every skull vertex; rays that miss the shell are not under hair
    poke, gaps = 0, []
    for p in top:
        d = p - c; r = np.linalg.norm(d); d /= r
        e1, e2 = B - A, C - A; pv = np.cross(d, e2); det = (e1 * pv).sum(1)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = c - A; u = (tv * pv).sum(1) * inv; qv = np.cross(tv, e1)
        v = (qv * d).sum(1) * inv; t = (e2 * qv).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        if not hit.any():
            continue
        g = t[hit].max() - r; gaps.append(g); poke += g < 0
    gaps = np.array(gaps)
    print("%-6s skull verts under the hair: %d  poke through: %d  min clearance %+.1f mm  median %+.1f mm"
          % (nm, len(gaps), poke, 1000 * gaps.min(), 1000 * np.median(gaps)))
