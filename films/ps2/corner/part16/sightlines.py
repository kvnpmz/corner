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
EYES["C"]=EYES["F"]=EYES["G"]


def landmarks(k, f, row):
    a = registry.lookup(k).pose(row, f)
    head = a["R"]["head"]
    centre = a["H"] + head @ (1.055*(EYES[k]*[0,1,1]+[0,-.0014,.0001]))
    ray = head @ ry(a["gaze"]) @ rx(-a["look"])[:,2]
    return centre, ray, a


def check(movie):
    play.data()
    samples={}
    for name,k,f,d in [
        ("look","M",81,"G"),("think","M",141,"G"),("mile","G",270,"M"),
        ("good","M",355,"G"),("hear","C",430,"M"),("count","M",493,"C"),
        ("tired","C",627,"M"),("date","M",757,"C"),("hand","G",935,"M"),
        ("no","C",988,"G"),("last","C",1032,"M"),("campus","M",1128,"C"),
        ("fourth","C",1304,"M"),("exchange","C",1458,"M"),("nod","M",1462,"C"),
        ("listen","M",1515,"C"),("stairs","C",1515,"M"),("end","C",1540,"M")]:
        pt,ray,pose=landmarks(k,f,play.curves[k][f])
        target=landmarks(d,f,play.curves[d][f])[0]
        angle=float(np.degrees(np.arccos(np.clip(ray @ norm(target-pt),-1,1))))
        samples[name]=dict(frame=f,angle=angle,eye=pt.tolist(),ray=ray.tolist())
        print(name,round(angle,2),norm(target-pt).round(2),ray.round(2))
    sound.dump(OUT/"candidate/sightlines.json",dict(sha256=sound.digest(movie),samples=samples,unit="degrees"))
    assert max(v["angle"] for v in samples.values())<15
    print("PASS looks")
if __name__=="__main__":
    check(Path(sys.argv[1]))
