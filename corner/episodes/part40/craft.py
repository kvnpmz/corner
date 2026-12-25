"""Part 40 tests and edits."""
from pink_coupe.cabin import FLOOR
import marv_pistol

HIDDEN = {
    "pink":"Exterior establishing the unmarked coupe. Marv is a tiny figure behind the windshield.",
    "seal":"Reading over Gus's hand, down into the certificate.",
    "pad":"First insert on Gus's elbow.",
    "lift":"Return to the same elbow and the seat between them.",
    "hand":"The driver's left hand in profile outside the window.",
}


def inputs():
    return [*marv_pistol.inputs(), "library/cast/DejaVuSerif-Bold.ttf", "audio/music/neon_drive.wav"]


def repair(key, name, raw):
    # Javert's full reading, split in silence between single-handedly and disabled.
    assert name in ("breath","finish") and key in ("single","disabled")
    cut = 112320
    assert abs(raw[cut-1200:cut+1200]).max() < .001
    return raw[:cut] if key == "single" else raw[cut:]


def check(play):
    """Support, suspension and the hand insert, measured on posed bones."""
    import numpy as np
    from business import GRIPS
    from ensemble import hands
    from directions import when
    import riders
    import pistol_aim

    def at(shot):
        return when(f"shot.{shot}.start")

    assert np.allclose(play.lenses[at("lift")][0], play.lenses[at("pad")][0])
    for f in [at("pad"), at("lift"), *range(at("words"), play.N, 12), play.N-1]:
        p = play.pose("G",f)
        origin, rotation = riders.folder(f)
        corner = origin + rotation @ [-.106,-.068,0]
        assert np.linalg.norm(hands.grip(p,"R")-corner)<.002, f"citation lost at {f}"
        elbow = p["P"]["lowerarm01.L"]
        if f < at("words"):
            assert np.linalg.norm(elbow-[-.058,.657,-.142])<.006, f"unplanted elbow at {f}"
        else:
            assert elbow[1]>.765, f"elbow back on pad at {f}"

    for f in range(at("empty"),at("dawns")):
        assert play.cut[f]["visible"] == (["M"] if at("hand")<=f<at("flat") else [])
    for f in range(at("hand"),at("flat")):
        p = play.pose("M", f)
        origin, rotation = riders.pistol(f)
        grip = origin + rotation @ GRIPS["pistol"]["wrist"]
        assert np.linalg.norm(p["P"]["wrist.L"]-grip) < .002, f"lost pistol at {f}"
    report = when("moment.report")
    origin, rotation = riders.pistol(report)
    muzzle = origin + rotation @ marv_pistol.MUZZLE
    axis = rotation[:,0]
    assert muzzle[0]>1. and axis[1]<0. and axis[0]>.8
    assert pistol_aim.ray_gap(muzzle,axis,riders.TARGET)<.001
    assert at("flat") < report+21 < at("tip") < when("moment.impact") < at("dawns")


def check_stems(events, stems):
    """No radio outside the two memories. No report outside the muzzle flash."""
    import numpy as np
    from directions import when
    import sound
    song=stems["music"]
    outside=np.ones(len(song),bool)
    for start,stop in [("pink","relief"),("empty","dawns")]:
        a,b=(when("shot."+key+".start")*sound.spf for key in (start,stop))
        assert song[a:b].std()>.01
        outside[a:b]=False
    assert not song[outside].any()
    assert abs(np.argmax(abs(stems["foley"]).max(axis=1))//sound.spf-when("moment.report"))<=1


def crossings(f,people):
    """Clearance uses the fully dressed meshes, which are available here at render time."""
    from model import Mesh
    from directions import when
    import citation
    import riders
    import pistol_aim
    if when("shot.hand.start") <= f < when("shot.hand.end"):
        at,turn = riders.pistol(f)
        if f == when("moment.report"):
            assert pistol_aim.separation(at+turn@marv_pistol.MUZZLE,turn[:,0],people["M"][1]) > .08
        gun=Mesh()
        with gun.at(at,turn):
            marv_pistol.draw(gun,0,marv_pistol.PROP)
        yield "Marv", people["M"][1], "left pistol grip", gun, .008
    if "G" in people and (when("shot.pad.start")<=f<when("shot.pad.end") or f>=when("shot.lift.start")):
        console=Mesh()
        citation.console(console)
        yield "Gus",people["G"][1],"armrest",console,.007
