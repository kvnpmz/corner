"""Checks unique to this lane and this piece of evidence."""
HIDDEN = {
    "sketchbook": "Insert over Gus's hands. Open on WANTED.",
    "lane": "From behind to see the position of both men relative to the line.",
    "smile": "Only the portrait, to find the gap.",
    "repeat": "Follow the line to the target over the shoulder.",
    "terms": "Read the offer in Gus's hands.",
    "squeeze": "Behind the shooter for the third report.",
    "rest": "The set down on the pad.",
    "payment": "Marv's view of the price on the sheet.",
}
PRINCIPAL = {"crime":"G","faith":"M"}


def check(play):
    import numpy as np
    from directions import require, when
    from ensemble.perform import heads
    import marv_pistol
    import blocking as b

    first, second, miss = b.reports()
    require(first < when("line.sketch.start") < second < when("line.reward.start")
            < when("line.treat.start") < when("word.call.i") < when("word.friday.friday")
            < miss < when("line.dinner.start") < when("line.found.start")
            < when("line.bill.start") < when("line.wake.start"), "story", "Keep cause and payoff in order.")
    for actor in "MG":
        rows = play.curves[actor]
        require(max(rows[:,play.columns.index("x")]) < b.LINE and max(heads(rows)[0][:,0]) < b.LINE,
                actor, "Stay behind the firing line.")
    for f, (eye, _, _) in enumerate(play.lenses):
        center, r = b.poster(f)
        reach = np.abs(r[0,:2]) @ [.153,.211]
        require(center[0]+reach < b.LINE, "paper", f"Keep the poster behind the stripe at {f}.")
        gun, R = b.prop("sidearm", f)
        muzzle = gun+R@marv_pistol.MUZZLE
        ray = R[:,0]
        require(ray[0]>.96 and (eye-muzzle)@ray < .85*np.linalg.norm(eye-muzzle),
                "range", f"Check direction relative to lane and camera at {f}.")
        if f>=miss+35:
            require(np.allclose(gun,b.BENCH), "bench", "Leave the pistol on the pad.")
    for shot in b.reports():
        point = b.landing(shot)
        radius = np.linalg.norm(point-b.BULL)
        require(radius<.01 if shot!=miss else .84<radius<1.2 and point[2]>.8,
                "target", f"Check position of impact at {shot}.")
        require(play.lenses[shot][0][0]<0, "camera", "Film from behind the shooter.")
        p = play.pose("M",shot)
        gun,R = b.prop("sidearm",shot)
        for side,offset in [("L",[-.163,.055,-.03]),("R",[-.168,-.042,.078])]:
            require(np.linalg.norm(p["P"]["wrist."+side]-gun-R@offset)<.006,
                    "grip", f"Keep both hands on the prop at frame {shot}.")


def check_stems(events,stems):
    import numpy as np
    import blocking as b
    from directions import require
    from sound import spf

    for hit in b.reports():
        start = hit*spf
        require(np.max(np.abs(stems["foley"][start:start+spf]))>.24,
                "sync", "Keep each report on its flash.")
    miss = b.reports()[-1]
    beat = slice((miss+20)*spf,(miss+34)*spf)
    require(stems["music"][beat].std()>.005 and all(not stems[x][beat].any()
            for x in ["dialogue","atmosphere","foley"]), "radio", "Leave the radio alone after the miss.")
    require(stems["music"][-48000:].std()>.004, "ending", "Check the radio under the last line.")
