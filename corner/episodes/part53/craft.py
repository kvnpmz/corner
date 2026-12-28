"""For insert shots the audience follows hands or a screen rather than a face."""
from characters import dates
from pink_coupe.cabin import FLOOR as ROAD
CAST={"C":dates,"F":dates}
SILENCE=[("dialogue","line.date.end",None)]
HIDDEN={"desk":"Seated in profile beyond the mouse and his raised shoes.","log":"Over his shoulder, only the paper and fingertip matter.",
        "mouse":"Marv's finger and mouse in extreme closeup.",
        "draw":"The gun and his eyes are in profile.",
        "size":"The scale of two men relative to the display.",
        "passenger":"We see the passenger from outside as she ducks into the car."}
def floor(k,f,xyz):
    return ROAD if (1480<=f<1550 or (k=="C" and 1433<=f<1480)) else 0.


def check(play):
    """Story clock, contact at the close box, and the choice to type."""
    import numpy as np
    from ensemble import hands
    import blocking as b
    import operations as ops
    import marv_pistol as gun
    from directions import when
    cast={e["speaker"] for e in play.events}
    lines={e["id"]:e["text"] for e in play.events}
    assert cast=={"G","M"}
    assert lines["trust"]=="It's called trust, Gus."
    assert when("line.password.end")<when("line.trust.start")<when("line.trust.end")<=when("line.meet.start")
    assert [(e["speaker"],e["id"],e["text"]) for e in play.events[-3:]]==[
        ("G","hacker","That's the hacker."),
        ("M","fate","You call her a hacker. I call it fate."),
        ("M","date","First time gooning ever got me a date.")]
    assert when("line.fate.end")<when("line.date.start")<when("line.date.end")<when("moment.shut")
    assert [b.profile(f) for f in (0,*b.CHANGE)]==list("4321HF")
    assert all(b.profile(f)=="3" for f in range(623,733))
    assert when("line.nobody.end")<when("moment.here")<when("shot.wave.start")
    # The finger runs down the eleven identical rows without leaving the page.
    for f in (451,461,478,490,506):
        p=play.pose("G",f)
        o,r=ops.paper(f)
        u=r.T@(hands.grip(p,"R",[2])-o)
        assert np.linalg.norm(u-[.068,ops.list_y(f),.008])<.003,(f,u)
    hit=when("moment.bang")
    assert when("moment.click")<hit<when("line.twice.start")
    assert when("shot.button.start")<hit<when("shot.hole.start")
    assert all(set(play.cut[f]["visible"])<={"M"} for f in range(623,733))
    for f in range(hit-6,hit+4):
        p=play.pose("M",f)
        o,r=b.prop("pistol",f)
        for side,spot in (("R",b.GRIP),("L",[-.17,-.044,-.083])):
            assert np.linalg.norm(o+r@spot-p["P"]["wrist."+side])<.002,(f,side)
        if f==hit:
            delta=b.TARGET-(o+r@gun.MUZZLE)
            assert delta@r[:,0]>.27 and np.linalg.norm(np.cross(delta,r[:,0]))<.001
    assert all(np.allclose(b.prop("pistol",f)[0],b.REST) for f in [175,758,1654])
    for f in (1366,1377,1392,1405):
        p,q=play.pose("M",f),play.pose("C",f)
        elbow=.42*p["P"]["wrist.L"]+.58*p["P"]["lowerarm01.L"]
        assert np.linalg.norm(hands.grip(q,"R")-elbow)<.09
    assert b.door(1434)>54 and b.door(1478)==0
    assert when("line.date.end")<when("moment.olga")<when("shot.type.start")<b.KEYS[0]
    assert len(b.KEYS)==8 and b.KEYS[0]==when("moment.first") and b.KEYS[-1]==when("moment.last")
    for f in b.KEYS:
        x,y,z=hands.grip(play.pose("G",f),"R",[2])
        assert .068<x<.41 and abs(y-.785)<.005 and .399<z<.539
    assert play.N-b.KEYS[-1]==13

def check_stems(events,stems):
    import numpy as np
    from directions import when
    music=stems["music"]
    assert not music[:when("moment.shut")*1600].any()
    assert np.std(music[1490*1600:1540*1600])>.025
    assert 0<np.std(music[1724*1600:1773*1600])<.02
    def bonk(f):
        a=f*1600
        return stems["foley"][a+700:a+6700,0]
    assert np.corrcoef(bonk(645),bonk(717))[0,1]>.96
