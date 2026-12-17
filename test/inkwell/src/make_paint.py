"""Baked light maps -> painted display textures (build/paint/*.png).

Texel densities are chosen per asset so that, at the shot's framing, the face keeps
its drawing (about 1 screen px per texel, with the blotchy paint in the albedo itself),
clothing shows a visible soft mosaic (4 to 6 px per texel, like the references' shirts),
and the room reads as broad painted planes.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import stylize as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TREE = ROOT / os.environ.get("INKWELL_BUILD", "build")
BAKE = TREE / "bake/scene"
PAINT = TREE / "paint"
TEX = TREE / "tex"

EXPOSURE = 1.4

# name: (albedo for light separation, texels, upscale, extra settings)
SPEC = {
    "body_hi": (TEX / "skin_albedo.png", 512, 4, dict(terminator=0.30, mottle=0.12, mottle_scale=60, seed=3, floor=0.06,
                                                      shadow=(0.86, 0.84, 1.06), light=(1.03, 1.0, 0.95), tint_sat=0.6,
                                                      chroma=1.0)),
    "cloth_hi": (TEX / "cloth_albedo.png", 256, 6, dict(terminator=0.40, mottle=0.26, mottle_scale=28, seed=5, floor=0.06)),
    "eyes_hi": (TEX / "eye_albedo.png", 256, 2, dict(terminator=0.1, mottle=0.0)),
    "knit_hi": (TEX / "knit_albedo.png", 256, 4, dict(terminator=0.40, mottle=0.18, mottle_scale=20, seed=6, floor=0.06)),
}
if os.environ.get("INKWELL_BUILD", "build") != "build":
    # The afterrain jacket carries pockets, buttons and a badge: twice the texels of the sweater.
    SPEC["cloth_hi"] = (TEX / "cloth_albedo.png", 512, 3, dict(terminator=0.40, mottle=0.20, mottle_scale=40, seed=5,
                                                               floor=0.06))
SET = {
    "set_room": (768, 3, dict(terminator=0.30, mottle=0.24, mottle_scale=22, seed=11, floor=0.06)),
    "set_furn": (384, 4, dict(terminator=0.35, mottle=0.20, mottle_scale=16, seed=12, floor=0.06)),
    "set_props": (512, 3, dict(terminator=0.30, mottle=0.14, mottle_scale=14, seed=13, floor=0.06)),
}


def run(exposure=EXPOSURE, bake=BAKE, out=PAINT, raw=False):
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(bake.glob("*.exr")):
        name = f.stem
        if name.startswith("albedo_"):
            continue
        baked = S.read_exr(f)
        key = name.split("_", 1)[1] if name.split("_", 1)[0] in ("down", "turn") else name
        if key in SPEC:
            alb_path, texels, scale, kw = SPEC[key]
            albedo = S.read_png(alb_path)
        elif key in SET:
            texels, scale, kw = SET[key]
            albedo = None
        else:
            continue
        if albedo is None:
            albedo = S.lin_to_srgb(np.clip(S.read_exr(bake / f"albedo_{key[4:]}.exr"), 0, 1))
        img = S.paint(baked, albedo, exposure=exposure, texels=texels, scale=scale, raw=raw, **kw)
        S.write_png(out / f"{name}.png", img)
        print("painted", name, img.shape, flush=True)


if __name__ == "__main__":
    run(float(sys.argv[1]) if len(sys.argv) > 1 else EXPOSURE)
