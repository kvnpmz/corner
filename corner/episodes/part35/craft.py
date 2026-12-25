"""Preserve the syllables either side of two long silences in Gus's reads."""
import numpy as np


def repair(key, name, raw):
    assert name == "oneBeat"
    left, right = {"threat": (40, 80), "embassy": (40, 52)}[key]
    i, j = left * 1600, right * 1600
    assert np.max(np.abs(raw[i:j])) < .014 * np.max(np.abs(raw))
    fade = np.linspace(0., 1., 240)
    return np.r_[raw[:i-240], raw[i-240:i]*(1.-fade)+raw[j-240:j]*fade, raw[j:]]


def check(play):
    """The reverse angle is only for rehearsal. Check the final lenses, grip and swipe paths."""
    import business
    import itertools
    import look
    from directions import when
    from ensemble import hands
    import staging

    crew = business.crew()
    body = np.array(list(itertools.product([-.038,.038],[-.077,.077],[-.005,.012])))
    for f, (eye, target, fov) in enumerate(play.lenses):
        center, basis = crew.prop("phone", f)
        ray = eye - center
        assert ray @ basis[:, 2] > .24*np.linalg.norm(ray), ("screen facing audience", f)

        if "G" not in play.cut[f]["visible"]:
            # No loose phone at the edge of Marv's close-ups.
            pts = body @ basis.T + center
            clip = np.c_[pts,np.ones(len(pts))] @ look.view(eye,target,fov,9/16)[0].T
            assert np.all(clip[:,0] > clip[:,3]), ("unheld phone", f)

    # Probe the finger in the phone's own coordinate system, including midstroke.
    def tip(f, side, digit):
        p = play.pose("G", f)
        center, basis = crew.prop("phone", f)
        bone = f"finger{digit}-3.{side}"
        q = hands.drawn(p, side, hands.rig.tip(p["R"], p["P"], bone))
        return (q-center) @ basis

    for name, sign in (("flick",1),("more",1),("last",1),("rewind",-1)):
        beat = when("moment."+name)
        tips = np.array([tip(f,"L",2) for f in range(beat-4,beat+5)])
        assert np.all(sign*np.diff(tips[:,1])>0), (name,"gesture reversed")
        assert np.ptp(tips[:,1])>.077 and np.abs(tips[:,0]).max()<.029, (name,"missed glass")
        assert np.abs(tips[:,2]+.009).max()<.004, (name,"finger off screen")
        assert staging.sweep(beat)[0] == 1
    assert when("moment.last")+5 <= when("line.stop.start")
    assert when("line.mantel.start") < when("moment.rewind") < when("line.mantel.end")

    for f in [0, *(when("cue."+name+".peak") for name in ("share","read","show","raised","back","lower"))]:
        thumb = tip(f,"R",1)
        finger = tip(f,"R",2)
        assert -.030<thumb[2]<-.005 and .005<finger[2]<.024, ("loose grip", f)
        assert abs(thumb[0])<.038 and abs(finger[0])<.038, ("off the edge", f)
    assert play.cut[-1]["visible"] == ["G"] and play.cut[-1]["id"] == "correction"
    assert when("line.oak.end") < when("shot.correction.start") < when("line.crop.start")
    assert play.N - when("line.crop.end") in range(12,26)
