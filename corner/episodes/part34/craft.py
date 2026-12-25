"""Evidence for the three decisions that carry the story."""
PRINCIPAL={"write":"G"}
HIDDEN={"folder":"He grabs the file instead of grooming.",
        "closed":"The empty pad and closed file frame the dead machine.",
        "baseline":"The first answer lights the check over the cuff.",
        "false":"The machine contradicts the compliment.",
        "again":"The second lie is unsolicited.",
        "verified":"The check confirms Marv knows the spy.",
        "disconnect":"Only hands, cuff and dial. The lights must die before the answer."}


def check(play):
    import numpy as np
    from directions import when
    import staging
    from ensemble import hands
    assert when("moment.free")+10<=when("line.kind.start")
    for key in ("fact","like","bargain","yes","seen"):
        t=when("line."+key+".end")+3
        assert not any(e["start"]<=t<e["end"] for e in play.events)
    for frame in [when("line.fact.start"),when("line.favor.end"),when("moment.free")-3]:
        p=play.pose("M",frame)
        assert np.linalg.norm(p["P"]["wrist.R"]-staging.wrist(frame))<.014, ("cuff",frame)
    assert when("shot.closed.end")<when("line.enough.start")
    assert when("shot.closed.start")-when("line.oath.end")>=22
    for frame in [when("line.oath.start")+4,when("line.oath.end")-3]:
        p=play.pose("M",frame)
        assert p["P"]["wrist.R"][1]>1.12 and hands.hand_axes(p,"R")[0][1]>.85
        assert np.linalg.norm(staging.cuff(frame)-p["P"]["wrist.R"])>.34
    print("PASS cuff to oath, relay timing and separation")
