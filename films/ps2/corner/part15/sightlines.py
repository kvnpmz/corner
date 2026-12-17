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
EYES["O"]=EYES["G"]


def landmarks(k, f, row):
    a = registry.lookup(k).pose(row, f)
    head = a["R"]["head"]
    centre = a["H"] + head @ (1.055*(EYES[k]*[0,1,1]+[0,-.0014,.0001]))
    ray = head @ ry(a["gaze"]) @ rx(-a["look"])[:,2]
    return centre, ray, a


def check(movie):
    play.data()
    samples={}
    # The signal travels over radio. Check physical looks at the wet leg, faucet, door and officer.
    for name,k,f,target in [("trousers","M",530,[-.10,.76,.19]),("sensor","M",1067,[.461,.99,.61]),
                             ("door","M",780,[-.34,1.52,-1.11]),("officer","G",1657,landmarks("O",1657,play.curves["O"][1657])[0])]:
        pt,ray,pose=landmarks(k,f,play.curves[k][f])
        angle=float(np.degrees(np.arccos(np.clip(ray @ norm(target-pt),-1,1))))
        samples[name]=dict(frame=f,angle=angle,eye=pt.tolist(),ray=ray.tolist())
    print(samples)
    sound.dump(OUT/"candidate/sightlines.json",dict(sha256=sound.digest(movie),samples=samples,unit="degrees"))
    assert samples["trousers"]["ray"][1]<-.65
    assert samples["sensor"]["ray"][1]<-.55
    assert samples["door"]["ray"][0]<-.87
    assert samples["officer"]["angle"]<16
    print("PASS looks")
if __name__=="__main__":
    check(Path(sys.argv[1]))
