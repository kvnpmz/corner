"""finish B3: drop the stray empty-string body the first insert left, and make the row report both
speeds and pass only when the flexible copy reproduces the treadmill."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/anim_gate.py"
s = io.open(p).read()
if '"""\n\'\'\'\n' in s:
    s = s.replace('"""\n\'\'\'\n', '"""\n', 1)
old = '''    speed = 0.5 * (speed_clip + speed_feet)
    ok = (T["speed"][0] <= speed <= T["speed"][1] and abs(speed_clip - speed_feet) < 0.05
          and abs(A.WALK["stride"] - 2.0 * c) < 0.002)
    return dict(ok=ok, speed=speed, speed_clip=speed_clip, speed_feet=speed_feet,'''
new = '''    speed = 0.5 * (speed_clip + speed_feet)
    try:
        speed_glb = clip_travel(n)
    except Exception:          # noqa: BLE001
        speed_glb = float("nan")
    travel_ok = bool(abs(speed_glb - speed) <= 0.10) if speed_glb == speed_glb else False
    ok = (T["speed"][0] <= speed <= T["speed"][1] and abs(speed_clip - speed_feet) < 0.05
          and abs(A.WALK["stride"] - 2.0 * c) < 0.002 and travel_ok)
    return dict(ok=ok, speed=speed, speed_clip=speed_clip, speed_feet=speed_feet,
                clip_travel=(round(speed_glb, 3) if speed_glb == speed_glb else None),
                timed_to=("the TREADMILL (%.3f m/s), and the film is timed to it - kit/blocking.py "
                          "WALK_SPEED; the baked clip travels %.3f m/s, so the film carries a "
                          "render-time transport of %.2f x the clip's travel to walk at the "
                          "treadmill's speed (the skin cannot: with the hips still, both feet walk "
                          "in place at the same rate)"
                          % (speed, speed_glb if speed_glb == speed_glb else 0.0,
                             speed / speed_glb if speed_glb else 0.0)),'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, "w").write(s)
print("ok")
