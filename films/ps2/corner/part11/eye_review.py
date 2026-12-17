"""Compare both exported eye maps with approved paint, and test projected eye regions in the actual H.264 decode."""

import io, json, hashlib, subprocess as sp
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
import play as p, preflight as pf, glb, paint
from storage import output

R = output("out/part11")
movie = output("out/part11.mp4") if output("out/part11.mp4").exists() else R / "candidate.mp4"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def materials():
    maps = {w: np.array(paint.eyes(w)) for w in p.cast}
    sclera, iris = pf.eye_masks()
    assert set(maps) == set(pf.contract()[1])
    base = paint.control_texture()
    mid = (base + np.asarray(paint.saturated_eye())) * 0.5
    assert np.array_equal(paint.midpoint_texture(), np.rint(mid))
    approved = np.rint(mid + 0.28 * (base - mid))
    assert np.array_equal(maps["M"][sclera], approved[sclera])
    results = {
        "sclera": sha(maps["M"][sclera].tobytes()),
        "reference_mean": maps["M"][181:203, 264:334].mean((0, 1)).round(2).tolist(),
        "iris": {},
        "glb": {},
    }
    for w, m in maps.items():
        pf.eye_colour(m, w)
        assert np.array_equal(pf.cast_eyes(w), m)
        results["iris"][w] = sha(m[iris].tobytes())
    assert len(set(results["iris"].values())) == len(maps)
    for d in [Path("media/cast_part11"), Path("media/part11")]:
        poses = list(json.loads((d / "triangles.json").read_text()))
        for k in poses:
            if d.name == "part11" and k not in {"front","handoff","sightline"}:
                continue
            j, b = glb.read(d / (k + ".glb"))
            ids = []
            for m in j["images"]:
                name = m["name"]
                if len(name) != 2 or name[1] not in "23":
                    continue
                view = j["bufferViews"][m["bufferView"]]
                start = view.get("byteOffset", 0)
                pixels = np.asarray(
                    Image.open(io.BytesIO(b[start : start + view["byteLength"]])).convert("RGB")
                )
                assert np.array_equal(pixels, maps[name[0]]), (k, name)
                ids.append(name)
            role = k.split("-")[0]
            roles = dict(
                Marv="M",
                Gus="G",
                Destiny="D",
                Ex="X",
                Bride="B",
                Girlfriend="S",
                Priest="P",
                front="MGXS",handoff="GX",Skip="T",
                sightline="GXS",
            ).get(role, k[-1])
            assert sorted(ids) == sorted(w + side for w in roles for side in "23"), (k, ids)
            results["glb"][k] = ids
    return results


def centre(b, name, f):
    vertices, faces, _ = b.parts[name, 2]
    a = np.concatenate(vertices)
    pos, aim, fov = p.lenses[f]
    z = p.unit(pos - aim)
    x = p.unit(np.cross([0, 1, 0], z))
    y = np.cross(z, x)
    focal = 640 / np.tan(np.deg2rad(fov * 0.5))
    matches = []
    for tri in np.concatenate(faces).reshape(-1, 3):
        v = a[tri]
        uv = np.c_[v[:, 6:8], np.ones(3)].T
        if abs(np.linalg.det(uv)) < 1e-10:
            continue
        weights = np.linalg.solve(uv, [0.5, 0.5, 1])
        if min(weights) < -1e-5:
            continue
        rel = weights @ v[:, :3] - pos
        scale = focal / (-rel @ z)
        matches.append((scale, 360 + rel @ x * scale, 640 - rel @ y * scale))
    scale, x, y = max(matches)
    return x, y, scale * 0.01786


def measure(img, loc):
    x, y, r = loc
    y0, x0 = int(y - 1.1 * r), int(x - 1.1 * r)
    pixels = np.asarray(img.crop((x0, y0, int(x + 1.1 * r), int(y + 1.1 * r))), float)
    j, i = np.mgrid[: pixels.shape[0], : pixels.shape[1]]
    i = (i + 0.5 + x0 - x) / r
    j = (j + 0.5 + y0 - y) / r
    t = np.hypot(i, j)
    red, g, b = pixels.transpose(2, 0, 1)
    shell = (abs(j) < 0.161) & (abs(i) > 0.36) & (abs(i) < 0.8)
    glint = np.hypot(i + 0.115, j + 0.14) < 0.11
    core = t < 0.115
    ring = (t > 0.21) & (t < 0.29) & ~glint
    stats = dict(
        centre=[round(float(v), 1) for v in loc],
        red=int((shell & (red > 125) & (red - g > 76) & (red - b > 61) & (g > 21) & (b > 20)).sum()),
        pupil=round(float(pixels[core].mean()), 1),
        glint=round(float(pixels[glint].mean(1).max()), 1),
        iris=pixels[ring].mean(0).round(1).tolist(),
    )
    return stats


def run():
    p.setup(180, 0)
    p.data()
    result = materials()
    result["movie_sha256"] = sha(movie.read_bytes())
    result["frames"] = {}
    targets=[('G', 'attack', 8), ('G', 'attack', 61), ('X', 'lunch', 20), ('G', 'order', 38), ('X', 'duck', 6), ('S', 'sharing', 22), ('G', 'freeze', 19), ('G', 'terms', 50), ('M', 'christmas', 18), ('G', 'why', 21), ('M', 'sidepieces', 29), ('M', 'sidepieces', 55), ('S', 'burger', 22), ('G', 'his', 24), ('G', 'his', 67), ('X', 'release', 5)]
    sheet = Image.new("RGB", (1080, len(targets) * 234 + 46), "#14262e")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 24)
    for n, (w, key, offset) in enumerate(targets):
        f = p.start[key] + offset
        buf = sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                str(f / 30),
                "-i",
                movie,
                "-vframes",
                "1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        assert len(buf) == 720 * 1280 * 3
        img = Image.frombytes("RGB", (720, 1280), buf)
        b = p.Batch()
        p.person(b, w, f)
        eyes = sorted([centre(b, w + i, f) for i in "23"])
        stats = [measure(img, loc) for loc in eyes]
        result["frames"][str(f)] = stats
        print(w, f, stats, flush=True)
        x, y, _ = np.mean(eyes, axis=0).round().astype(int)
        x = np.clip(x, 203, 517)
        crop = img.crop((x - 203, y - 54, x + 203, y + 54))
        sheet.paste(crop.resize((812, 216), Image.Resampling.LANCZOS), (240, 30 + n * 234))
        for j, s in enumerate([dict(M="MARV", G="GUS", D="DESTINY", X="TANNER",T="SKIP", S="GIRLFRIEND")[w], f"{f:04d}"]):
            draw.text((32, 90 + 50 * j + n * 234), s, fill=("#ffcc83", "#ffe9d5")[j], font=font)
    sheet.save(R / "comparisons/eyes.png")
    for f, pair in result["frames"].items():
        for eye in pair:
            assert eye["red"] >= 30 and eye["pupil"] < 45 and eye["glint"] > 118, (f, eye)
            r, g, b = eye["iris"]
            assert g / r > 0.42 and b / r > 0.24, (f, eye)
    result["status"] = "pass"
    p.dump(R / "verification/eyes.json", result)
    print("PASS", len(p.cast), "characters", len(result["glb"]), "models")


if __name__ == "__main__":
    run()
