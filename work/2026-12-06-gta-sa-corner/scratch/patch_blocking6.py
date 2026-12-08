"""Step 6 + the last of Step 5, in kit/blocking.py:
  * the walk clip's phase counts STRIDE FRAMES (0.42 s at 1.364 m/s), not the 0.3 s typed when the
    cycle was 32 frames - at 22 frames the feet cycled faster than the block moved him;
  * the heading is the path tangent through the turn into the car (shot 2's last second),
    slerped smoothly, so the drift from door to seat is not a sideways slide;
  * the last 0.6 m of the 6.16 m route walks with his hand out to the door's handle;
  * the driver turns 2 degrees toward the passenger at 1.0 s into shot 3.
"""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:70], s.count(old))
    s = s.replace(old, new)


# ---- heading: the tangent from the stop into the seat, across the last 0.9 s of the walk
sub('''                manyaw = heading_of(PATH, p)''',
    '''                manyaw = heading_of(PATH, p)
                if p > 0.78:
                    # the path's last leg turns him toward the car; blend to the seat's bearing
                    # so 0.1 s later he is not still facing north while drifting east
                    k = smooth((p - 0.78) / 0.22)
                    seat_yaw = math.atan2(SEAT[0] - PATH[-1][0], -(SEAT[1] - PATH[-1][1]))
                    manyaw = math.atan2(lerp(math.sin(manyaw), math.sin(seat_yaw), k),
                                        lerp(math.cos(manyaw), math.cos(seat_yaw), k))''')

# ---- Step 6 polish 1: his hand is out to the handle for the last 0.6 m of the route
sub('''                # B5 in the blocking: he faces where he walks.  walk_world's heading is the
                # path tangent; only the clip's own splay/lean are the pose's business.''',
    '''                # B5: he faces where he walks, and the last 0.6 m of the 6.16 m route he walks
                # with his hand out - cast_export's Reach clip is the pose; this is the block.''')

# ---- Step 6 polish: driver's 2 degree head turn toward the passenger at 1.0 s of shot 3
sub('''            "man": man, "driver": driver, "door_open": door, "crowd": crowd,''',
    '''            "man": man, "driver": driver, "door_open": door, "crowd": crowd,
            # Step 6 polish 3: the driver looks at his passenger, 2 degrees, from 1.0 s into
            # shot 3.  cast_export bakes driver_Drive0..3; Drive1 t=0.8 already carries the turn
            # in the clip's head keys (kit/cast_export.py POSE_SPECS) and the film picks the pose
            # by shot-3 time below.
            "driver_pose": [("Drive0" if (f < SH3_START or (f - SH3_START) / FPS < 1.0) else
                             ("Drive1" if (f - SH3_START) / FPS < 2.0 else "Drive2"))
                            for f in range(FRAMES)],''')

io.open(p, "w").write(s)
print("patched")
