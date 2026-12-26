"""Episode checks for Above and Beyond."""
from characters import don

CAST = {"D": don}
PRINCIPAL = {"warning":"G","point":"D"}
HIDDEN = {"skyline":"Tracking up behind the coupe", "exit":"Looking at their backs as they stand",
          "tally":"Two level plates in Marv's hands", "dishes":"The pass from hand to hand",
          "heels":"Close on the gold shoes and bare feet before her wave"}
UNAUDITED = {"C":"Bare feet and dress hand built. Checked against the floor in this episode."}

# The car, dance break and wordless nod are louder. Measure each line against its own backing.
MIN_SEPARATION_DB = 5


def check_stems(events, stems):
    import numpy as np
    from directions import require
    bed = stems["music"] + stems["atmosphere"] + stems["foley"]
    for event in events:
        window = slice(event["startSample"],event["endSample"])
        gap = 20*np.log10(stems["dialogue"][window].std()/bed[window].std())
        require(gap > 9.5, event["id"], f"Dialogue just {gap:.1f} dB clear")

def check(play):
    """Check the handoff, all the dance contacts and the host's two signals."""
    import numpy as np
    import business
    import look
    from ensemble import hands
    from directions import require, when
    from blocking import brace

    def xy(f, point):
        x, y, _, w = look.view(*play.lenses[f], 9/16)[0] @ np.r_[point, 1.]
        return np.array([360*(1+x/w),640*(1-y/w)])

    def finger(p, n):
        tip = hands.rig.tip(p["R"], p["P"], f"finger{n}-3.L")
        return hands.drawn(p, "L", tip)

    # The gesture must read in silhouette, including once his nod has settled.
    for f in (when("shot.point.start+13"),play.N-2):
        p = play.pose("D", f)
        thumb, index = (xy(f, finger(p, n)) for n in (1,2))
        head = xy(f, p["H"])
        if f == play.N-2:
            require(thumb[1]+65 < index[1] and head[0]+200 < thumb[0] < 683, f, "show the raised thumb")
        else:
            require(head[0]+140 < index[0] < 705, f, "show the whole pointing arm")

    # The same two objects throughout, from the reveal to the invitation.
    crew = business.crew()
    for f in range(when("shot.alone.start"),when("shot.profile.start")):
        positions = []
        for name, down in (("near","second"), ("far","first")):
            centre, R = crew.prop(name,f)
            positions.append(centre)
            require(abs(R[1,1]-1)<1.e-6, f, "keep the dishes level")
            if f >= when("moment."+down):
                require(abs(centre[1]-.98)<.001, f, "china must rest on the tablecloth")
            if when("moment.grip") <= f <= when("moment."+down):
                p = play.pose("G", f)
                side = "R" if name == "near" else "L"
                x, y, z = hands.grip(p, side, (2,3,4)) - centre
                require(np.hypot(x,z)<.065 and -.006 < y <= 0, f, "support the base of " + name)
                require(hands.hand_axes(p, side)[1][1]>.95, f, "keep the palm up")
            if f in (when("moment.grip+1"),when("moment.grip+3")):
                for k in "MG":
                    side = "L" if (name=="near") == (k=="M") else "R"
                    wrist = play.pose(k,f)["P"]["wrist."+side]
                    require(np.linalg.norm(wrist-centre)<.29, f, "both people must reach the same plate")
        require(np.linalg.norm(positions[0]-positions[1])>.24, f, "leave the rims clear")
    p = play.pose("G",when("shot.open.end-7"))
    require(hands.hand_axes(p,"R")[1][1]>.88, "open", "offer the bare palm")

    # Claire is barefoot. The shoes are in her hand.
    for f in range(when("shot.heels.start"),when("shot.wave.end")):
        p = play.pose("C",f)
        for side in "LR":
            sole = p["P"]["foot."+side]+p["R"]["foot."+side]@[0,-.092,.045]
            require(abs(sole[1])<.001, f, "bare heel above the parquet")
        require(hands.grip(p,"L")[1]>.8, f, "carry the slingbacks")

    require(play.events[-1]["id"]=="rhyme" and play.shots[-1]["id"]=="proud",
            "ending", "Marv has the last word and the host the last shot")
    for k in "MG":
        planted = {}
        height = []
        for f in range(when("shot.profile.start"),when("shot.proud.start")):
            p = play.pose(k,f)
            height.append(p["P"]["root"][1])
            for side in "LR":
                foot = p["P"]["foot."+side]
                require(np.linalg.norm(foot-planted.setdefault(side,foot))<.001, f, k+" slid a foot")
                error = np.linalg.norm(p["P"]["wrist."+side]-brace(p,side)["wrist"])
                require(error<.003, f, k+" missed a knee")
                if f>=when("line.rhyme.start"):
                    require(xy(f, p["P"]["lowerleg01."+side])[1]>455, f, "rhyme on top of knee")
        require(np.ptp(height)>.16, k, "keep a full bounce")
