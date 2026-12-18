# A1 — the flip: measured, and the spec's own probe is blind to it

## The edit (car_v3.sculta, one rotation per part, sequential, by targeted edit)

The nose was at car-local z +2.315 and `blocking.json` drives yaw pi with travel world +z, so
the car drove tail-first. R1 wants the nose at car-local -z.

- The three LOFT parts (`car_body`, `car_roof`, `car_glass`) had `| rot(90,0,0) | rot(0,0,180)`.
  The terminal `rot(0,0,180)` IS the anti-car flip, so it was changed to `| rot(0,0,0)`. That is
  the flip itself: the loft's own coordinate is already the +z-nose frame, and the 180 was
  turning it back.
- The eleven BOX/cylinder parts are placed in the +z-nose frame, so each gained one
  `| rot(0,0,180)` at the same terminal position (a macro cannot be a pipeline op in sculta
  0.4.5 — `def flip() = rot(...)` is rejected at the call site — so it is written out per part).
  A single 180 about sculta's vertical is `f(x,y,z) = (-x, y, -z)`, det +1, winding-preserving.

## Proof the edit did something (geometry, after uvbake, on the built GLB)

`slice_width.py` on media/car.glb: the NARROW loft end (halfwidth 0.677) - the nose - is now at
z -2.20 (was z +2.20). `car_bumper_nose` z[-2.315,-2.015], `car_grille` z[-2.270,-1.820];
`car_bumper_tail` z[+2.035,+2.335], `car_wing` z[+1.930,+2.230], `car_taillights` z[+2.215,+2.285].
11 of 14 parts moved in bbox_min/bbox_max (the 3 that did not are the x-and-z-symmetric body,
hubs and tyres - a rigid rotation leaves an AABB-sized-symmetric part's bbox unchanged).

`glance` on the rebuilt frame 700: "the car end nearest the camera reads as a NOSE
(bonnet/headlights/grille)"; the door/kerb flank is screen-left with the walker. Confirms R1
visually as well as numerically.

## sculta_check

- plain `sculta_check.py car_v3.sculta` -> exit 0, 0 errors, WT=ok every part. Clean.
- `--expect-change part:car_body:bbox` (the plan's A1 probe) -> exit 4, "change NOT detected".

**That exit 4 is a SPEC DEFECT, not an empty edit.** `--expect-change` compares one of
{volume, size/bbox, components, tags}. A rigid rotation preserves ALL of them:
  * volume: invariant under any rigid motion.
  * bbox/size: the tool compares `size` (max-min per axis), invariant under a 180.
  * components: unchanged.
  * tags: unchanged.
So no `--expect-change` target can ever fire on a pure rotation of a body whose AABB is
symmetric. The plan's R2/A1 mandated a probe that is mathematically incapable of detecting a
rotation. The flip was instead proven by bbox_MIN/MAX per part (11/14 moved), by slice width,
and by glance. The honest reading: the tool's `EXPECT_PROPS` set has no rotation-sensitive
metric (a centroid or a per-axis bbox_min would be), and the plan assumed it did.

## The seat / door / dimensions (re-derived, seat dilemma recorded)

`derive_seats.py` + `seat_frame.py` on the flipped GLB. The film's car carries yaw pi in every
shot, so a car-local GLB point p maps to world `car_centre + R_y(pi) p = (car_x - p.x, y, car_z - p.z)`.

- The DOOR flank (`car_swing`) is now at GLB x +0.905 -> world x -4.205. The pavement/kerb is
  world x[-7.00,-4.80]. So the door is on the kerb side after the flip - which the plan wants.
- Driver seat: `edit.tsx` consumes `car_box.seat.driver.x` as a WORLD offset. The kerb/door
  flank is world -3.64 = car_x - 0.34, so the value that lands the driver there is `-0.34`
  (A0 was `+0.34`, world -2.96, the road flank). Verified by glance: with -0.34 the driver is
  behind the door the walker opens; with +0.34 he is on the far side. Measured, then looked at.
- **SPEC WRONG:** R2 says "driver moves from car-local x +0.34 to -0.34, which is the kerb
  side". Under the film's yaw pi that is backwards in the GLB frame: car-local -0.34 is the
  ROAD flank (world -2.96); car-local +0.34 is the kerb flank (world -3.64). The sign that is
  correct depends on whether the number is read as a world offset (edit.tsx) or a GLB
  coordinate (R2's wording). The plan picked the GLB reading and got the side wrong. `-0.34` is
  what the film actually needs because edit.tsx adds it in world.
- CAR_L/CAR_W/CAR_H measured from the flipped GLB: size [1.960, 1.540, 4.650]. A0's
  4.50/1.90/1.40 was the body alone (short 0.15 in length, 0.14 in height, 0.06 in width).

## car_audit — A1 does NOT break it (the §4 stop does not trigger)

car_audit 5/9 before, 5/9 after: the same three pre-existing fails (R3_open_edges_zero,
R3_no_floating_parts, R4_arch_cut_at_every_wheel, R4_wing_above_body were already failing on
A0's car). No landmark regression.

## What could NOT be verified: the 1170-frame gates

A concurrent session rewrote `kit/blocking.py` at 12:47:36 (and again 12:50/12:51) shrinking
shot 2 from 540 to 170 frames, i.e. the film from **1170 to 800 frames**, which contradicts R10
and breaks `build.sh` (it asserts 1170 and blocking.py writes 800, then `report()` indexes
`cam[899]` on an 800-frame table and raises IndexError). That file is the other session's. My
A1 seat/dimension change is preserved in `A1-blocking.patch` and `A1-blocking.py.intent` for
reconciliation; `out/master.mp4` is still the A0 master (gate 15/15, unchanged, md5
aac806fa...). I did not build on top of their 800-frame table.
