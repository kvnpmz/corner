"""Build live dressed meshes, select poses, and independently import them in Blender."""

from cornerctl.slot_guard import current
from pathlib import Path
import hashlib
import pickle
import subprocess
import sys
import tempfile

import numpy as np

import directed
from directions import read, require
import sound

DEST = (current() / "checks/poses")
BLENDER = "/workspace/tools/blender/current/blender"


def samples(play, extra):
    result = {k: set() for k in play.curves}
    for s in play.shots:
        for k in s["visible"]:
            result[k].update((s["start"], s["end"] - 1))
    for beat in play.beats.values():
        result[beat["actor"]].add(beat["peak"])
    for k, frames in extra.items():
        require(k in result, k, "unknown pose ID")
        result[k].update(frames)
    for k, frames in result.items():
        if not frames:
            frames.add(0)
        require(all(type(f) is int and 0 <= f < play.N for f in frames), k, "out of range pose")
    return result


def random_access(play):
    """Require identical prepared layers and an exact RGB repeat across a seek."""
    def frame():
        # Prepared layers already cross process boundaries in the movie renderer.
        layers = play.prepare(0), play.lenses[0], play.cut[0]
        digest = hashlib.sha256(pickle.dumps(layers, protocol=5)).hexdigest()
        return digest, np.asarray(play.render(0)).copy()

    digest, first = frame()
    jitter = []
    for _ in range(6):
        play.render(play.N // 2)
        again, image = frame()
        require(again == digest, 0, "random access changed the geometry or camera")
        require(image.shape == first.shape, 0, "random access changed the resolution")
        if np.array_equal(first, image):
            return dict(inputSHA=digest, exact=True, retryPixels=jitter)
        # The same Iris Xe draw can round one or two pixels differently. Report
        # each occurrence. Larger differences or persistent changes fail.
        delta = abs(first.astype(int) - image)
        count = int(np.any(delta, axis=-1).sum())
        require(delta.max() == 1 and count <= 2, 0, "random access changed the image")
        jitter.append(count)
        first = image
    raise ValueError("frame 0 never repeated exactly across a seek")


def smoke(play):
    scope = play.setup(720, 4)
    repeat = random_access(play)
    paths = {
        k: Path(m.__file__).resolve() for k, m in list(sys.modules.items()) if getattr(m, "__file__", None)
    }
    live = {k: str(p.relative_to(Path.cwd())) for k, p in paths.items() if p.is_relative_to(play.ENGINE)}
    require(
        {"look", "model", "registry", "sound", "directed"} <= live.keys()
        and len(live) == len(set(live.values()))
        and not any("/archive/corner/" in str(p) for p in paths.values()),
        "imports",
        "use only live modules",
    )
    return dict(paths=live, randomAccess=repeat, gpu=scope.ctx.info["GL_RENDERER"])


def export(play, k, f, dest):
    from kit import glb

    require(Path(glb.__file__).resolve() == Path.cwd() / "kit/glb.py", "glb", "restore live writer")
    wr = glb.Writer()
    pose, batch = play.person(k, f)
    prims = []
    for name, v in batch.pack().items():
        require(
            v.ndim == 2 and v.shape[1] >= 8 and len(v) and len(v) % 3 == 0 and np.isfinite(v).all(),
            (k, f, name),
            "invalid triangle mesh",
        )
        n = v[:, 3:6].copy()
        n /= np.maximum(1e-10, np.linalg.norm(n, axis=-1, keepdims=True))
        n[np.linalg.norm(n, axis=1) < 0.8] = [0, 1, 0]
        mat = wr.material(name, [0.68, 0.64, 0.56, 1])
        prims.append(dict(P=v[:, :3], N=n, UV=v[:, 6:8], IDX=np.arange(len(v)).reshape(-1, 3), MAT=mat))
    wr.mesh(k, prims)
    wr.js["nodes"] = [dict(name=k, mesh=0)]
    wr.js["scenes"][0]["nodes"] = [0]
    for key in ("skins", "animations", "samplers", "images", "textures"):
        del wr.js[key]
    path = dest / f"{k}-{f:03}.glb"
    wr.save(path)
    read, _ = glb.read(path)
    count = sum(read["accessors"][p["indices"]]["count"] // 3 for p in read["meshes"][0]["primitives"])
    require(count > 0, (k, f), "empty posed mesh")
    points = np.vstack([p["P"] for p in prims])
    return dict(
        name=path.name,
        sha256=sound.digest(path),
        triangles=count,
        bounds=[points.min(0).tolist(), points.max(0).tolist()],
    )


def models(play):
    import craft
    import screening

    info = smoke(play)
    info["eyeWarnings"] = screening.early(play, craft)
    selected = samples(play, getattr(craft, "POSES", {}))
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        folder = Path(tmp)
        rows = [export(play, k, f, folder) for k, frames in selected.items() for f in sorted(frames)]
        require(rows, "models", "check cast and staging")
        sound.dump(folder / "source.json", rows)
        subprocess.run(
            [
                BLENDER,
                "-b",
                "-t",
                "4",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "--python",
                "engine/import_poses.py",
                "--",
                folder,
            ],
            check=True,
        )
        checks = read(folder / "blender.json")["checks"]
        for r, check in zip(rows, checks, strict=True):
            require(
                check["boundsOK"]
                and all(check[k] == r[k] for k in ("name", "sha256", "triangles"))
                and sound.digest(folder / r["name"]) == r["sha256"],
                r["name"],
                "Blender mismatch",
            )
        info.update(direction=sound.digest(current() / "direction.json"), poses=len(rows))
        directed.publish(
            DEST,
            {p.name: p.read_bytes() for p in sorted(folder.iterdir())}
            | {"validation.json": directed.encode(info)},
        )
    print("PASS live imports, random access, posed GLBs and Blender", len(rows))
