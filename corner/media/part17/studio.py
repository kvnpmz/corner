"""A small stage around the asset, seen through the real engine.Look."""

from pathlib import Path

import look
import numpy as np
from model import Mesh, O, ry
from PIL import Image

HERE = Path(__file__).resolve().parent
VIEWS = {
    "hero": ((-5.15, 2.53, 6.35), (0, 0.65, 0.17), 56),
    "profile": ((8.6, 1.25, 0), (0, 0.68, 0), 56),
}


def stage():
    m = Mesh()
    m.box([0, -0.05, 0], [64, 0.1, 64], "bbbbbb", "plaster", spec=-41)
    rng = np.random.default_rng(17)
    for a in range(0, 360, 90):
        with m.at(O, ry(a)):
            m.quad([[-31, 0, -29], [31, 0, -29], [31, 69, -29], [-31, 69, -29]], "cccccc", "metal", spec=-40)
            for x in range(-25, 26, 3):
                h = rng.uniform(1.1, 3.1)
                m.box([x, h * 0.5, -23], [3.14, h, 1.4], "403447", "plaster", spec=-42)
                for t in range(3):
                    if rng.random() > 0.41:
                        m.box([x + t - 1, h - 0.42, -22.28], [0.3, 0.32, 0.04], "ce845c", spec=-42)
            m.box([0, 0.31, -12], [26, 0.62, 0.72], "433641", "plaster", spec=-42)
            m.box([0, 0.644, -12], [26, 0.08, 0.78], "99706b", "metal", spec=-42)
    return m.pack()


def scope(width=720, samples=4):
    import coupe

    camera = look.Look(
        width, samples=samples, episode=coupe.shader(studio=True), samplers=coupe.SAMPLERS, once=samples == 4
    )
    coupe.upload(camera)
    return camera


def views():
    from coupe import Controls

    left = Controls(door_left=62)
    right = Controls(door_right=62)
    front = ((0, 1.65, 7.65), (0, 0.607, 0.31), 48)
    three = ((4.45, 2.81, -6.67), (0, 0.592, -0.125), 58)
    rim = ((2.95, 0.559, 1.171), (0.9, 0.383, 1.17), 85)
    turn = ((2.652, 0.632, 2.66), (0.88, 0.412, 1.18), 80)
    return {
        "exterior": [
            ("Front three-quarter", VIEWS["hero"], {}),
            ("Rear three-quarter", three, {}),
            ("Left profile", VIEWS["profile"], {}),
            ("Nose", front, {}),
        ],
        "controls": [
            (
                "Driver door   /   +X   /   62°",
                ((4.84, 2.6, -3.91), (0.03, 0.67, -0.345), 81),
                {"controls": left, "glass": False},
            ),
            (
                "Passenger door   /   −X   /   62°",
                ((-4.84, 2.6, -3.91), (-0.03, 0.67, -0.345), 81),
                {"controls": right, "glass": False},
            ),
            (
                "Boot lid   /   48°",
                ((2.93, 2.6, -5.34), (0, 0.793, -0.41), 81),
                {"controls": Controls(boot_angle=48)},
            ),
            (
                "Both doors and boot open",
                ((4.6, 3.4, -5.9), (0, 0.807, -0.2), 71),
                {"controls": Controls(28, -23, 62, 62, 48), "glass": False},
            ),
        ],
        "wheels": [
            ("Front left   /   0° spin", rim, {}),
            ("Front left   /   32° spin", rim, {"controls": Controls(32)}),
            ("Steer   /   −24°", turn, {"controls": Controls(0, -24)}),
            ("Steer   /   +24°", turn, {"controls": Controls(0, 24)}),
        ],
        "cabin": [
            (
                "Cabin   /   roof removed",
                ((0.18, 4.68, -0.53), (0, 0.54, -0.53), 77),
                {"exterior": False, "omit": ("headliner",)},
            ),
            ("Dash, gauges and centre console", ((0, 1.31, -0.72), (0, 0.68, 0.44), 98), {"glass": False}),
            (
                "Saddle upholstery and bolsters",
                ((1.56, 1.66, 0.547), (-0.105, 0.694, -0.105), 102),
                {"exterior": False, "omit": ("card_L", "headliner")},
            ),
            ("Headliner and rear shelf", ((0, 1.025, 0.425), (0, 1.094, -0.59), 108), {"glass": False}),
        ],
        "seating": [
            (
                "Through the windscreen   /   Marv and Gus",
                ((0, 1.718, 3.2), (0, 1.01, 0), 63),
                {"transmission": 0.88},
            ),
            (
                "Gus   /   grip and knee clearance",
                ((0.015, 1.33, -0.33), (0.412, 0.872, 0.287), 83),
                {"glass": False},
            ),
            (
                "Marv   /   passenger window",
                ((-1.76, 1.195, 0.326), (-0.27, 1.025, -0.139), 86),
                {"transmission": 0.9},
            ),
            (
                "Full bodies   /   driver cutaway",
                ((2.931, 0.964, 0.285), (0.15, 0.754, -0.094), 88),
                {"exterior": False, "omit": ("card_L", "headliner")},
            ),
        ],
        "headlights": [
            ("Left profile", ((3.0, 0.781, 1.952), (0.663, 0.677, 1.868), 49), {}),
            ("Left front three-quarter", ((2.21, 1.14, 3.22), (0.605, 0.669, 1.91), 58), {}),
            ("Right fender", ((-3.32, 0.64, 3.25), (-0.516, 0.691, 1.691), 53), {}),
            ("Across the hood", ((0, 1.772, 4.882), (0, 0.68, 1.934), 67), {}),
        ],
    }


