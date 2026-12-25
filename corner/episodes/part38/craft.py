"""Review targets for The Step Challenge."""
from characters import team

CAST = {k: team for k in team.TEAM}
HIDDEN = {
    "launch": "Low angle on the pack's first footfalls.",
    "stow": "The starting pistol is going away.",
    "slam": "Wide angle on the coupe as the driver's door closes.",
    "dial": "Insert of the radio button.",
    "lead": "Wide tracking view through the windshield with the pack behind.",
    "tail": "View from between the two seats of the runners gaining.",
    "band": "Insert on the right wrist by the steering wheel.",
    "evidence": "Gus looks down at the watch.",
    "tape": "The coupe catches the tape at bumper height.",
}
PRINCIPAL = {"offer": "G", "winner": "D", "payroll": "D", "starter": "M"}

SIGHTS = [
    ("G",[.164,.898,.255],[470,490,511,1183,1198],8),
    ("G",[-.221,.921,.05],[1579,1581],11),
    ("G","M",[1597,1600,1625],12),
]


def crossings(f,people):
    # The offered hand stays out in front of Gus. He never takes it.
    if f>=1558 and "G" in people and "M" in people:
        from mesh_checks import hands
        import play
        hand = hands(people["M"][1],play.cast["M"])[1]
        yield "Marv's right hand",hand,"Gus",people["G"][1]


MATCH = [14, 17, 41, 56, 83, 95, 104]
POSES = {"M": [14,56,95], "D": [37,48,108]}


def floor(k, f, xyz):
    return .203 if k=="G" or k=="M" and f>=71 else 0.


def check(play):
    """Check the shot, hand, band and separation using the actual solved skeletons."""
    import numpy as np
    import blocking as b
    import marv_pistol
    from directions import when
    from ensemble import hands
    from screening import project
    from staging import watch_frame

    p = play.pose("M", b.BANG)
    at, R = p["gun"]
    muzzle = at + R @ marv_pistol.MUZZLE
    assert np.allclose(R[:,0], [0,1,0]) and muzzle[1] > p["H"][1]+.25
    assert b.controls(b.BANG).door_left > 60
    for f in range(b.BANG,b.BANG+5):
        at, R = play.pose("M",f)["gun"]
        project(play.lenses[f],at+R@marv_pistol.MUZZLE)

    # The index must actually reach the power button.
    for f in (b.ON,when("moment.stop")):
        p = play.pose("M",f)
        index = hands.drawn(p,"R",hands.rig.tip(p["R"],p["P"],"finger2-3.R"))
        assert np.linalg.norm(index-[.088,.744,.406]) < .004, (f,index)
    for f in range(102,when("moment.stop"),4):
        assert b.run("D",f)["z"] < -3.4
    for name in ("band","evidence","offer"):
        first,last = when("shot."+name+".start"),when("shot."+name+".end")
        for f in range(first+(12 if name=="offer" else 0),last):
            p=play.pose("M",f)
            w=p["P"]["wrist.R"]
            origin,rotation=watch_frame(p)
            assert abs(np.linalg.norm(origin-w)-.032) < 1e-6
            project(play.lenses[f], origin)
            if name=="offer":
                assert w[0]<-.13 and p["P"]["wrist.L"][0]>.48
                project(play.lenses[f], hands.grip(p,"R"))
            else:
                project(play.lenses[f],origin+rotation@[0,0,.065])
    assert play.events[-1]["speaker"]=="G" and play.events[-1]["text"]=="Other hand."
    assert when("cue.accuse.end") < when("line.other.start")
    assert when("line.rules.end") < when("moment.snap") < when("moment.stop") < when("line.race.start")


def check_stems(events, stems):
    import blocking as b
    import numpy as np
    from directions import when
    start,stop=b.ON*1600,when("moment.stop")*1600
    music=stems["music"]
    assert not music[:start].any() and not music[stop:].any()
    assert all(chunk.any() for chunk in np.array_split(music[start:stop],48))
    foley=abs(stems["foley"])
    assert np.argmax(foley[:20*1600,0])//1600==b.BANG
