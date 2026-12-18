"""Larger single-view clay inspections for the car build.

    LANE=car sh experiments/part15/run experiments/part15/car/probe.py side
    LANE=car sh experiments/part15/run experiments/part15/car/probe.py front34
    LANE=car sh experiments/part15/run experiments/part15/car/probe.py rear34
    LANE=car sh experiments/part15/run experiments/part15/car/probe.py top
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lab
import preview

W = 720

VIEWS = {
    "side": ((-9.2, 1.15, 0.0), (0.0, 0.66, 0.0), 56.0),
    "front34": ((-5.2, 2.55, 7.9), (0.0, 0.55, 0.10), 46.0),
    "rear34": ((5.2, 2.55, -7.9), (0.0, 0.55, -0.10), 46.0),
    "front": ((0.0, 1.25, 9.3), (0.0, 0.60, 0.0), 34.0),
    "top": ((0.0, 10.0, 0.30), (0.0, 0.50, 0.0), 34.0),
}


def main():
    view = sys.argv[1] if len(sys.argv) > 1 else "front34"
    cam = VIEWS[view]
    mesh = preview.load().make()
    body, ground = preview.clay(mesh.pack()), preview.floor()
    scope = lab.open_look(width=W, deliver=W, samples=0, episode="car/preview.glsl")
    frame = scope.render([dict(mesh=body), dict(mesh=ground)], cam, dict(time=0.0, mode=0, cabin=0), clear=(0.15, 0.17, 0.22))
    out = HERE / f"inspect_{view}.png"
    lab.save(frame, out)


if __name__ == "__main__":
    main()
