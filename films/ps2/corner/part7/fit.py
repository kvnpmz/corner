from tailor import *
from coupe import *

S = Screen(324, 576, 4)
cast = {w: Actor(w) for w in "MG"}
car, passenger, driver, wheel = cabin()
out = Image.new("RGB", (324 * 5, 576))
for j, (pos, aim, lens) in enumerate(
    [
        ([-0.285, 1.38, 0.624], [-0.285, 1.32, 0.08], 38),
        ([0, 1.57, 2.12], [0, 1.31, 0], 49),
        ([0.09, 1.48, 1.08], [-0.285, 1.44, 0], 44),
        ([-0.38, 0.985, 0.572], [-0.41, 0.97, -0.18], 59),
        ([0.14, 1.025, 0.551], [0.412, 0.953, -0.155], 59),
    ]
):
    b = Batch()
    for w, a in cast.items():
        s = -1 if w == "M" else 1
        H = A([s * 0.285, 1.598, -0.014] if j < 3 else [s * 0.414, 1.055, -0.182])
        R = rot(0, [-4, 2, 19, 0, 0][j])
        a.head(b, H + [0, 0.027, 0], rot(2, [0, -33, 21, 40, -19][j] * -s), 0.06, 0.18)
        tr = suit(b, w, H, R, 0.02 * j) if j < 3 else torso(b, a, H, rot(-7), w == "M")
        if j < 3:
            legs(b, w, H, True)
        for side in [-1, 1]:
            U = tr([side * 0.19, -0.163, -0.022])
            E = U + [side * 0.056, -0.277, 0]
            W = E + [-side * 0.012, -0.24, 0.075]
            if j < 3:
                sleeve(b, w, U, E, W, rot(172, side * 70), side)
            else:
                if w == "G":
                    E = A([0.42 + side * 0.248, 0.63, -0.043])
                    W = driving_hand(b, side)
                arm(b, w, U, E, W, rot(105), "custom" if w == "G" else "loose", side, w == "M")
    shadow.cast(b, aim)
    S.start()
    camera(A(pos), A(aim), lens)
    if j >= 3:
        for z in (car, passenger, driver, wheel):
            z.draw()
    b.draw()
    out.paste(S.read(), (j * 324, 0))
    b.release()
out.save("out/part7/comparisons/" + sys.argv[1] + ".jpg", quality=96)
