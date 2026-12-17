"""Measure the central resting line of sight in world space on dialogue holds."""
import json
import sys
from pathlib import Path
import numpy as np
import play, registry
from model import rx, ry, norm
from readings import OUT, sound
from characters.bones import CAST

EYES = {k: np.load(CAST/registry.lookup(k).DESIGN["head"])["eye"] for k in "MG"}


def landmarks(k, f, row):
    a = registry.lookup(k).pose(row, f)
    head = a["R"]["head"]
    centre = a["H"] + head @ (1.055*(EYES[k]*[0,1,1]+[0,-.0014,.0001]))
    ray = head @ ry(a["gaze"]) @ rx(-a["look"])[:,2]
    return centre, ray, a


def holds(rows):
    measures = {}
    for k, other, spans in [("M","G",[(80,110),(198,208),(268,272)]),
                             ("G","M",[(33,65),(155,166),(247,277)])]:
        samples = []
        for start, end in spans:
            for f in range(start, end):
                pt, ray, pose = landmarks(k, f, rows[k][f])
                target = landmarks(other, f, rows[other][f])[0]
                angle = np.degrees(np.arccos(np.clip(ray @ norm(target-pt),-1,1)))
                if pose["blink"] < .25:
                    samples.append((f, round(float(angle),3)))
        measures[k] = dict(median=float(np.median([d for _,d in samples])),
                           worst=max(samples,key=lambda x:x[1]), samples=samples)
    return measures


def check(movie):
    play.data()
    study = movie.resolve().parents[1] if movie.parent.name == "look" else OUT
    before = holds(json.loads((study/"early/inputs/part15/animation.json").read_text())["actors"])
    current = holds(play.curves)
    for k in "MG":
        print(k,"angular deviation (degrees), workprint to look",before[k]["median"],
              current[k]["median"],"worst",current[k]["worst"])
        assert current[k]["median"] < 7 and current[k]["worst"][1] < 14
    sound.dump(movie.parent/"checks/sightlines.json",dict(
        sha256=sound.digest(movie), workprint=before, look=current, unit="degrees"))


if __name__=="__main__":
    check(Path(sys.argv[1]))
