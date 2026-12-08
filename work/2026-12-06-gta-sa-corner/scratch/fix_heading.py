"""replace the walk-heading block in kit/blocking.py with a clean tangent/seat blend."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()
i = s.index("                # B5: he faces the way he is about to go")
j = s.index("            elif t < 6.0:", i)
new = '''                # B5: he faces the way he is going.  The tangent of the leg he is on, blended
                # with the SEAT's bearing.  On the long legs the two agree; the PATH's last leg
                # points north (174 deg, which would walk him backwards for its last metre), so
                # the 0.72 blend pulls it round toward the seat's 110-125 deg: a turn into the car.
                k = 0.72
                seat_yaw = math.atan2(SEAT[0] - pos[0], -(SEAT[1] - pos[1]))
                tang = heading_of(PATH, p)
                manyaw = math.atan2(lerp(math.sin(tang), math.sin(seat_yaw), k),
                                    lerp(math.cos(tang), math.cos(seat_yaw), k))
'''
s = s[:i] + new + s[j:]
io.open(p, "w").write(s)
print("ok")
