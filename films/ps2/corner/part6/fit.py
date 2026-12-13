import play as p
from play import *

setup(315, 4)
data()
s = Screen(440, 464, 4)
sheet = Image.new("RGB", (440 * 3, 464 * 3))
for i, (f, pos, aim, ang, deskOn) in enumerate(
    [
        (279, [0, 1.14, 2.21], [0, 0.694, 0.087], 47, True),
        (279, [1.81, 0.836, 0.645], [0, 0.69, 0.21], 51, False),
        (279, [-1.81, 0.817, 0.646], [0, 0.69, 0.21], 51, False),
        (0, [0.25, 1.45, 0.567], [0.064, 0.86, 0.29], 37, True),
        (13, [0.28, 1.32, 0.56], [0.08, 0.847, 0.29], 47, True),
        (740, [0.027, 1.55, 0.419], [-0.05, 0.82, 0.32], 46, True),
        (T("knew", -21), [0, 1.55, 0.4], [-0.135, 1.11, 0.15], 38, False),
        (T("knew", -21), [-0.16, 1.12, 0.78], [-0.16, 1.1, 0.102], 43, False),
        (T("knew", -21), [0, 1.564, 0.933], [-0.007, 0.775, 0.115], 70, True),
    ]
):
    b = setupFrame(f)
    shadow.cast(b, [0, 1, 0.25])
    s.start()
    camera(pos, aim, ang, 440 / 464)
    p.hall.draw()
    if deskOn:
        p.desk.draw()
        p.pancake.draw((plate(f), 0.76, 0.389))
    b.draw()
    sheet.paste(s.read(), (i % 3 * 440, i // 3 * 464))
    b.release()
sheet.save("out/part6/" + sys.argv[1] + ".jpg", quality=94)
