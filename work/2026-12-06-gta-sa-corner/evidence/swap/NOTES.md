# Car swap: orientation and door side (2026-12-08)

Commands (run from the project root):
- `python3 evidence/swap/measure_car.py media/car_closed.glb` -> car_closed.txt
- `python3 evidence/swap/measure_car.py media/car.glb` -> car_current.txt
- `python3 evidence/swap/red_ends.py media/car_closed.glb` -> red_ends.txt (red at both ends: can't decide)
- `raea render` of scratch/swap/ends.tsx -> scratch/swap/ends_sheet.png (cams at -z, +z, +x)

VERIFIED by render: the wedge's FRONT is +z (indicators, grille), REAR is -z (taillights,
exhaust). The handoff's "front is -z" is wrong. Wheel nodes steer-fl/fr at z +1.30 agree.
Film car (media/car.glb): headlights z -2.155..-2.085, taillights +2.135..+2.205 -> front -z.

Consequence: to make the nose lead (front -z, yaw pi), rotate the wedge 180 deg about Y.
The door then sits at local -x, which is world EAST (road side) under yaw pi. That is the
car's LEFT = the RHD passenger door, but the diagram's walk arrow ends on the WEST side.
The hinge barrel (z -0.594..-0.521) is on the wedge's REAR door edge and has to move.
