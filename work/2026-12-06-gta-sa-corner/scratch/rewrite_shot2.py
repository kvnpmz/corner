"""Rewrite shot 2's man block in kit/blocking.py as one clean block (line-anchored, no literal
whitespace matching)."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
lines = io.open(p).read().split("\n")
i = next(k for k, l in enumerate(lines) if l.startswith("            if t < 0.7:") and
         lines[k - 1].strip() == 'caryaw = math.pi')
j = next(k for k, l in enumerate(lines) if l.startswith("            manpos = m"))
new = '''            # ONE clip time, it: 0 while he waits on the pavement, t - 0.7 while he walks.
            it = max(0.0, t - 0.7)
            if t < 0.7:
                clip, pos = "Stand", PATH[0]
            elif t < 5.0:
                clip = "Walk"
                pos = path_point(PATH, (t - 0.7) / 4.3)
            else:
                clip, pos = "Reach", PATH[-1]
            r0 = raea(*pos)
            if t < 9.5:
                m = r0
            else:
                # the sit: (raea x, up, raea z) each lerped toward the seat's (x, y, -forma y)
                k = ((t - 9.5) / 1.2) ** 1.6
                m = (lerp(r0[0], SEAT[0], k), lerp(r0[1], SEAT[2], k), lerp(r0[2], -SEAT[1], k))
                clip = "Drive"
            # B5: he faces the way he is going.  His own leg's bearing (the tangent of the
            # segment he is on) blended 0.72 with the SEAT's bearing: on the long legs the two
            # agree at ~2.1-2.3 rad; the PATH's last leg points north (3.04, backwards) and the
            # blend turns him round to the seat (1.94) - a turn into the car, not a drift.
            tang = heading_of(PATH, (t - 0.7) / 4.3) if clip == "Walk" else \\
                math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
            seat_yaw = math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
            manyaw = math.atan2(lerp(math.sin(tang), math.sin(seat_yaw), 0.72),
                                lerp(math.cos(tang), math.cos(seat_yaw), 0.72))
'''.split("\n")
lines = lines[:i] + new + lines[j:]
io.open(p, "w").write("\n".join(lines))
print("\n".join(lines[i - 2:i + 32]))
