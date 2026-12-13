from pathlib import Path as P
from sound import dump, digest
import json, sys


def inputs():
    sources = [
        *P("part8").glob("*.py"),
        *P("part8/control").glob("*.py"),
        *P("part8/core").glob("*.py"),
        *P("media/cast_sh2").glob("*.*"),
        *P("media/tex/p4").glob("*.*"),
        *P("media/part5/textures").glob("*.*"),
    ]
    sources += list(
        map(
            P,
            [
                "build_part8.sh",
                "part8/INDEX.md",
                "part8/run",
                "part8/requirements.txt",
                "out/part8/checker/tools/video_check.py",
                "part8/SCRIPT.md",
                "part8/approved.json",
                "audio/mix_part8.py",
                "audio/music/neon_drive_bed.wav",
                "kit/glb.py",
                "media/part4/car_cut_uv.glb",
                "media/part4/car_door_w_uv.glb",
                "media/set.glb",
                "media/cards.glb",
            ],
        )
    )
    sources.extend(P(path) for alt, path, sha in json.load(open("part8/approved.json")).values())
    return sorted(set(sources))


def sources():
    files = inputs() + list(
        map(
            P,
            [
                "part8/shots.json",
                "part8/performance.json",
                "part8/animation.json",
                "part8/cameras.json",
                "part8/articulation.json",
                "audio/part8/mix.wav",
                "out/part8.mp4",
            ],
        )
    )
    files += (
        list(P("media/cast_part8").glob("*.glb"))
        + list(P("media/part8").glob("*.glb"))
        + list(P("audio/part8").glob("*.wav"))
        + [
            P("out/part8/captions.srt"),
            P("media/cast_part8/triangles.json"),
            P("media/part8/triangles.json"),
        ]
    )
    return {str(k): digest(k) for k in sorted(set(files))}


if __name__ == "__main__":
    log = P("out/part8/source_hashes.json")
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
