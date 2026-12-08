"""Step 5: route >= 5.2 m (start -> seat), heading = path tangent, door timing, walker removed at
the sit (already: man_visible=False in shot 3; shot 2 draws him inside the car).  Edits kit/blocking.py."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:70], s.count(old))
    s = s.replace(old, new)


# ---- door as blocking data
sub("    cam, car, man, driver = [], [], [], []",
    "    cam, car, man, driver, door = [], [], [], [], []")
sub('''            man_visible = False
            car_visible = f >= 66
            door_deg = 0.0''',
    '''            man_visible = False
            car_visible = f >= 66
            door_deg = 0.0''') if 'car_visible = f >= 66\n            door_deg' in s else None
sub('''            car_visible = f >= 66
''', '''            car_visible = f >= 66
            door_deg = 0.0
''')
# shot 2: hand on the handle at 6.0 s, open by 6.4 s, sit 8.3-9.5 s, shut again by 10.6 s
sub('''            drv = t >= 10.2''',
    '''            drv = t >= 10.2
            door_deg = 0.0
            if 6.0 <= t < 6.4:
                door_deg = 62.0 * smooth((t - 6.0) / 0.4)
            elif 6.4 <= t < 10.2:
                door_deg = 62.0
            elif 10.2 <= t < 10.6:
                door_deg = 62.0 * (1.0 - smooth((t - 10.2) / 0.4))''')
sub('''            clip = "Drive"
            drv = True
            man_visible = False''',
    '''            clip = "Drive"
            drv = True
            man_visible = False
            door_deg = 0.0''')
sub("        driver.append(drv)", "        driver.append(drv)\n        door.append(round(door_deg, 2))")
sub('''            "man": man, "driver": driver, "crowd": crowd,''',
    '''            "man": man, "driver": driver, "door_open": door, "crowd": crowd,''')
sub('''                        "seat": {"driver": {"x": 0.34, "y": 0.0, "z": 0.16},''',
    '''                        "door": {"hinge_z": 0.14, "width": 0.96, "sill_y": 0.13,
                                 "open_deg": 62.0, "part": None,
                                 "note": "no car_door_* part in media/car.glb: blocked on the "
                                         "car session, never drawn"},
                        "seat": {"driver": {"x": 0.34, "y": 0.0, "z": 0.16},''')

# ---- route: measured along PATH from START to the door, then to the seat
sub('''def car_progress(t):''',
    '''def path_len(path):
    """the route's length, straight-line sum, start to the last point."""
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))


def heading_of(path, p):
    """the path tangent at p, as a raea yaw (atan2 of (dx, dz))."""
    a = path_point(path, max(0.0, p - 0.01))
    b = path_point(path, min(1.0, p + 0.01))
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))


def car_progress(t):''')
sub('''            elif t < 5.0:
                p = (t - 0.7) / 4.3
                pos = path_point(PATH, p)
                clip = "Walk"''',
    '''            elif t < 5.0:
                p = (t - 0.7) / 4.3
                pos = path_point(PATH, p)
                clip = "Walk"
                # B5 in the blocking: he faces where he walks.  walk_world's heading is the
                # path tangent; only the clip's own splay/lean are the pose's business.
                manyaw = heading_of(PATH, p)''')
io.open(p, "w").write(s)
print("patched")
