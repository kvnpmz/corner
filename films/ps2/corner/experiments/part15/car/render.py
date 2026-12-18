"""Render the car lane stills through the live Part 15 V4 look.

Run from the corner root:
    LANE=car sh experiments/part15/run experiments/part15/car/render.py

The car sits at the origin; the night courtyard in env.py is built in a local
frame and yawed per still so the wall, lanterns, doors and plants always sit
behind the car.  Painted maps from paint.py are uploaded with scope.map and
bound to the episode's samplers.
"""

import importlib.util
from math import radians
from pathlib import Path
from time import strftime

import numpy as np

import lab

HERE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location("car_lane_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


car = _load("car")
paint = _load("paint")
env = _load("env")

SAMPLERS = ("wash", "cobble", "stucco", "wood", "leaf")

SHOTS = [
    # path, camera (eye, aim, fov), env yaw deg, cool key direction, overhead warm fill
    ("car/stills/front34.png", ((-3.72, 1.76, 7.35), (0.00, 0.55, -0.05), 49.0),
     0.0, (-0.50, 0.75, 0.60), (-1.8, 3.6, 4.2)),
    ("car/stills/rear34.png", ((3.70, 1.76, -7.40), (0.00, 0.55, 0.05), 49.0),
     180.0, (0.50, 0.75, -0.60), (1.8, 3.6, -4.2)),
    ("car/stills/side.png", ((-9.10, 1.45, 0.05), (0.00, 0.60, 0.00), 56.5),
     -90.0, (-0.80, 0.65, 0.10), (-4.6, 3.4, 0.5)),
]


def rot_y(deg):
    a = radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def rotated(packed, R):
    out = {}
    for name, arr in packed.items():
        v = arr.copy()
        v[:, 0:3] = v[:, 0:3] @ R.T
        v[:, 3:6] = v[:, 3:6] @ R.T
        out[name] = v
    return out


def combine(*packed):
    out = {}
    for p in packed:
        for name, verts in p.items():
            out.setdefault(name, []).append(verts)
    return {name: np.concatenate(parts) for name, parts in out.items()}


def norm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def main():
    print("start", strftime("%H:%M:%S"))
    scope = lab.open_look(episode="car/episode_car.glsl", samplers=SAMPLERS)
    for name, image in paint.maps().items():
        scope.map(name, image)
        print("map", name, image.shape, round(float(image.mean()), 3))
    car_packed = car.make().pack()
    lo, hi = lab.bounds(car_packed)
    print("triangles", lab.triangles(car_packed))
    print("bounds min", np.round(lo, 4).tolist(), "max", np.round(hi, 4).tolist())
    print("renderer", scope.ctx.info.get("GL_RENDERER"))
    print("samples", scope.samples, scope.w, scope.h)
    env_packed = env.make().pack()
    print("env triangles", lab.triangles(env_packed))

    bind = {name: name for name in SAMPLERS}
    for path, camera, yaw, cool, fill in SHOTS:
        R = rot_y(yaw)
        lamps = [R @ np.asarray(p, float) for p in env.LAMPS]
        common = {
            "time": 0.0,
            "envRot": radians(yaw),
            "lampA": tuple(lamps[0]),
            "lampB": tuple(lamps[1]),
            "lampC": tuple(fill),
            "coolDir": tuple(norm(cool)),
        }
        packed = combine(car_packed, rotated(env_packed, R))
        lab.render(scope, packed, camera, path, common=common, clear=(.025, .03, .07),
                   layer={"bind": bind})
        print("done", path, strftime("%H:%M:%S"))
    print("finish", strftime("%H:%M:%S"))


if __name__ == "__main__":
    main()
