"""Checks for this film's inserts and performances."""
from pink_coupe.cabin import FLOOR as FOOTWELL

HIDDEN = {"lock":"Marv's hand on the key", "light":"Marv's hand on the knob",
          "offer":"Linda's message in Marv's hand", "timeout":"The lock screen clock",
          "miss":"Only the radio clock"}
PRINCIPAL = {"party":"G","window":"M","sixty":"M"}


def floor(k, f, xyz):
    from directions import when
    return FOOTWELL if k=="M" and f>=when("moment.radio") else 0.


def repair(key, name, raw):
    """Gus gives three instructions. Retain a short rest after each of the first two."""
    import sound
    assert (key, name) == ("go", "shortbeats")
    return sound.shorten(sound.shorten(raw, 61, 83), 23, 39)


def check(play):
    """Check the bet, the two reveals and the grips that carry the story."""
    import numpy as np
    from ensemble import hands
    from directions import when
    from pink_coupe.cabin import HUB, RADIUS
    import blocking as b

    events = {event["id"]:event for event in play.events}
    assert [events[key]["text"] for key in ("six", "five", "latestsix")] == ["12:06.", "12:05.", "12:06."]
    assert events["grand"]["text"] == "12 grand."
    for key, amount in (("pants", "$800"), ("off", "$1000"), ("nothing", "$6000")):
        assert amount in events[key]["text"]
    assert events["go"]["text"] == "Okay. Go. You've got 60 seconds."
    assert events["go"]["delivery"] == "Okay! Go. You've got sixty seconds!"
    assert play.events[-1]["text"] == "7 whole minutes without lotion. That's devotion."
    assert play.events[-1]["delivery"] == "Seven whole minutes without lotion! That's devotion!"
    on,buzz,six,pivot,seven,lift,close = [when("moment."+key) for key in
                                        ("on","buzz","six","pivot","seven","lift","close")]
    assert on < events["pool"]["start"] < events["six"]["start"] < events["five"]["start"]
    assert events["deal"]["end"] < buzz < six < events["mine"]["start"]
    assert pivot < events["go"]["start"] < events["work"]["end"] < seven
    assert seven < lift < events["devotion"]["start"] < events["devotion"]["end"] < close
    assert play.N-close >= 30
    for shot, frame, display in [("light",on-1,0), ("light",on,4), ("offer",buzz+10,5),
                                  ("timeout",six-1,5), ("timeout",six,6),
                                  ("miss",seven-1,6), ("miss",seven,7)]:
        assert (play.cut[frame]["id"],b.minute(frame)) == (shot, display)
    assert all(b.pane(f)==0 for f in range(events["secret"]["start"],close+1))
    assert all(b.pane(f)<b.pane(f+1) for f in range(close,close+29))
    assert b.pane(play.N-1)==1

    for f in range(0,21):
        grip = hands.grip(play.pose("M",f),"R")
        assert np.linalg.norm(grip-b.key(f)[0])<.001, ("key",f)
    for f in range(on,on+8):
        assert np.linalg.norm(hands.grip(play.pose("M",f),"R")-b.KNOB)<.001, ("radio",f)
    for f in (buzz+17,when("shot.choose.start"),six):
        p = play.pose("M",f)
        center,rot = b.phone(f)
        def tip(i):
            return hands.drawn(p,"L",hands.rig.tip(p["R"],p["P"],f"finger{i}-3.L"))
        # Thumb on the screen side, index on the back. No tap before the time flips.
        thumb,index = ((tip(i)-center)@rot for i in (1,2))
        assert abs(thumb[0]) < .037 and -.025 < thumb[2] < -.006
        assert abs(index[0]) < .037 and .004 < index[2] < .02
    for f in range(pivot+2,when("shot.miss.start"),12):
        marv,gus = (play.pose(k,f) for k in "MG")
        assert gus["C"][0,2] > .6, ("Gus faces the car",f)
        for side in "LR":
            r = np.linalg.norm(hands.grip(marv,side)-HUB)
            assert abs(r-RADIUS)<.04, ("wheel",side,f,r)
    for f in range(lift,play.N,3):
        p = play.pose("M",f)
        at,rot = b.trophy(f)
        wrist = (p["P"]["wrist.L"]-at)@rot
        assert np.linalg.norm(wrist-[.074,-.073,-.028]) < .002, ("bottle",f,wrist)
        assert np.dot(play.lenses[f][0]-at,rot[:,2])>.65
        if f>=lift+17:
            assert np.allclose(at,b.trophy(play.N-1)[0])


def check_stems(events, stems):
    """No radio before the switch. Keep it playing through the awkward pause."""
    import numpy as np
    from directions import when
    import sound

    music = stems["music"]
    assert not np.any(music[:when("moment.on")*sound.spf])
    for at in ("line.work.end","moment.seven","moment.close"):
        i = when(at)*sound.spf
        assert np.max(np.abs(music[i:i+sound.spf*12])) > .003
