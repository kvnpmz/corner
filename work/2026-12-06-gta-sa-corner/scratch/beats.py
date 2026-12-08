"""shot 2's beat sheet for the 8.85 s walk (route 6.03 m at the clip's 0.682 m/s):
0.7 s wait, 0.7 -> 9.55 s walk, 9.55 -> 9.9 s stop with his hand out, 9.9 -> 10.1 door open,
10.1 -> 12.1 sit, 12.1 -> 12.5 door shut, shot 2 is 13.0 s."""
import io
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
import blocking as B  # noqa: E402

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()
L = B.path_len(B.PATH)
WALK_T = L / (0.500 * 30.0 / 22.0)
T_HAND, T_OPEN, T_SIT, T_SHUT = 0.7 + WALK_T, 0.7 + WALK_T + 0.35, 0.7 + WALK_T + 0.55, \
    0.7 + WALK_T + 2.55
T_SHUT_END = T_SHUT + 0.4


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


# WALK_T and the beat times, computed
i = s.index("WALK_T = ")
j = s.index("\n", i) + 1
s = s[:i] + ("WALK_T = %.3f                # route %.2f m at the clip's 0.682 m/s\n"
             "# shot 2's beats, s: wait 0.7 | walk | hand out 0.35 | door open +0.2 | sit 2.0 |\n"
             "# door shut +0.4 | shot ends at 13.0\n"
             "T_HAND, T_OPEN, T_SIT, T_SHUT = %.2f, %.2f, %.2f, %.2f\n"
             % (WALK_T, L, T_HAND, T_OPEN, T_SIT, T_SHUT)) + s[j:]

sub('''            sit = 0.0
            if t >= 9.5:
                # the sit, 9.5 -> 10.5 s.  The old k = ((t-9.5)/1.2)**1.6 passed 1.0 at 10.7 s and
                # kept growing, so for the last two seconds of shot 2 he was flung 5.5 m past the
                # seat and shot 3 snapped him back.  Clamped now.
                clip = "Drive"
                sit = min(1.0, ((t - 9.5) / 1.0) ** 1.6)''',
    '''            sit = 0.0
            if T_OPEN <= t < T_SIT:
                clip = "Reach"          # hand on the open door's frame
            if t >= T_SIT:
                # the sit, a 2.0 s move.  The old k = ((t-9.5)/1.2)**1.6 passed 1.0 at 10.7 s and
                # kept growing, so for the last two seconds of shot 2 he was flung 5.5 m past the
                # seat and shot 3 snapped him back.  Clamped.
                clip = "Drive"
                sit = min(1.0, ((t - T_SIT) / 2.0) ** 1.6)''')
sub('''            drv = t >= 10.2
            door_deg = 0.0
            if 6.0 <= t < 6.4:
                door_deg = 62.0 * smooth((t - 6.0) / 0.4)
            elif 6.4 <= t < 10.2:
                door_deg = 62.0
            elif 10.2 <= t < 10.6:
                door_deg = 62.0 * (1.0 - smooth((t - 10.2) / 0.4))''',
    '''            drv = True               # D2: the driver was already in the car
            door_deg = 0.0
            if T_OPEN <= t < T_SHUT:
                door_deg = 62.0 * smooth((t - T_OPEN) / 0.2)
            elif T_SHUT <= t < T_SHUT_END:
                door_deg = 62.0 * (1.0 - smooth((t - T_SHUT) / 0.4))''')
sub('''SHOT2_KEYS = [
    (0.0, raea(-5.45, 63.00, 1.60), raea(-4.95, 70.60, 1.12)),
    (4.5, raea(-5.45, 63.00, 1.60), raea(-4.95, 70.60, 1.12)),
    (11.0, raea(-5.38, 63.70, 1.61), raea(-4.88, 70.80, 1.15)),
]''',
    '''# the camera follows the walk east along the pavement, then holds on the car.  (It used to be
# one fixed key: the 6 m route's start would have left frame before he reached the door.)
SHOT2_KEYS = [
    (0.0, raea(-4.95, 62.20, 1.60), raea(-7.20, 69.20, 1.10)),
    (4.5, raea(-4.95, 63.90, 1.60), raea(-5.20, 70.30, 1.10)),
    (9.5, raea(-5.45, 63.30, 1.60), raea(-4.90, 70.70, 1.12)),
    (13.0, raea(-5.38, 63.50, 1.61), raea(-4.88, 70.80, 1.15)),
]''')
io.open(p, "w").write(s)
print("WALK_T %.2f; beats %.2f %.2f %.2f %.2f" % (WALK_T, T_HAND, T_OPEN, T_SIT, T_SHUT))
