"""Engine side of the ferry proof: the live engine redraws the V4 ferry shot, frame for frame.

    sh part15/run part15/ferry_proof.py

Needs `part15/ferry_reference.py` to have run.  The maps are rebuilt here from the study's
source images by the engine's own processing, the scene of every frame is the one the study
drew, and light, contact and finishing all run in `engine/look.py` on the graphics card.
OpenCV is not available to this process.  Results go to `out/part15/verification/ferry-proof.json`
and matched sheets to `out/part15/comparisons`.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import art
import look
import model
from model import col

ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path(os.environ["CORNER_ENGINE"]).resolve()
assert ENGINE == ROOT / "engine"
for module in (art, look, model):
    assert Path(module.__file__).resolve().parent == ENGINE, module
assert "cv2" not in sys.modules and not any(name.startswith("engine.") for name in sys.modules)
DATA = Path("/workspace/test/afterrain/v4/data")
REF = ROOT / "out/part15/tmp/ferry"
reference = json.load(open(ROOT / "out/part15/verification/ferry-reference.json"))
A = np.asarray


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def library():
    """The study's `art.library`, map for map and in its order, on the engine's processing."""
    paint = art.Painter(1138)
    wash, size = paint.wash, art.size

    def read(name):
        return art.read(DATA / (name + ".png"))

    def mineral(s, n, amt):
        return paint.mineral(read(s), n, amt)

    co = read("oil")
    maps = {
        "grain": wash(64, l=0.074) * np.ones(3),
        "flesh": mineral("cotton_jersey", 56, 0.029),
        "metal": mineral("brushed_concrete", 96, 0.104),
        "elm": mineral("weathered_plank_siding", 144, 0.208),
        "cloth": mineral("cotton_jersey", 88, 0.069),
        "rib": mineral("cotton_jersey", 64, 0.069)
        * (1 + 0.18 * np.cos(np.arange(64) * np.pi * 0.5))[None, :, None],
        "flat": np.ones((2, 2, 3)),
        "port": size(read("gulf"), 768, 512),
        "sleeve": size(co[633:1248, 634:1249], 65) * wash(65, l=0.086),
        "shell": size(co[627:1254, :627], 101) * wash(101, l=0.084),
        "locks": size(co[:619, 632:1249], 66) * wash(66, l=0.13),
        "head": size(read("base"), 500),
        "curl": read("curl"),
        "twill": read("twill"),
        "paint": size(co[:627, :627], 122) * wash(122, l=0.047),
    }
    n = 1200
    base = Image.new("RGB", (n, 600), "#1d404a")
    d = ImageDraw.Draw(base)
    gold = "#eac47c"
    font = ImageFont.truetype(str(DATA / "DejaVuSerif-Bold.ttf"), 108)
    for j, b in enumerate("STELLA"):
        x = 594 + 99 * (j - 2.5)
        for offset, color in [(6, "#112b34"), (0, gold)]:
            d.text((x, 224 + offset), b, font=font, anchor="mm", fill=color)
    for x in [235, 965]:
        pts = []
        for i in range(16):
            a = i * np.pi / 8
            r = 12 if i % 2 else (26 if i % 4 else 43)
            pts.append((x + r * np.sin(a), 222 + r * np.cos(a)))
        d.polygon(pts, fill=gold)
    for y, thick in [(94, 9), (111, 3), (329, 4), (342, 9)]:
        d.line([0, y, n, y], fill="#cf954f", width=thick)
    for j in [-1, 1]:
        d.polygon([(600 + j * 333, 111), (600 + j * 238, 111), (600 + j * 318, 129)], fill=gold)
        d.polygon([(600 + j * 333, 329), (600 + j * 238, 329), (600 + j * 318, 311)], fill=gold)
    color = size(A(base).astype("f") / 255, 246, 123)
    fleck = mineral("brushed_concrete", 246, 0.079)[:123]
    wood = mineral("weathered_plank_siding", 246, 0.16)[:123]
    trim = (wood[:, :, 0] + fleck[:, :, 0]) > 2.32
    color[trim] = color[trim] * 0.52 + col("60513a") * 0.48
    maps["stella"] = color * wood * fleck
    h, w = np.mgrid[0:32, 0:40]
    maps["rope"] = (
        (1 + 0.26 * np.sin((w / 10.0 + h / 8.0) * np.pi * 2))[:, :, None]
        * wash(40, 32, l=0.12)
        * np.ones(3)
    )
    h, w = np.mgrid[0:40, 0:40] / 39
    maps["lamp"] = (
        col("ff8b28") + (np.sin(h * np.pi) * np.sin(w * np.pi))[:, :, None] * [0.41, 0.49, 0.35]
    ) * wash(40, l=0.058)
    maps["panel"] = mineral("weathered_plank_siding", 112, 0.076)
    maps["plaster"] = mineral("white_stucco", 162, 0.039)
    return maps


def scene(f):
    data = np.load(REF / f"scene-{f:03d}.npz")
    part = lambda prefix: {k.split(":", 1)[1]: data[k] for k in data.files if k.startswith(prefix)}
    uniforms = {k: (v.item() if v.ndim == 0 else v) for k, v in part("uniform:").items()}
    camera = part("camera:")
    return part("mesh:"), (camera["eye"], camera["aim"], float(camera["fovy"])), uniforms


def compare(a, b):
    """Differences between two eight-bit frames."""
    d = np.abs(a.astype(np.int16) - b.astype(np.int16))
    mse = float((d.astype("d") ** 2).mean())
    return dict(
        max=int(d.max()), differing=int((d > 0).sum()), values=int(d.size),
        psnr=None if mse == 0 else round(float(10 * np.log10(255**2 / mse)), 2),
    )


def worst(rows):
    differing = sum(r["differing"] for r in rows)
    values = sum(r["values"] for r in rows)
    psnr = [r["psnr"] for r in rows if r["psnr"] is not None]
    return dict(
        frames=len(rows), identical=sum(r["differing"] == 0 for r in rows), max=max(r["max"] for r in rows),
        differing=differing, values=values, share=differing / values, lowest_psnr=min(psnr) if psnr else None,
    )


def sheet(path, ours, theirs, gain=64):
    d = np.abs(ours.astype(np.int16) - theirs.astype(np.int16))
    board = np.concatenate([theirs, ours, np.uint8(np.clip(d * gain, 0, 255))], axis=1)
    Image.fromarray(board).save(path)


def main():
    result = dict(engine=str(ENGINE.relative_to(ROOT)), study=reference["study"])
    # Texture processing.
    maps = library()
    assert list(maps) == list(reference["maps"])
    checks = {}
    for name, im in maps.items():
        want = reference["maps"][name]
        theirs = np.load(REF / f"map-{name}.npy")
        checks[name] = dict(
            shape=list(im.shape), dtype=str(im.dtype),
            image=digest(im) == want["image"] and im.dtype == theirs.dtype and np.array_equal(im, theirs),
            pixels=digest(art.pixels(im)) == want["pixels"],
        )
    result["maps"] = checks
    result["maps_identical"] = all(c["image"] and c["pixels"] for c in checks.values())
    print("maps", len(checks), "identical" if result["maps_identical"] else "DIFFER", flush=True)

    scope = look.Look(1080, deliver=720)
    result["renderer"] = scope.ctx.info["GL_RENDERER"]
    result["opengl"] = scope.ctx.info["GL_VERSION"]
    scope.maps(maps)
    still = np.load(REF / "set.npz")
    fixed = scope.upload({k: still[k] for k in still.files})
    bind = dict(portrait="paint", cloth="sleeve", skin="flesh")
    scope.time()
    frames = {}
    kept = {}
    for key, want in reference["frames"].items():
        f = int(key)
        mesh, camera, uniforms = scene(f)
        small = scope.render([dict(draws=fixed, bind=bind), dict(mesh=mesh)], camera, uniforms)
        full = scope.full()
        row = dict(
            lit_identical=digest(scope.raw()) == want["raw"],
            full=compare(full, np.load(REF / f"full-{f:03d}.npy")),
            small=compare(small, np.load(REF / f"small-{f:03d}.npy")),
        )
        frames[key] = row
        if f in reference["kept"]:
            kept[f] = (full.copy(), small.copy())
        if f % 30 == 0:
            print(f, row, flush=True)
    clock = dict(scope.clock)
    scope.time(False)
    count = len(frames)
    result["frames"] = frames
    result["lit_identical"] = sum(r["lit_identical"] for r in frames.values())
    result["full"] = worst([r["full"] for r in frames.values()])
    result["small"] = worst([r["small"] for r in frames.values()])
    result["milliseconds_per_frame"] = dict(
        card={k: round(1000 * v / count, 2) for k, v in clock.items()},
        processor_finish=round(1000 * reference["seconds_per_frame"]["finish"], 2),
        processor_reduce=round(1000 * reference["seconds_per_frame"]["reduce"], 2),
    )

    # The finishing pass alone, on the study's own lit frames.
    alone = {}
    for f in reference["kept"]:
        scope.load(np.load(REF / f"raw-{f:03d}.npy").astype("f"))
        scope.finish()
        alone[str(f)] = dict(
            full=compare(scope.full(), np.load(REF / f"full-{f:03d}.npy")),
            small=compare(scope.read(scope.small), np.load(REF / f"small-{f:03d}.npy")),
        )
        sheet(ROOT / f"out/part15/comparisons/ferry-match-{f:03d}.png", kept[f][1], np.load(REF / f"small-{f:03d}.npy"))
        Image.fromarray(kept[f][1]).save(ROOT / f"out/part15/comparisons/ferry-engine-{f:03d}.png")
        Image.fromarray(np.load(REF / f"small-{f:03d}.npy")).save(ROOT / f"out/part15/comparisons/ferry-v4-{f:03d}.png")
    result["finish_alone"] = alone

    # Multisampling of the light step, for delivery: what it changes against the study's setting.
    smooth = look.Look(1080, deliver=720, samples=4, ctx=scope.ctx)
    smooth.maps(maps)
    fixed4 = smooth.upload({k: still[k] for k in still.files})
    samples = {}
    for f in reference["kept"]:
        mesh, camera, uniforms = scene(f)
        small = smooth.render([dict(draws=fixed4, bind=bind), dict(mesh=mesh)], camera, uniforms)
        d = np.abs(small.astype(np.int16) - kept[f][1].astype(np.int16)).max(axis=2)
        samples[str(f)] = dict(
            compare(small, kept[f][1]),
            pixels_over_2=float((d > 2).mean()), pixels_over_8=float((d > 8).mean()),
            mean=float(np.abs(small.astype(np.int16) - kept[f][1].astype(np.int16)).mean()),
        )
        sheet(ROOT / f"out/part15/comparisons/ferry-samples4-{f:03d}.png", small, kept[f][1], gain=8)
    result["samples4_against_samples0"] = samples

    (ROOT / "out/part15/verification/ferry-proof.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("renderer", "maps_identical", "lit_identical", "full", "small", "milliseconds_per_frame", "finish_alone")}, indent=1))
    ok = (
        result["maps_identical"] and result["lit_identical"] == count
        and result["full"]["max"] <= 1 and result["small"]["max"] <= 1
    )
    print("RESULT ferry proof", "PASS" if ok else "FAIL", count, "frames; lit identical", result["lit_identical"],
          "; 1080 max", result["full"]["max"], "share %.2e" % result["full"]["share"],
          "; 720 max", result["small"]["max"], "share %.2e" % result["small"]["share"])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
