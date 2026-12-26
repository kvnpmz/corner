"""Continuity and contact checks at the driver's window."""
import numpy as np
from pink_coupe.cabin import FLOOR as FOOTWELL


def floor(k, f, xyz):
    return FOOTWELL if k == "M" else 0.


# Both exterior setups look over Gus's back. The close opening is Marv's.
PRINCIPAL = {"knock": "M"}
HIDDEN = {"inbox": "Gus is behind the lens. Only the hand and screen are in the insert."}


def knock_check(play):
    """Project the posed knuckles onto the actual triangles in the curved pane."""
    import pink_coupe as coupe
    from ensemble import hands

    glass = coupe.make(omit=set(coupe.RIG["parts"])-{"glass_L"}).pack()["flat"]
    planes = []
    for tri in glass[:,:3].reshape(-1,3,3):
        plane = np.c_[tri[:,1:],np.ones(3)]
        if abs(np.linalg.det(plane)) > 1e-9:
            planes.append((np.linalg.inv(plane), tri[:,0]))
    for f in range(22):
        p = play.pose("G",f)
        r, pos = p["R"],p["P"]
        rig = hands.rig
        skin, _ = rig.skin(r,pos,rig.hands["Lxyz"],rig.hands["Lweight"],matrices=rig.matrices(r,pos))
        pts = hands.drawn(p,"L",skin)
        uv = np.c_[pts[:,1:],np.ones(len(pts))]
        gap = np.inf
        for inverse, depth in planes:
            weights = uv @ inverse
            inside = weights.min(axis=1) >= 0
            if inside.any():
                gap = min(gap,(pts[inside,0]-weights[inside] @ depth).min())
        assert gap >= -.0005, ("knuckles through the glass",f,gap)
        assert (gap < .002) == (f in (5,14)), ("two knocks",f,gap)
        if f == 21:
            assert gap > .05, "hand still on the pane when it starts to slide"


def check(play):
    from ensemble import hands
    from directions import when
    import blocking

    knock_check(play)
    # The reply is not revealed until after the button, glass and music.
    tap, close, on, buzz = [when("moment."+name) for name in ("send","close","radio","buzz")]
    assert when("line.noon.end") < tap < close < on < buzz < when("line.reaction.start")
    reveal = when("shot.inbox.start")
    assert when("line.reaction.end") < when("word.sender.defense") < reveal < when("line.sender.end")
    assert play.N-when("line.sender.end") >= 30
    assert play.cut[-1]["id"] == "inbox"
    assert not any("same" in e["text"].lower() for e in play.events)
    first = play.lenses[when("word.noted.noted")]
    for f in range(when("shot.answer.start"), reveal):
        assert all(np.allclose(x,y,rtol=0,atol=1e-10) for x,y in zip(first,play.lenses[f])), (f,first,play.lenses[f])
    assert play.lenses[reveal][2] > play.lenses[-1][2]
    assert all(blocking.pane(f)==1 for f in (5,14,on,buzz))
    assert all(blocking.pane(f)==0 for f in range(49,close))
    assert np.all(np.diff([blocking.pane(f) for f in range(close,on)])>0)

    # Only the last insert looks into the screen. Check the grip on both sides.
    for k, name, side, f in [("G","thread","R",when("word.noted.noted")),
                             ("G","thread","R",play.N-1), ("M","reply","L",tap)]:
        center, spin = blocking.prop(name, f)
        view = (play.lenses[f][0]-center) @ spin[:,2]
        assert view < -.15 if f >= reveal else view > .15
        p = play.pose(k,f)
        digit = 1 if k=="M" else 2
        tip = hands.drawn(p,side,hands.rig.tip(p["R"], p["P"], f"finger{digit}-3.{side}"))
        x,y,z = (tip-center) @ spin
        assert abs(x)<.037 and abs(y)<.077 and .004<abs(z)<.026, (k,f,x,y,z)
        assert (z<0) == (k=="M")
