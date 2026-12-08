"""D2 seat from the block, B5b heading from the heel centre."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)


sub("            m = (lerp(r0[0], SEAT[0], sit), lerp(r0[1], SEAT[2], sit), "
    "lerp(r0[2], -SEAT[1], sit))",
    "            # the SEAT in raea, from the block itself: the car's +x (driver side) axis in\n"
    "            # world is (cos yaw, 0, -sin yaw); the passenger sits 0.73 m along its negative\n"
    "            ax, az = math.cos(caryaw), -math.sin(caryaw)\n"
    "            sx = carpos[0] - SEAT_DX * ax\n"
    "            sz = carpos[2] - SEAT_DX * az + SEAT_DZ\n"
    "            m = (lerp(r0[0], sx, sit), lerp(r0[1], SEAT[2], sit), lerp(r0[2], sz, sit))")

sub("SEAT = (-2.226, 72.20, 0.0)", "SEAT_DX, SEAT_DZ = 0.73, -0.02      "
    "# the passenger seat in the car's frame (D2)\nSEAT = (-2.226, 72.20, 0.0)")

sub("                a5 = path_point(PATH, max(0.0, (t - 0.7) / WALK_T - 0.02))\n"
    "                b5 = path_point(PATH, min(1.0, (t - 0.7) / WALK_T + 0.15))\n"
    "                manyaw = math.atan2(b5[0] - a5[0], -(b5[1] - a5[1]))",
    "                # measured between the HEELS (the head is 2 cm ahead of the feet)\n"
    "                a5 = path_point(PATH, max(0.0, (t - 0.7) / WALK_T - 0.02))\n"
    "                b5 = path_point(PATH, min(1.0, (t - 0.7) / WALK_T + 0.15))\n"
    "                fu, fv = raea(*a5), raea(*b5)\n"
    "                manyaw = math.atan2(fv[0] - fu[0], -(fv[2] - fu[2]))")
io.open(p, "w").write(s)
print("ok")
