"""Continuity and contact checks at the driver's window."""
import numpy as np
from pink_coupe.cabin import FLOOR as FOOTWELL


def floor(k, f, xyz):
    return FOOTWELL if k == "M" else 0.


# Both exterior setups look over Gus's back. The close opening is Marv's.
PRINCIPAL = {"knock": "M"}


def check(play):
    from ensemble import hands
    from directions import when
    import blocking

    # The reply is not revealed until after the button, glass and music.
    tap, close, on, buzz = [when("moment."+name) for name in ("send","close","radio","buzz")]
    assert when("line.noon.end") < tap < close < on < buzz < when("line.title.start")
    assert when("line.title.end") < when("line.same.start") < play.N
    assert play.N-when("line.same.end") == 5
    assert play.cut[-1]["id"] == "answer"
    assert [e["id"] for e in play.events if "same" in e["text"].lower()] == ["same"]
    first = play.lenses[when("word.noted.noted")]
    for f in range(when("shot.answer.start"), play.N):
        assert all(np.allclose(x,y,rtol=0,atol=1e-10) for x,y in zip(first,play.lenses[f])), (f,first,play.lenses[f])
    assert all(blocking.pane(f)==1 for f in (5,14,on,buzz))
    assert all(blocking.pane(f)==0 for f in range(49,close))
    assert np.all(np.diff([blocking.pane(f) for f in range(close,on)])>0)

    # Screen behind the fingers. Marv reaches it once with his left thumb.
    for k, name, side, f in [("G","thread","R",when("word.noted.noted")),
                             ("G","thread","R",play.N-1), ("M","reply","L",tap)]:
        center, spin = blocking.prop(name, f)
        assert (play.lenses[f][0]-center) @ spin[:,2] > .15
        p = play.pose(k,f)
        digit = 1 if k=="M" else 2
        tip = hands.drawn(p,side,hands.rig.tip(p["R"], p["P"], f"finger{digit}-3.{side}"))
        x,y,z = (tip-center) @ spin
        assert abs(x)<.037 and abs(y)<.077 and .004<abs(z)<.026, (k,f,x,y,z)
        assert (z<0) == (k=="M")
