"""LookSeat: camera from the car's road side, the car at f660 with CarBody's own materials."""
p = "/workspace/work/2026-12-06-gta-sa-corner/look.tsx"
e = open("/workspace/work/2026-12-06-gta-sa-corner/edit.tsx").read()
a = e.index('<Model name="car" src={staticFile("car.glb")}>')
b = e.index("</Model>", a) + len("</Model>")
body = e[a:b].strip()
car = (
    '    <Entity transform={Transform.fromXyz((BLOCKING as any).car[660][0], 0.0, '
    '-(BLOCKING as any).car[660][2]).withRotation(Quat.fromEuler("XYZ", 0, '
    '(BLOCKING as any).car[660][3], 0))}>\n      ' + body + "\n    </Entity>\n"
)
s = open(p).read()
i = s.index("    {/* camera in raea world")
j = s.index('    <Model name="seat"')
s = s[:i] + (
    "    {/* the sit: 3 m off the car's road-side (-x) flank, looking at the cabin.  Both the car\n"
    "        and the man are blocking.json f660 (car parked at the shot-2 place, sit finished). */}\n"
    "    <Camera3d transform={Transform.fromXyz(-6.4, 1.6, -71.2).lookingAt([-2.9, 0.75, -72.0])}\n"
    "      projection={{ Perspective: { fov: (34.4 * Math.PI) / 180 } }} />\n"
) + car + s[j:]
open(p, "w").write(s)
