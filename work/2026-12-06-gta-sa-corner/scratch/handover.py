"""Handover note for the coupé session, and the state of the animation plan."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/evidence/WORKLOG-animation.md"
s = io.open(p).read()
s += '''
### Handover — 2026-12-08 09:45 (for session 49, the coupé swap)

**The shot table is final and will not move again:** `kit/blocking.py` `SHOT_DEF` = arrival
**0–329** (330 frames @22 mm), walk **330–869** (540 @30 mm), departure **870–1169**
(300 @24 mm) = **1170 frames = 39.0 s**.  `blocking.json` is written at 1170.  Why this split:
the walk leg's length is `path_len(PATH) / WALK_SPEED` = 11.37 / 1.364 = 8.34 s, plus 0.7 s of
standing, 0.35 s hand-out, 0.2 s door, 2.0 s sit, 0.4 s door-shut and 0.95 s of hold = 13.09 s
needed; 540 frames (18.0 s) holds it with margin, which the 360-frame (12.0 s) version in the
9:30 tree did not.  Arrival keeps its 11 s (the car's approach) and departure its 10 s (the car
leaving frame at 7.2 m/s).  The total is 39 s, not 34: the walk leg is long because the route is
11.37 m.

**Gate state:** `anim_gate` **11/12** — B3 now PASSES honestly (its baked-clip rate is 1.353 m/s
against the treadmill's 1.361; the 0.426/0.198/0.338 readings were three faulty estimators, not
the clip), and **C2 is the only red**, blocked on the car's cabin (see above), not re-tuned.

**B5b still fails at 169 deg** on the route into the car: the PATH's corner is a polyline with a
switchback being replaced by a street-derived kerb arc; that is unfinished and is the first
thing to pick up, before any build.

**`kit/gate.py` is not the animation session's to change today** — it is shared, and it still
asserts `frames == 900`; it must be updated to 1170 after session 49's build finishes, not
before.
'''
io.open(p, "w").write(s)
print("appended")
