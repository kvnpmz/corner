"""Cues whose success depends on a particular frame or person."""
from ensemble import men, women

men.SEED["D"] = 4808
CAST = {"D": women}
PRINCIPAL = {"partners":"M","instructions":"G","count":"M","answer":"G","escaped":"G"}
MATCH = [144,171,287,411,494,644,774,1204,1608,1624,1640,1673]
POSES = {"D":[98,410,769,1608,1624,1640],"G":[144,1624,1640,1657],"M":[640,1640]}


def check(play):
    """The box moves once, without a cut. Check its path and the two looks."""
    import business
    import numpy as np
    from directions import when
    from screening import sightline, landmarks
    a,b=when("cue.slide.peak")-29,when("cue.slide.peak")
    box=np.array([business.places(play,f)["box"] for f in range(a,b+1)])
    if not (np.allclose(box[:,1:],[.710,.684]) and np.all(np.diff(box[:,0])>0)
            and box[0,0]<-.23 and box[-1,0]>.23):
        raise ValueError("The box must cross the table from Marv to Gus")
    if not all(play.cut[f]["id"]=="answer" for f in range(a,b+1)):
        raise ValueError("Keep the slide together")
    if when("line.doctor.start")<=b:
        raise ValueError("Wait until the tissues have come to rest")
    for f in (a+3,a+15,b-2):
        head=landmarks("G",f,play.pose("G",f))
        if sightline(head,box[f-a]+[0,.186,0])>14:
            raise ValueError(f"Gus loses the box at frame {f}")
