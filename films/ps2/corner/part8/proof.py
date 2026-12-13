from coupe import *
from tailor import *
import stage


def seated(b, w, H, R, f=0):
    tr = suit(b, w, H, R)
    x = -0.42 if w == "M" else 0.42
    for s in (-1, 1):
        trouser(b, w, x, s)
        S = tr([0.189 * s, -0.165, -0.022])
        E = A([x + 0.232 * s, 0.64, -0.089])
        W = driving_hand(b, s) if w == "G" else A([x + s * 0.156, 0.598, 0.074])
        sleeve(b, w, S, E, W, rot(91, 0, s * 58), s, "custom" if w == "G" else "loose")


if __name__ == "__main__":
    screen = Screen(288, 512, 0)
    car, p, d, wh = cabin()
    world = street()
    b = Batch()
    for x, w in [(-0.42, "M"), (0.42, "G")]:
        a = Actor(w)
        H = A([x, 1.052, -0.18])
        a.head(b, H + [0, 0.027, 0], rot(0, -x * 70), 0.24, 0.26, 0, 0.4, (-20 * x, 0), 0, 0, 0, 0)
        seated(b, w, H, rot(-6))
        print(w, sum(i.size // 3 for _, j, _ in b.parts.values() for i in j))
    pr["interior"].value = 1
    o = Image.new("RGB", (1152, 512))
    for i, (pos, aim, l) in enumerate(
        [
            ([0, 1, 0.99], [0, 0.952, -0.16], 90),
            ([-0.14, 0.96, 0.321], [-0.42, 0.963, -0.18], 64),
            ([0.12, 0.95, 0.40], [0.42, 0.95, -0.18], 64),
            ([1.48, 0.8, 0.18], [0.42, 0.76, -0.08], 58),
        ]
    ):
        shadow.cast(b, aim)
        screen.start()
        camera(pos, aim, l)
        world.draw((1.685, 0, 105))
        for mesh in [p, d, wh, b] + ([car] if i in (1, 2) else []):
            mesh.draw()
        o.paste(screen.read(), (288 * i, 0))
    o.save("out/part8/comparisons/proof.jpg", quality=95)
