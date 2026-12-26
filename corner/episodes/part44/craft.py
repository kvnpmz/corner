from characters import crew
CAST = {"A": crew, "B": crew}

from pink_coupe.cabin import FLOOR as FOOTWELL
import numpy as np
from directions import when

HIDDEN={"watch":"The watch dial and the edge of the sleeve.",
        "steps":"The turn from the car toward the house, back to camera.",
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
    for name,side,bid in [("one","L","first"),("two","R","second")]:
        step=when("moment."+name)
        assert 0<lines[bid]["start"]-step<=5
        foot=lambda f:play.pose("M",f)["P"]["foot."+side][1]
        assert foot(step-9)>foot(step)+.025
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


# In the two long shots both 80-pixel eye sample boxes cover both eyes.
# Measure the encoded contrast in the wide frame and validate each eye's
# colour separately under the same light from the same point in space.
WIDE={"earlier":"A","away":"G"}


def check_eyes(key,opened):
    assert len(opened)>=6, (key,len(opened))
    red,blue,contrast,left,right=np.median(opened,axis=0)
    if key in WIDE:
        assert contrast>20 and np.percentile(opened[:,2],10)>16,(key,contrast)
    else:
        assert red>2 and min(left,right)>15,(key,red,left,right)


def review(play,movie,reports):
    import screening,staging,paint
    from ensemble import men
    from PIL import Image
    for k in "MG":
        assert np.array_equal(men.PLAIN["eye"+k],np.asarray(paint.eyes(k).convert("RGB")))
    for key,actor in WIDE.items():
        rows=reports["eyes"]["measurements"][key]
        samples=[r[0] for r in rows if r[1]<.15]
        zoom=[]
        for i in np.linspace(0,len(samples)-1,9,dtype=int):
            f=samples[i]
            eye=play.lenses[f][0]
            face=screening.landmarks(actor,f,play.pose(actor,f))
            left,right=screening.sockets(play.lenses[f],face)
            assert abs(left[0]-right[0])<80,(key,f,left,right)
            aim=face["centre"]
            angle=float(np.rad2deg(2*np.arctan(.213/np.linalg.norm(eye-aim))))
            lens=(eye,aim,angle)
            detail=Image.fromarray(staging.draw(f,play.prepare(f),lens=lens))
            zoom.append([f,*screening.eyes(detail,lens,face)[1]])
        # The standard bilateral colour test, now on non-overlapping sockets.
        screening.eye_stats({key:zoom},object())
