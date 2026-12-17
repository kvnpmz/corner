"""Paint the head-test bakes (build/bake/bust) the same way the scene maps are painted.

  python paint_bust.py EXPOSURE [raw]   -> build/paint_bust[_raw]/*.png (+ the wall, lit but unpainted)
"""
import sys

import numpy as np

import make_paint as M
import stylize as S

SRC = M.ROOT / "build/bake/bust"
OUT = M.ROOT / "build/paint_bust"


def main(exposure, raw=False):
    out = OUT.with_name(OUT.name + "_raw") if raw else OUT
    out.mkdir(parents=True, exist_ok=True)
    for key, (alb, texels, scale, kw) in M.SPEC.items():
        baked = S.read_exr(SRC / f"{key}.exr")
        if raw:   # light x albedo at full resolution: no regrade, mottle or texel mosaic
            texels, scale = baked.shape[0], 1
        img = S.paint(baked, S.read_png(alb), exposure=exposure, texels=texels, scale=scale, raw=raw, **kw)
        S.write_png(out / f"{key}.png", img)
        print("painted" if not raw else "raw", key, img.shape, flush=True)
    wall = S.read_exr(SRC / "wall.exr") * exposure * np.array([0.55, 0.42, 0.30])   # backdrop base colour (linear)
    S.write_png(out / "wall.png", S.lin_to_srgb(wall))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0, raw="raw" in sys.argv[2:])
