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
    a = play.pose(k,f)
    head = a["R"]["head"]
    centre = a["H"] + head @ (1.055*(EYES[k]*[0,1,1]+[0,-.0014,.0001]))
    ray = head @ ry(a["gaze"]) @ rx(-a["look"])[:,2]
    return centre, ray, a


def check(movie):
    play.data()
    samples={}
    for f in (70,90,314,406,497,580,629,729,943,1031,1190,1232,1258,1478,1499,1530):
        pt,ray,p=landmarks('G',f,play.curves['G'][f])
        target=landmarks('M',f,play.curves['M'][f])[0]
        angle=float(np.degrees(np.arccos(np.clip(ray@norm(target-pt),-1,1))))
        samples[f]=dict(eye=pt.tolist(),target=target.tolist(),angle=angle)
    assert max(a['angle'] for a in samples.values())<15,samples
    assert play.curves['G'][1472,16]-play.curves['G'][1464,16]>35
    assert np.ptp(play.curves['G'][1464:1473,7])<2
    from preflight import sight
    angles=[float(np.degrees(np.arccos(sight(play.pose('M',f))[2]))) for f in range(play.N)]
    assert max(angles)<6
    sound.dump(OUT/'checks/sightlines.json',dict(sha256=sound.digest(movie),samples=samples,unit='degrees',roadMax=max(angles)))
    print('PASS passenger glances, eye cut, road looks',max(angles))
if __name__=='__main__':check(Path(sys.argv[1]))
