from pathlib import Path as P
from sound import dump, digest
import json, sys


def inputs():
    sources = [
        *P("part7").glob("*.py"),
        *P("part7/core").glob("*.py"),
        *P("media/cast_sh2").glob("*.*"),
        *P("media/tex/p4").glob("*.*"),
        *P("media/part5/textures").glob("*.*"),
    ]
    sources += list(
        map(
            P,
            [
                "build_part7.sh",
                "part7/run",
                "part7/SCRIPT.md",
                "part7/approved.json",
                "audio/mix_part7.py",
                "audio/music/neon_drive_bed.wav",
                "kit/glb.py",
                "media/part4/car_cut_uv.glb",
                "media/part4/car_door_w_uv.glb",
                "media/set.glb",
                "media/cards.glb",
            ],
        )
    )
    sources.extend(P(path) for alt, path, sha in json.load(open("part7/approved.json")).values())
    return sorted(set(sources))


def sources():
    files = inputs() + list(
        map(
            P,
            [
                "part7/shots.json",
                "part7/performance.json",
                "part7/animation.json",
                "part7/cameras.json",
                "part7/articulation.json",
                "audio/part7/mix.wav",
                "out/part7.mp4",
            ],
        )
    )
    return {str(k): digest(k) for k in files}


if __name__ == "__main__":
    log = P("out/part7/source_hashes.json")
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