def render_view(cam, ground, camera, options, *, full=False):
    import coupe

    options = options.copy()
    common = {"cabin": 0, "mode": 0, "time": 0.0, "driveZ": options.get("pos", O)[2]}
    if "transmission" in options:
        pixels = coupe.through_glass(cam, camera, scene=[ground], common=common, **options)
    else:
        pixels = cam.render([ground] + coupe.layers(**options), camera, common)
    if full:
        return pixels
    h, w = pixels.shape[:2]
    y = round((h - w / 1.75) / 2)
    return Image.fromarray(pixels[y : h - y])


def sheets():
    import hashlib
    import json

    from PIL import ImageDraw, ImageFont

    proof = HERE / "checks"
    proof.mkdir(exist_ok=True)
    cam = scope()
    ground = {"draws": cam.upload(stage())}
    print(cam.ctx.info["GL_RENDERER"])

    def font(size):
        return ImageFont.truetype("/usr/share/fonts/TTF/inter/InterDisplay-SemiBold.ttf", size)

    meta = {
        "renderer": cam.ctx.info["GL_RENDERER"],
        "samples": cam.samples,
        "once": cam.once,
        "lit_size": [cam.w, cam.h],
        "views": {},
    }
    groups = views()
    for number, (name, shots) in enumerate(groups.items(), 1):
        sheet = Image.new("RGB", (1500, 1024), "#191721")
        draw = ImageDraw.Draw(sheet)
        draw.text((24, 18), "THE CORNER    /    PART 17", font=font(20), fill="#f8979d")
        draw.text((24, 40), "Pink coupe     /     " + name.capitalize(), font=font(34), fill="#fff2e2")
        draw.text((1475, 55), f"{number:02}    /    {len(groups):02}", font=font(22), fill="#f8979d", anchor="rm")
        meta["views"][name] = []
        for i, (label, camera, options) in enumerate(shots):
            options = dict(cast="GM" if name in ("seating", "controls") else "", **options)
            img = render_view(cam, ground, camera, options)
            x, y = 24 + 732 * (i % 2), 96 + 458 * (i // 2)
            sheet.paste(img, (x, y))
            draw.text((x, y + 420), label, font=font(20), fill="#f3dcd7")
            meta["views"][name].append({"label": label, "camera": camera, "options": options})
        sheet.save(proof / (name + "_4views.png"))
    cam.release(ground["draws"])
    meta["runtime"] = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for pattern in ["*.npz", "*.glsl", "rig.json", "coupe.py", "studio.py"]
        for f in HERE.glob(pattern)
    }
    (proof / "renders.json").write_text(json.dumps(meta, indent=2, default=vars) + "\n")


if __name__ == "__main__":
    sheets()
