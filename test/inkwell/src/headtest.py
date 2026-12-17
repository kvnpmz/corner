"""Controlled head-and-shoulders test (inside Blender).

  blender -b -P headtest.py -- bake            bake hi-poly lighting into build/bake/bust/
  blender -b -P headtest.py -- live hi|lo      render with live Cycles lighting
  blender -b -P headtest.py -- baked DIR TAG   render the low-poly with baked maps as emission
  Several commands can share one process, joined by "+", with options like exp=-1 interp=Closest.
"""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_util as U  # noqa: E402
import rigs  # noqa: E402
from bake import bake_object, material_for  # noqa: E402

TEXTURES = {
    "skin": str(U.ROOT / "build/tex/skin_albedo.png"),
    "eyes": str(U.ROOT / "build/tex/eye_albedo.png"),
    "cloth": str(U.ROOT / "build/tex/cloth_albedo.png"),
}
OUT = U.ROOT / "study/test2_head"
BAKE = U.ROOT / "build/bake/bust"
CAM = ((-0.42, -1.02, 0.83), (0.0, 0.0, 0.75), 52)


def scene():
    scn = U.reset()
    obs = U.load_char(U.BUILD / "char/bust.npz")
    for name, ob in obs.items():
        U.assign(ob, material_for(name, TEXTURES))
    wall = rigs.backdrop()
    obs["wall"] = wall
    rigs.build("window")
    U.camera(CAM[0], CAM[1], lens=CAM[2])
    return scn, obs


def show(obs, names):
    for k, o in obs.items():
        o.hide_render = k not in names


def run(args):
    """Options ride along as key=value tokens: exp=-1 (view exposure, stops), interp=Closest."""
    opts = dict(a.split("=", 1) for a in args if "=" in a)
    args = [a for a in args if "=" not in a]
    scn, obs = scene()
    if args[0] == "bake":
        U.cycles(scn, samples=64)
        BAKE.mkdir(parents=True, exist_ok=True)
        show(obs, {"body_hi", "eyes_hi", "cloth_hi", "wall"})
        for name, size in (("body_hi", 2048), ("cloth_hi", 1024), ("eyes_hi", 512), ("wall", 256)):
            bake_object(obs[name], size, BAKE / f"{name}.exr", 64)
            print("baked", name, flush=True)
    elif args[0] == "live":
        tag = args[1]
        U.cycles(scn, samples=96, w=720, h=1280)
        scn.view_settings.exposure = float(opts.get("exp", 0))
        show(obs, {f"body_{tag}", f"eyes_{tag}", "cloth_hi", "wall"})
        U.render(OUT / f"live_{tag}.png")
    elif args[0] == "baked":
        src, tag = Path(args[1]), args[2]
        interp = opts.get("interp", "Linear")
        U.cycles(scn, samples=24, w=720, h=1280, denoise=False)
        scn.view_settings.exposure = float(opts.get("exp", 0))
        show(obs, {"body_lo", "eyes_lo", "cloth_hi", "wall"})
        for name, key in (("body_lo", "body_hi"), ("eyes_lo", "eyes_hi"), ("cloth_hi", "cloth_hi"), ("wall", "wall")):
            ext = ".exr" if (src / f"{key}.exr").exists() else ".png"
            img = U.image(src / f"{key}{ext}", "Linear Rec.709" if ext == ".exr" else "sRGB")
            U.assign(obs[name], U.emission(name + "_em", img, interp=interp))
        for li in [o for o in scn.objects if o.type == "LIGHT"]:
            li.hide_render = True
        scn.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
        U.render(OUT / f"baked_{tag}.png")
    print("done", " ".join(args), flush=True)


def main():
    """Several commands can share one Blender process: -- live hi + live lo + baked DIR raw"""
    args = sys.argv[sys.argv.index("--") + 1:]
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = []
    for a in args + ["+"]:
        if a == "+":
            if cmd:
                run(cmd)
            cmd = []
        else:
            cmd.append(a)


if __name__ == "__main__":
    main()
