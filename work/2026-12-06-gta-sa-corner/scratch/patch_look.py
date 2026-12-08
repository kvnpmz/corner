"""LookSeat: place the car exactly as edit.tsx draws it (CarBody's own materials), at f660."""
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
i = s.index('    <Model name="car" src={staticFile("car.glb")}')
j = s.index('rotation={[0, (BLOCKING as any).car[660][3], 0]} />', i)
j = s.index("\n", j) + 1
s = s[:i] + car + s[j:]
open(p, "w").write(s)
print(car)
