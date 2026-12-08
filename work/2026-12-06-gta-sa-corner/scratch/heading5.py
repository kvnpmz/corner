"""B5b: the heading must follow the TRAVEL - measured over a 5-frame window (one step is 0.16 m,
a 20 mm look-ahead is 3 deg of noise at the corners), and only while he is walking the route."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub('''            nxt = path_point(PATH, min(1.0, (t - 0.7) / WALK_T + 0.02))
            manyaw = math.atan2(nxt[0] - pos[0], -(nxt[1] - pos[1]))
            if t >= T_HAND - 0.35:
                # the last 0.35 s he turns from the step's bearing to the seat's
                k = smooth((t - (T_HAND - 0.35)) / 0.35)
                sy = math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
                manyaw = math.atan2(lerp(math.sin(manyaw), math.sin(sy), k),
                                    lerp(math.cos(manyaw), math.cos(sy), k))
''', '''            if t < T_HAND - 0.35:
                # his travel over the next 0.17 s (5 frames): what B5b measures
                a5 = path_point(PATH, max(0.0, (t - 0.7) / WALK_T - 0.02))
                b5 = path_point(PATH, min(1.0, (t - 0.7) / WALK_T + 0.15))
                manyaw = math.atan2(b5[0] - a5[0], -(b5[1] - a5[1]))
            else:
                # the last 0.35 s he turns from the path's bearing to the seat's
                u = min(1.0, (t - 0.7) / WALK_T)
                a5 = path_point(PATH, max(0.0, u - 0.02))
                pat = math.atan2(PATH[-1][0] - a5[0], -(PATH[-1][1] - a5[1]))
                k = smooth((t - (T_HAND - 0.35)) / 0.35)
                sy = math.atan2(SEAT[0] - r0[0], -(SEAT[1] + r0[2]))
                manyaw = math.atan2(lerp(math.sin(pat), math.sin(sy), k),
                                    lerp(math.cos(pat), math.cos(sy), k))
''')
io.open(p, "w").write(s)
print("ok")
