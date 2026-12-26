from characters import crew
CAST = {"A": crew, "B": crew}

from pink_coupe.cabin import FLOOR as FOOTWELL
import numpy as np
from directions import when

HIDDEN={"steps":"The turn from the car toward the house, back to camera.",
        "shoe":"Watch the second foot touch down.",
        "dirt":"The muzzle and empty earth fill the frame.",
        "nothing":"Seen from behind so we wait at the closed door with them.",
        "ignition":"Only the turn of the key in the steering column."}
PRINCIPAL={"earlier":"A","away":"G"}


def floor(k,f,xyz):
    return FOOTWELL if k=="G" or k=="M" and f>=when("shot.ignition.start") else 0.


def check(play):
    import blocking
    lines={e["id"]:e for e in play.events}
    for name,actor,text in [
        ("paying","G","We're not the ones paying."),
        ("over","M","Had to start over."),
        ("noon","M","A hundred grand in cash by noon, or I walk right back in there and goon.")]:
        assert (lines[name]["speaker"],lines[name]["text"])==(actor,text)
    assert set(e["speaker"] for e in play.events)==set("MG")
    assert 1500<=play.N<=1800
    report=when("moment.report")
    assert play.cut[report]["id"]=="dirt"
    assert all("M" not in shot["visible"] for shot in play.shots if shot["set"]=="yard")
    assert blocking.impact()[0]>1.6
    for f in range(when("shot.earlier.start"),when("shot.nothing.end")):
        pos,spin=blocking.pistol(f)
        assert spin[1,0]<-.28
        if f==report:
            assert spin[0,0]>.25
            for k in "AB":
                assert play.pose(k,f)["H"][0]<pos[0]
        import business
        for side,name,sign in [("L","pistol",1),("R","brace",-1)]:
            grip=np.array(business.GRIPS[name]["wrist"])*[1,1,sign]
            hand=play.pose("B",f)["P"]["wrist."+side]
            assert np.linalg.norm(hand-pos-spin@grip)<.002,(f,side,hand,pos+spin@grip)
    for f in range(when("shot.rescue.start"),when("moment.leave")):
        a,b=[play.pose(k,f) for k in "AB"]
        assert np.linalg.norm(a["H"]-b["H"])>.197
    assert lines["start"]["end"]<when("moment.key")<when("moment.catch")<when("shot.rescue.start")<when("moment.leave")
    assert blocking.distance(play.N-1)>3


def check_stems(events,stems):
    start=when("moment.catch")*1600
    assert not stems["music"][:start].any()
    assert np.std(stems["music"][start:])>.01
    bang=when("moment.report")*1600
    assert np.std(stems["foley"][bang:bang+8000])>.02
