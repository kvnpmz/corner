from pathlib import Path as P
from sound import dump, digest
import json, sys


def inputs():
    sources = [*P("shared").glob("*.py"), *P("part6").glob("*.py")]
    sources.extend(
        map(
            P,
            [
                "part6/SCRIPT.md",
                "part6/approved.json",
                "part6/foley.json",
                "audio/mix_part6.py",
                "kit/glb.py",
                "media/cast_sh2/marv.glb",
                "media/cast_sh2/gus.glb",
                "media/part3/extra1_sit_booth.glb",
                "media/part3/extra2_sit_booth.glb",
                "media/part5/textures/brushed_concrete.jpg",
                "media/part5/textures/weathered_plank_siding.jpg",
                "media/part5/textures/white_stucco.jpg",
            ],
        )
    )
    sources.extend(P(path) for alt, path, sha in json.load(open("part6/approved.json")).values())
    sources.append(P(json.load(open("part6/foley.json"))["smack"]["path"]))
    return sorted(set(sources))


def sources():
    files = inputs() + list(
        map(
            P,
            [
                "part6/shots.json",
                "part6/performance.json",
                "part6/animation.json",
                "part6/cameras.json",
                "part6/articulation.json",
                "audio/part6/mix.wav",
                "out/part6.mp4",
            ],
        )
    )
    return {str(k): digest(k) for k in files}


if __name__ == "__main__":
    log = P("out/part6/source_hashes.json")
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
