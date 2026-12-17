"""Compare both exported eye maps with approved paint, and test projected eye regions in the actual H.264 decode."""

import io, json, hashlib, subprocess as sp
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
import play as p, preflight as pf, glb, paint
from storage import output

R = output("out/part13")
movie = output("out/part13.mp4") if output("out/part13.mp4").exists() else R / "candidate.mp4"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def materials():
    maps = {w: np.array(paint.eyes(w)) for w in p.cast}
    sclera, iris = pf.eye_masks()
    assert set(maps) <= set(pf.contract()[1])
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
    for d in [Path("media/cast_part13"), Path("media/part13")]:
        poses = list(json.loads((d / "triangles.json").read_text()))
        for k in poses:
            if d.name == "part13" and k not in {"front","handoff","sightline"}:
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
                front="MGXS",handoff="QG",Skip="T",
                sightline="GMD",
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

p.setup(180,0);p.data()
result=materials()
result['movie_sha256']=sha(movie.read_bytes())
result['frames']={}
targets=[('M',6),('G',76),('G',212),('Y',551),('Y',569),('M',611),('G',1255),('M',1208),('Q',1677),('Q',1785)]
proof=Image.new('RGB',(800,160*len(targets)),'#220f18')
for i,(w,f) in enumerate(targets):
    b=p.Batch();p.person(b,w,f)
    pic=Image.open(R/'detail'/f'{f:04}.png')
    pair=[]
    for j in range(2):
        loc=centre(b,w+str(2+j),f)
        x,y,r=loc
        assert 0<x<720 and 0<y<1280
        pair.append(measure(pic,loc))
        proof.paste(pic.crop((int(x-60),int(y-24),int(x+60),int(y+24))).resize((400,160)),(400*j,160*i))
    result['frames'][str(f)]=pair
proof.save(R/'comparisons/eyes.png')
p.dump(R/'verification/eyes.json',result)
print('PASS',len(targets),'projected pairs and',len(result['glb']),'eye map checks')
