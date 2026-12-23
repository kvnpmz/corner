"""The target's photo on Gus's phone: the trainer's own painted figure, posed for a thumbs up with
a big white grin, lit like a gym promo shot and rendered once into the "photo" texture."""
import numpy as np
from model import A, Mesh, Y, Z, norm, rx, ry
import registry
from ensemble import hands, perform

ASPECT = 0.064 / 0.138          # the phone's screen, width over height
LENS = (A([0.04, 1.55, 1.62]), A([-0.02, 1.53, 0.0]), 30)


def pose():
    row = perform.row(y=0.975, seat=0, smile=1.0, jaw=0.32, wide=0.6, brow=0.35, pitch=-2, yaw=6, roll=-4,
                      gazeX=-3, gazeY=2, lcurl=0.3, rcurl=0.3, lx=0.2, ly=0.9, lz=0.05, rx=-0.2, ry=0.9, rz=0.05)
    p = perform.pose(row, 0)
    C, S = p["C"], p["S"]
    up = hands.spec(S + C @ [-0.19, 0.13, 0.2], C @ [-0.9, -0.8, -0.3], C @ norm(A([1.0, 0.05, 0.15])),
                    C @ A([0.0, 0.05, -1.0]), "fist")
    up["thumb"] = A([-30.0, -6.0, -2.0])
    up["oppose"] = A(0.0)
    down = hands.hang(dict(p, origin=p["P"]["root"].copy(), seat=np.eye(3)), 1)
    hands.repose(p, {"R": up, "L": down})
    p["talk"], p["smile"] = 0.32, 1.0
    return p


def backdrop(m):
    """A bright gym wall: pale panels, a teal stripe and the edge of a window behind him."""
    def quad(x0, x1, y0, y1, z, c, tex="plaster", tag=-38):
        m.quad([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], c, tex, tile=(2, 2), spec=tag)
    quad(-1.2, 1.2, 0.6, 2.4, -0.55, "e9e2d2")
    quad(-1.2, 1.2, 1.05, 1.16, -0.54, "2f8f8a")
    quad(0.22, 0.9, 1.3, 2.3, -0.53, "fff6dc", "flat")
    quad(-1.2, -0.42, 1.25, 2.3, -0.53, "c9d7d6")


def render(scope, cast):
    """Render the photo with the scene's Look and store it as the "photo" map."""
    p = pose()
    m = Mesh()
    module = registry.lookup("T")
    module.build(m, cast["T"], p)
    module.dress(m, cast["T"], p)
    pack = m.pack()
    for v in pack.values():
        tag = v[:, 11]
        tag[(tag >= 0) & (tag < 10)] += 20
    set_mesh = Mesh()
    backdrop(set_mesh)
    layers = [dict(mesh=set_mesh.pack(), uniforms=dict(cabin=0)),
              dict(mesh=pack, bind=cast["T"].bind, uniforms=dict(cabin=2, anchor=tuple(p["S"]), speech=0.32, artist=2))]
    image = scope.render(layers, LENS, dict(place=3, time=0.0), clear=(0.9, 0.88, 0.84))
    h, w = image.shape[:2]
    cw = int(round(h * ASPECT))
    x0 = (w - cw) // 2
    photo = np.ascontiguousarray(image[:, x0:x0 + cw])
    scope.plain("photo", photo)
    return photo
