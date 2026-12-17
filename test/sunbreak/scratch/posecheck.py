"""Geometry check of the posed body against the rail from the film cameras."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import glview
import body as bodymod
import pose
import deck

B = bodymod.Body()
tris = glview.quads_to_tris(B.faces)


def rail():
    # Rail cap and hull side as boxes (y top 0).
    def box(c, s):
        c, s = np.asarray(c, float), np.asarray(s, float)
        p = (np.array([[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1], [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]]) - 0.5) * s + c
        q = np.array([[0, 1, 2, 3], [5, 4, 7, 6], [4, 0, 3, 7], [1, 5, 6, 2], [3, 2, 6, 7], [4, 5, 1, 0]])
        return p, glview.quads_to_tris(q)
    return [box([0, -0.033, 0.05], [2, 0.066, 0.258]) + ((0.55, 0.3, 0.18),),
            box([0, -0.32, 0.02], [2, 0.515, 0.241]) + ((0.13, 0.27, 0.31),)]


def posed(t, **ov):
    p = pose.performance(t)
    R, P, world, origin = pose.solve(B, p, ov)
    v, _ = B.skin(R, P)
    return v


def views(t, label, **ov):
    v = posed(t, **ov)
    parts = [(v, tris, (0.78, 0.62, 0.52))] + rail()
    os.environ.pop("CLOSE", None)
    eye, aim, fov = deck.camera(t)
    a = glview.render(parts, eye, aim, fov, size=(360, 640))
    os.environ["CLOSE"] = "1"
    eye, aim, fov = deck.camera(t)
    b = glview.render(parts, eye, aim, fov, size=(360, 640))
    os.environ.pop("CLOSE", None)
    c = glview.render(parts, [1.8, 0.4, 0.3], [0, 0.25, -0.05], 30, size=(360, 640))
    return [a, b, c]


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "scratch/posecheck.png"
    imgs = []
    for t in (1.23, 3.27):
        imgs += views(t, str(t))
    glview.save(out, imgs, ["1.23 deck", "close", "side", "3.27 deck", "close", "side"])
