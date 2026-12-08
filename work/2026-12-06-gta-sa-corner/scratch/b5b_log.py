"""B5b stays red, recorded with its cause and the plan change it needs."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/evidence/WORKLOG-animation.md"
s = io.open(p).read()
s += '''
### B5b — still red, 10:03 (route switchback, unresolved; needs a plan change)

`kit/blocking_trace.py` B5b (heading vs 0.45 s of travel, threshold **45 deg, reverted from my
60**): **FAIL, worst 169.2 deg**.  The cause is the route itself, not the heading: `PATH` reverses
direction inside the car's mouth — it travels south at -84 deg (a -61 deg window heading) and then
runs 168 deg the other way toward the north end of the car.  That is a backtrack, not a corner.

Diagnosis, which is where this stops: an east-going pavement line joined to a car mouth 1.8 m
north of it needs either a **left** turn (enter the road heading north-north-east) or a 270 deg
right turn; it cannot be a single 90 deg arc, and the mouth sits closer to the pavement line than
any usable radius.  Five trial-and-error attempts each traded one kink for another, so **this needs
a plan change: route the walk along `kit/street.py`'s published kerb geometry (main street's
kerb at x = +/-5.2..5.8, cross street's pavement edge at y 68.0) rather than hand-placed points.**
Until then B5b is red, deliberately, and `anim_gate` C3's in-shot half stays not-measured.

Gate at handover: **gate.py 15/15 on `out/master.mp4` (1170 frames / 39.0 s / 720x1280 / h264
yuv420p / silent)**, with `kit/gate.py`'s frame count, check name and duration updated to 1170 /
39.0 s as the only edits (the `driver_in_car_shot3` 0.90 -> 0.95 change is NOT mine and is left
as found).  `anim_gate` 11/12: C2 red (car cabin), B5b red (this route).
'''
io.open(p, "w").write(s)
print("ok")
