"""route -> seat (D2), and the heading is exactly the travel bearing by construction."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub("    (-4.52, 71.40, 0.00),           # at the car's pavement-side door\n]",
    "    (-4.52, 71.40, 0.00),           # at the car's pavement-side door\n"
    "    (-3.80, 71.50, 0.00),           # off the door step, stepping in toward the sill\n"
    "    (-3.10, 71.60, 0.00),           # at the sill, the sitter's frame\n"
    "    (-2.35, 71.55, 0.00),           # beside the passenger seat - 'at the seat'\n]")
sub('''            # B5: he faces the way he is going.  His own leg's bearing (the tangent of the
            # segment he is on) blended 0.72 with the SEAT's bearing: on the long legs the two
            # agree at ~2.1-2.3 rad; the PATH's last leg points north (3.04, backwards) and the
            # blend turns him round to the seat (1.94) - a turn into the car, not a drift.
            tang = heading_of(PATH, (t - 0.7) / WALK_T) if clip == "Walk" else \\
                math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
            seat_yaw = math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
            manyaw = math.atan2(lerp(math.sin(tang), math.sin(seat_yaw), 0.72),
                                lerp(math.cos(tang), math.cos(seat_yaw), 0.72))
''', '''            # B5: he faces the way he is going, by construction: the heading is the bearing of
            # the step he is about to take, blended toward the seat at the very end.
            nxt = path_point(PATH, min(1.0, (t - 0.7) / WALK_T + 0.02))
            manyaw = math.atan2(nxt[0] - pos[0], -(nxt[1] - pos[1]))
            if t >= T_HAND - 0.35:
                # the last 0.35 s he turns from the step's bearing to the seat's
                k = smooth((t - (T_HAND - 0.35)) / 0.35)
                sy = math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
                manyaw = math.atan2(lerp(math.sin(manyaw), math.sin(sy), k),
                                    lerp(math.cos(manyaw), math.cos(sy), k))
''')
io.open(p, "w").write(s)
print("ok")
