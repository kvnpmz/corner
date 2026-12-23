"""Rehearse staging before the edit is compiled: chosen frames, cameras and casts, written to
work/detail/rehearse/NAME.jpg. Usage: rehearse.py WIDTH NAME:FRAME:SHOT:SET:CAST ..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from model import Mesh
import castmaps
import registry
import roster
import voicebank
from ensemble import men
import blocking as b
import staging

OUT = Path(__file__).parent / "work/detail/rehearse"


def main(width, specs):
    OUT.mkdir(parents=True, exist_ok=True)
    events = voicebank.conform()
    cast, _ = castmaps.build(roster.order, men)
    for k, man in cast.items():
        staging.fit(k, man)
    staging.cast_bind = lambda k: cast[k].bind
    staging._cast = lambda: cast
    scope = staging.stage(width, 4)
    Image.fromarray(np.asarray(Image.frombytes("RGB", scope.atlas["photo"].size, scope.atlas["photo"].read())))\
        .transpose(Image.FLIP_TOP_BOTTOM).save(OUT / "photo.png")
    for spec in specs:
        name, f, shot_id, setname, visible, *view = spec.split(":")
        f = int(f)
        shot = dict(id=shot_id, start=f, duration=60, set=setname, visible=list(visible))
        rows = {k: np.array(b.base(k, f, events, None), float) for k in roster.order}
        poses = {}

        def person(k):
            p = staging.pose_row(k, f, rows[k], events)
            m = Mesh()
            module = registry.lookup(k)
            module.build(m, cast[k], p)
            module.dress(m, cast[k], p)
            staging.details(k, m, p)
            poses[k] = p
            return p, m

        layers = staging.layers_for(f, shot, events, Mesh, person)
        for k in ("M", "G"):
            if k not in poses:
                poses[k] = staging.pose_row(k, f, rows[k], events)
        lens = b.camera(f, shot) if not view else (A := [float(x) for x in view[0].split(",")], (A[:3], A[3:6], A[6]))[1]
        lens = (np.array(lens[0], float), np.array(lens[1], float), lens[2])
        image = staging.frame(f, shot, events, layers, lens, poses=poses)
        Image.fromarray(image).save(OUT / f"{name}.jpg", quality=93)
        print("wrote", name, f)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:])
