"""Look tests for the hand-built GT3 RS, inside a small Part 15 dusk stage.

    LANE=car sh experiments/part15/run experiments/part15/car/hero.py fast hero
    LANE=car sh experiments/part15/run experiments/part15/car/hero.py still hero

Modes: fast 360x640 no AA (about 1 s); mid 720x1280 no AA; still 1080x1920 4x MSAA
reduced to 720x1280 through the live Part 15 Look and stock painted maps.
"""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lab
import model
import gt3

VIEWS = {
    "hero": ((-4.8, 3.05, 8.35), (0.14, 0.45, 0.22), 46.0),
    "side": ((-9.6, 1.35, 0.0), (0.0, 0.64, 0.0), 54.0),
    "rear": ((4.9, 3.30, -8.7), (0.10, 0.48, -0.12), 46.0),
    "front": ((0.0, 1.35, 9.3), (0.0, 0.62, 0.0), 36.0),
}


def combine(*packed):
    out = defaultdict(list)
    for p in packed:
        for k, v in p.items():
            out[k].append(v)
    return {k: np.concatenate(v) for k, v in out.items()}


def stage():
    m = model.Mesh()
    # Painted stone concourse.
    m.box([0, -0.05, -3.0], [44, 0.10, 44], "9a9184", "plaster", 1.0, -21)
    # Dusk sky and distant compound silhouette.
    m.quad([(-18, 0, -9.6), (22, 0, -9.6), (22, 13, -9.6), (-18, 13, -9.6)], "9a9184", "plaster", spec=-20)
    # Iron lantern post, foreground left, the source of the warm key.
    px, pz = -3.55, 3.85
    m.box([px, 0.09, pz], [0.34, 0.18, 0.34], "2c2824", "metal", 1.0, -23)
    m.tube([[px, 0.12, pz], [px, 2.48, pz]], 0.052, "2b2622", "metal", sides=8, soft=0.5, spec=-23)
    m.tube([[px, 2.46, pz], [px + 0.34, 2.54, pz]], 0.035, "2b2622", "metal", sides=8, soft=0.5, spec=-23)
    m.tube([[px + 0.34, 2.52, pz], [px + 0.34, 2.40, pz]], 0.018, "2b2622", "metal", sides=6, soft=0.5, spec=-23)
    lx, ly, lz = px + 0.34, 2.28, pz
    with m.at([lx, ly, lz]):
        # lantern glass
        m.lathe(model.O, [(-0.135, 0.070), (-0.115, 0.108), (-0.02, 0.132), (0.085, 0.120), (0.125, 0.078)],
                "e8b060", "grain", sides=10, soft=0.8, spec=-22)
        # iron cap and base rings
        m.lathe(model.O, [(0.120, 0.048), (0.170, 0.020), (0.175, 0.004)], "2b2622", "metal", sides=10, soft=0.4, spec=-23)
        m.lathe(model.O, [(-0.175, 0.005), (-0.170, 0.070), (-0.138, 0.078)], "2b2622", "metal", sides=10, soft=0.4, spec=-23)
    return m.pack()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "fast"
    view = sys.argv[2] if len(sys.argv) > 2 else "hero"
    cam = VIEWS[view]
    size, internal, samples = dict(
        fast=(360, 360, 0), mid=(720, 720, 0), still=(720, 1080, 4)
    )[mode]
    car = gt3.make()
    packed = combine(car.pack(), stage())
    scope = lab.open_look(width=internal, deliver=size, samples=samples, episode="car/look.glsl")
    out = HERE / f"look_{view}_{mode}.png"
    lab.render(scope, packed, cam, out, common={"time": 0.0, "mode": 0, "cabin": 0}, clear=(0.07, 0.07, 0.14))
    print("tris", lab.triangles(packed), "renderer", scope.ctx.info.get("GL_RENDERER"))


if __name__ == "__main__":
    main()
