from pathlib import Path as P
from sound import dump, digest
import json, sys


def inputs():
    sources = [
        *P("part9").glob("*.py"),
        *P("part9/control").glob("*.py"),
        *P("part9/reference").glob("*.*"),
        *P("part9/core").glob("*.py"),
        *P("media/cast_sh2").glob("*.*"),
        *P("media/tex/p4").glob("*.*"),
        *P("media/part5/textures").glob("*.*"),
    ]
    sources += list(
        map(
            P,
            [
                "build_part9.sh",
                "part9/INDEX.md",
                "part9/README.md",
                "part9/storyboard/initial.md",
                "part9/run",
                "part9/requirements.txt",
                "out/part9/checker/tools/video_check.py",
                "part9/SCRIPT.md",
                "part9/approved.json",
                "audio/mix_part9.py",
                "kit/glb.py",
                "media/part4/car_cut_uv.glb",
                "media/part4/car_door_w_uv.glb",
            ],
        )
    )
    sources.extend(P(path) for alt, path, sha in json.load(open("part9/approved.json")).values())
    for folder in ["part9/runtime", "part5/lib", "out/part9/checker/tools"]:
        sources.extend(f for f in P(folder).rglob("*")
                       if f.is_file() and "__pycache__" not in f.parts and f.suffix not in (".pyc", ".pyo"))
    return sorted(set(sources))


def sources():
    files = inputs() + list(
        map(
            P,
            [
                "part9/shots.json",
                "part9/performance.json",
                "part9/animation.json",
                "part9/cameras.json",
                "part9/articulation.json",
                "audio/part9/mix.wav",
                "out/part9.mp4",
            ],
        )
    )
    files += (
        list(P("media/cast_part9").glob("*.glb"))
        + list(P("media/part9").glob("*.glb"))
        + list(P("audio/part9").glob("*.wav"))
        + [
            P("out/part9/captions.srt"),
            P("media/cast_part9/triangles.json"),
            P("media/part9/triangles.json"),
        ]
    )
    return {str(k): digest(k) for k in sorted(set(files))}


if __name__ == "__main__":
    log = P("out/part9/source_hashes.json")
    if sys.argv[1] == "record":
        dump(log, sources())
    elif sys.argv[1] == "verify":
        old = json.loads(log.read_text())
        new = sources()
        stale = [k for k in set(old) | set(new) if old.get(k) != new.get(k)]
        if stale:
            raise ValueError(f"Changed since master render: {stale}")
    else:
        for k in inputs():
            if not k.exists():
                raise FileNotFoundError(f"Restore {k} from the production archive")
