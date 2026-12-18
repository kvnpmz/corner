"""Fast form preview for the car lane: one clay contact sheet, four views, low res.

Run from /workspace/films/ps2/corner:
    LANE=car sh experiments/part15/run experiments/part15/car/preview.py

It loads the current recipe.make() and ignores all lane materials, maps, shaders and
environment. The car is drawn as grey clay through the live V4 light, contact and
finish passes so only shape and proportion matter. Output is a single 720 x 1280
sheet at car/preview.png, made from 360 x 640 tiles with no MSAA.
"""

import importlib.util
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import lab

HERE = Path(__file__).resolve().parent
TILE = 360
FONT = HERE.parents[2] / "media/cast_part15/DejaVuSans-Bold.ttf"

VIEWS = [
    ("side", ((-8.9, 0.98, 0.00), (0.0, 0.64, 0.0), 58.0)),
    ("front 3/4", ((-5.8, 2.0, 8.6), (0.0, 0.58, 0.05), 50.0)),
    ("rear 3/4", ((5.8, 2.0, -8.6), (0.0, 0.58, -0.05), 50.0)),
    ("front", ((0.0, 1.25, 9.3), (0.0, 0.60, 0.0), 34.0)),
]


def load():
    spec = importlib.util.spec_from_file_location("car_preview_recipe", HERE / "gt3.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clay(mesh, colour=(0.66, 0.65, 0.63), tag=60.0):
    packed = mesh.pack() if hasattr(mesh, "pack") else mesh
    v = np.concatenate([np.asarray(b, np.float32).copy() for b in packed.values()])
    v[:, 8:11] = colour
    v[:, 11] = tag
    return {"flat": v}


def floor():
    import model

    m = model.Mesh()
    m.box([0, -0.03, 0], [16, 0.06, 16], "555a66", "flat", scale=1.0, spec=60)
    return m.pack()


def main():
    t0 = perf_counter()
    mesh = load().make()
    packed = mesh.pack() if hasattr(mesh, "pack") else mesh
    tri = sum(len(v) // 3 for v in packed.values())
    lo, hi = lab.bounds(packed)
    print("tris", tri, "min", np.round(lo, 3).tolist(), "max", np.round(hi, 3).tolist())
    scope = lab.open_look(width=TILE, deliver=TILE, samples=0, episode="car/preview.glsl")
    body, ground = clay(packed), floor()
    height = TILE * 16 // 9
    sheet = Image.new("RGB", (TILE * 2, height * 2))
    font = ImageFont.truetype(str(FONT), 26) if FONT.exists() else ImageFont.load_default()
    for i, (name, cam) in enumerate(VIEWS):
        frame = scope.render([dict(mesh=body), dict(mesh=ground)], cam,
                             dict(time=0.0, mode=0, cabin=0), clear=(0.15, 0.17, 0.22))
        tile = Image.fromarray(frame)
        ImageDraw.Draw(tile).text((18, 14), name, fill=(245, 240, 228), font=font)
        sheet.paste(tile, ((i % 2) * TILE, (i // 2) * height))
    out = HERE / "preview.png"
    sheet.save(out)
    print("saved", out, "in", round(perf_counter() - t0, 2), "seconds")


if __name__ == "__main__":
    main()
