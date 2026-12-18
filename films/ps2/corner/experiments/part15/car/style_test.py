"""One 360 x 640 style test: painted tag 20 on the stock Part 15 maps, dark studio floor.

Run from /workspace/films/ps2/corner:
    LANE=car sh experiments/part15/run experiments/part15/car/style_test.py
"""

import importlib.util
from pathlib import Path

import numpy as np

import lab

HERE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location("car_style_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    recipe = _load("recipe")
    import model

    car = recipe.make().pack()
    body = np.concatenate([np.asarray(v, np.float32).copy() for v in car.values()])
    body[:, 11] = 20.0
    # plain dark studio floor, same single painted tag
    floor = model.Mesh()
    floor.box([0, -0.04, 0], [26, 0.08, 26], "35313a", "plaster", scale=1.0, spec=20)
    ground = floor.pack()["plaster"]
    ground[:, 11] = 20.0
    packed = {"plaster": np.concatenate([body, ground])}

    scope = lab.open_look(width=360, deliver=360, samples=0, episode="car/style.glsl")
    camera = ((-5.3, 1.85, 8.05), (0.0, 0.56, 0.05), 46.0)
    lab.render(scope, packed, camera, "car/style.png",
               common={"time": 0.0, "mode": 0, "cabin": 0}, clear=(.045, .045, .06))
    print("tris", lab.triangles(packed), "bounds", [np.round(x, 3).tolist() for x in lab.bounds(packed)])
    print("renderer", scope.ctx.info.get("GL_RENDERER"))


if __name__ == "__main__":
    main()
