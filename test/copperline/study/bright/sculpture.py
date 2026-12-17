"""Optional GLB contact model of the artwork, grouped for further editing."""

from pathlib import Path
import sys
from craft import Artwork, ORIGIN, AXIS, SCALE, unit
from stage import Batch
import numpy as np
import glb, painter, feline, porto, garden


def export(frame):
    scene = glb.Writer()
    materials = {}
    textures = {}

    def add(name, fn):
        batch = Batch()
        fn(Artwork(batch))
        prims = []
        for (t, mode), (verts, indices, count) in batch.parts.items():
            a = np.concatenate(verts)
            f = np.concatenate(indices).reshape(-1, 3)
            p = (a[:, :3] - ORIGIN) @ AXIS / SCALE
            normal = unit(a[:, 3:6] @ AXIS)
            normal[np.linalg.norm(normal, axis=1) < 0.5] = [0, 1, 0]
            q = p[f]
            direction = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
            flip = (direction * normal[f].mean(1)).sum(1) < 0
            f[flip] = f[flip, ::-1]
            f = f[np.linalg.norm(direction, axis=1) > 1e-12]
            if len(f) == 0:
                continue
            if t and t not in textures:
                textures[t] = scene.add_texture(Path("assets", t + ".png").read_bytes(), t)
                scene.js["samplers"][-1].update(magFilter=9729, minFilter=9987)
            if (t, mode) not in materials:
                materials[t, mode] = scene.material(
                    (t or "solid") + " / " + str(mode), [1, 1, 1, 1], textures.get(t)
                )
                mat = scene.js["materials"][-1]
                mat["extras"] = {"part12_mode": int(mode)}
                if t in ["ivy", "roseleaf", "petals"]:
                    mat.update(alphaMode="MASK", alphaCutoff=0.42)
            c = np.clip(a[:, 8:], 0, 1) ** 2.2
            prims.append(
                dict(
                    P=p, N=normal, UV=a[:, 6:8], IDX=f, MAT=materials[t, mode], C=np.c_[c, np.ones(count)]
                )
            )
        idx = scene.mesh(name, prims)
        scene.js["scenes"][0]["nodes"].append(len(scene.js["nodes"]))
        scene.js["nodes"].append(dict(name=name, mesh=idx))

    pose = feline.position(frame)
    actor = painter.Renzo()
    add("Renzo", lambda m: actor.draw(m, frame, painter.block(frame), pose))
    add("Pip", lambda m: feline.draw(m, frame, pose))
    add("Coping and cover", porto.coping)
    add("Flowerpot", garden.planter)
    add("Lantern", porto.balcony_lamp)
    add("Loggia", porto.house)
    add("Bell tower and town", porto.town)
    add("Dusk", porto.sky)
    path = "Vespro.glb"
    print(scene.save(path), "bytes")
    j, b = glb.read(path)
    for i, acc in enumerate(j["accessors"]):
        data = glb.accessor(j, b, i)
        assert np.isfinite(data).all()
    for mesh in j["meshes"]:
        count = 0
        for p in mesh["primitives"]:
            f = glb.accessor(j, b, p["indices"])
            assert f.max() < j["accessors"][p["attributes"]["POSITION"]]["count"]
            count += f.size // 3
        print(mesh["name"], count, "triangles")


if __name__ == "__main__":
    export(int(sys.argv[1]) if len(sys.argv) > 1 else 90)
