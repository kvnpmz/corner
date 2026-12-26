"""Present testimony and past performance have independent mouths."""
from characters import mother, thursday

CAST = {"P": mother, "D": thursday}

def repair(key, name, raw):
    """Keep six frames of air after the name and again after the stakes."""
    import sound
    assert (key, name) == ("treason", "breaths")
    return sound.shorten(sound.shorten(raw, 128, 146), 25, 70)

HIDDEN = {"off":"Macro view of the switch and the pad of Gus's forefinger.",
          "on":"The same hand deliberately switches the tape back on."}
PRINCIPAL = {"sisters":"D"}


def check(play):
    """The statement, the two switch presses and the four beats of each entrance."""
    import numpy as np
    from ensemble import hands
    from directions import when
    from characters import thursday
    import interview

    def skin(p, side):
        rig = hands.rig
        q, _ = rig.skin(p["R"], p["P"], rig.hands[side+"xyz"], rig.hands[side+"weight"],
                        matrices=rig.matrices(p["R"], p["P"]))
        q = hands.drawn(p, side, q)
        if p.get("touch"):
            p["touch"](side, q)
        return q

    final = play.events[-1]
    assert final["speaker"] == "G" and final["text"] == (
        "For the record, at eight fifteen Thursday evening, I personally pulled a rabbit out of Agent Marv.")
    off, on = when("moment.off"), when("moment.on")
    assert off < play.events[0]["start"] < when("word.when.eight") < when("word.volunteer.volunteer")
    assert when("line.rhyme.end") <= when("cue.choose.peak") < on-17 < on < final["start"]
    for t in (off, on):
        assert interview.live(t-1) != interview.live(t)
        for f in range(t-3,t+3):
            q = skin(play.pose("G",f), "L") - interview.button(f)
            pad = q[q[:,1].argmin()]
            assert abs(pad[1]) < .001 and np.linalg.norm(pad[[0,2]]) < .017, (f, pad)

    assert when("word.discovery.magic") < when("shot.tank.start")
    # Leave the old man's shot before Gus starts to name a second disguise.
    assert when("word.volunteer.old") < when("word.volunteer.tank") < when("shot.tank.end")
    assert when("shot.tank.end") <= when("line.sailor.start") < when("shot.navy.start")
    assert when("shot.navy.start") < when("line.me.start") < when("shot.navy.end")
    for shot in play.shots:
        if shot["set"] == "hotel":
            assert "D" in shot["visible"] and shot["duration"] == 72
            assert shot["camera"] == "steps"
            assert ("P" in shot["visible"]) == (shot["id"] == "sisters")
            height = [play.pose("D",shot["start"]+d)["H"][1] for d in (9,36)]
            assert height[1] > height[0]+.28, (shot["id"], height)
    assert when("shot.sisters.end")+24 < when("line.why.start")
    for f in range(when("shot.tank.start"),when("shot.tank.end")):
        p = play.pose("D",f)
        for side in "LR":
            q = (skin(p,side)-thursday.cylinder(p)) @ p["C"]
            radius = np.linalg.norm(q[:,[0,2]],axis=1)
            near = radius[(q[:,1] >= .015) & (q[:,1] < .268)]
            assert near.min() >= .072 and np.sum(near < .076) >= 4, (side, f, near.min())
    print("PASS decision before latch, both fingertip contacts, three arrivals, two-handed cylinder grip")


def check_stems(events, stems):
    """Same radio downbeat each night. No song in the interview and no loose clicks."""
    import numpy as np
    from directions import when
    import sound

    music = stems["music"]
    room = np.ones(len(music),dtype=bool)
    nights = []
    for name in ("tank", "navy", "sisters"):
        a,b = [sound.spf*when(f"shot.{name}.{edge}") for edge in ("start","end")]
        room[a:b] = False
        assert b-a == sound.spf*72 and music[a:b].std() > .02
        nights.append(music[a:b])
    assert not music[room].any()
    assert all(np.array_equal(take, nights[0]) for take in nights[1:])
    for edge in ("off","on"):
        f = when("moment."+edge)
        click = stems["foley"][(f-2)*sound.spf:(f+4)*sound.spf]
        assert np.argmax(abs(click).max(axis=1))//sound.spf == 2
