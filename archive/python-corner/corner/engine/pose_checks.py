"""Build live dressed meshes, select poses, and independently import them in Blender.

Blender reads each exact file once. A pose that kept its bytes keeps the answer it got then.
"""

from cornerctl.slot_guard import current
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
import hashlib
import os
import pickle
import subprocess
import sys
import tempfile

import numpy as np

import directed
from directions import read, require
import kept
import movie
import sound
import subtitles

DEST = (current() / "checks/poses")
BLENDER = Path("/workspace/tools/blender/current/blender")
READER = Path("engine/import_poses.py")


def samples(play, extra):
    result = {k: set() for k in play.curves}
    for s in play.shots:
        for k in s["visible"]:
            result[k].update((s["start"], s["end"] - 1))
    for beat in play.beats.values():
        if beat["actor"] in result:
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
        delta = abs(first.astype(int) - image)
        count = int(np.any(delta, axis=-1).sum())
        require(delta.max() == 1 and count <= 2, 0, "random access changed the image")
        jitter.append(count)
        first = image
    raise ValueError("frame 0 never repeated exactly across a seek")


def smoke(play, scope):
    """Only live modules, each loaded once. __mp_main__ is Python's own second name for the main script."""
    repeat = random_access(play)
    paths = {
        k: Path(m.__file__).resolve() for k, m in list(sys.modules.items())
        if getattr(m, "__file__", None) and k != "__mp_main__"
    }
    live = {k: str(p.relative_to(Path.cwd())) for k, p in paths.items() if p.is_relative_to(play.ENGINE)}
    require(
        {"look", "model", "registry", "sound", "directed"} <= live.keys()
        and len(live) == len(set(live.values()))
        and not any("/archive/corner/" in str(p) or "/discard/" in str(p) for p in paths.values()),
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


def imported(rows, folder):
    """Blender's own reading of each pose in order, and how many it had to read this time."""
    binary = next(p for p in (BLENDER.with_name("blender.real"), BLENDER) if p.exists())
    judge = [kept.program(READER, BLENDER), str(binary.resolve()), binary.stat().st_size, binary.stat().st_mtime_ns]

    def ask(numbers):
        cmd = [BLENDER, "-b", "-t", "4", "--factory-startup", "--python-exit-code", "1", "--python", READER, "--"]
        subprocess.run([*cmd, folder, *map(str, numbers)], check=True)
        found = read(folder / "blender.json")
        return [dict(check, version=found["version"]) for check in found["checks"]]

    return kept.answers("blender", judge, [[r["sha256"], r["triangles"], r["bounds"]] for r in rows], ask)


def models(play):
    """Everything that needs no GPU runs first in forked workers. Blender then reads while the sample is drawn."""
    import craft
    import screening

    prior = os.getenv("CORNER_REUSE_POSES")
    path = DEST / "validation.json"
    if prior and not os.getenv("CORNER_FRESH") and sound.digest(path) == prior:
        info = read(path)
        if os.getenv("CORNER_REUSE_PICTURE") == "1":
            for warning in info["warnings"]:
                print("WARN", warning, flush=True)
            print("REUSE eye samples and face coverage")
        else:
            play.make_cast(reuse_maps=True)

            def sample(frames):
                with movie.studio(play, frames, 720, 4) as (scope, images, _):
                    yield from images
                    require(scope.ctx.error == "GL_NO_ERROR", "models", "graphics error while drawing the sample")

            info["warnings"] = screening.early(play, craft, subtitles.load(current()), sample)
        info["direction"] = sound.digest(current() / "direction.json")
        directed.publish(DEST, {"validation.json": directed.encode(info)})
        print(f"REUSE live imports, random access and {info['poses']} Blender poses")
        return
    play.make_cast(reuse_maps=True)
    poses = [(k, f) for k, frames in samples(play, getattr(craft, "POSES", {})).items() for f in sorted(frames)]
    require(poses, "models", "check cast and staging")
    info, read_back = {}, []
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        folder = Path(tmp)
        rows = list(movie.apart(partial(export, play, k, f, folder) for k, f in poses))
        sound.dump(folder / "source.json", rows)

        def draw(frames):
            with movie.studio(play, frames, 720, 4) as (scope, images, _), ThreadPoolExecutor(1) as aside:
                blender = aside.submit(imported, rows, folder)
                info.update(smoke(play, scope))
                yield from images
                require(scope.ctx.error == "GL_NO_ERROR", "models", "graphics error while drawing the sample")
                read_back.extend(blender.result())

        info["warnings"] = screening.early(play, craft, subtitles.load(current()), draw)
        checks, asked = read_back
        for r, check in zip(rows, checks, strict=True):
            require(
                check["boundsOK"]
                and all(check[k] == r[k] for k in ("sha256", "triangles"))
                and sound.digest(folder / r["name"]) == r["sha256"],
                r["name"],
                "Blender mismatch",
            )
        sound.dump(folder / "blender.json", dict(version=checks[0]["version"], checks=[
            dict(name=r["name"], triangles=c["triangles"], sha256=c["sha256"], boundsOK=c["boundsOK"])
            for r, c in zip(rows, checks)]))
        info.update(direction=sound.digest(current() / "direction.json"), poses=len(rows))
        directed.publish(
            DEST,
            {p.name: p.read_bytes() for p in sorted(folder.iterdir())}
            | {"validation.json": directed.encode(info)},
        )
    same = f", {len(rows) - asked} of them unchanged since it last read them" if asked < len(rows) else ""
    print(f"PASS live imports, random access, {len(rows)} posed GLBs and Blender {checks[0]['version']}{same}")
