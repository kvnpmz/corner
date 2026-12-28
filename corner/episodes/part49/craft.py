"""The one man in the church who wants an advance."""
from characters import senator

CAST={"S":senator}

from directions import when
from pink_coupe.cabin import FLOOR
import numpy as np

HIDDEN={
    "curb":"Wide view from the opposite side of the coupe as the church comes into view.",
    "alight":"The driver's shoulder passes the open car door in profile.",
    "portal":"Marv has his back to us and disappears behind the church door.",
    "gone":"The senator turns away from the booth and walks completely out of frame.",
    "return":"The driver bends down out of view into the coupe."
}

def floor(k,f,xyz):
    return FLOOR if k=="M" and (f<when("shot.alight.start") or f>=when("shot.away.start")) else 0.

def check(play):
    """The listener's whole double take, a clean exit and an uninterrupted last word."""
    t=when("moment.bulk")
    y=when("moment.yet")
    def senator(f,column):
        return play.curves["S"][f,play.columns.index(column)]
    assert all(play.cut[f]["id"]=="bargain" for f in range(t-36,t+34))
    assert senator(t,"y")>senator(t-36,"y")+.22
    assert abs(senator(t+21,"y")-.554)<.012
    assert senator(t+35,"bx")>20
    assert play.cut[y-5]["camera"]==play.cut[t]["camera"]
    assert senator(y,"y")<.57 and senator(y+20,"y")>.91
    assert senator(when("shot.gone.end-1"),"x")>1.01
    assert when("line.prayer.end")+14==when("line.church.start")
    assert all(play.cut[f]["id"]=="sentence" for f in range(when("word.prayer.half"),when("line.church.end")+6))
    captions={e["id"]:e["text"] for e in play.events}
    assert captions["hours"]=="It's been 2 hours since my last goon."
    assert captions["forty"]==captions["echo"]=="40."
    assert captions["hail"]=="You owe me 40 prayers. 1 per goon."
    assert captions["prayer"].endswith("at half past 1.")
    assert play.events[-1]["text"]=="Make it 100 prayers. And get out of my church."
    assert {e["speaker"] for e in play.events}=={"M","G"}
    assert all(s["visible"]==["M"] for s in play.shots if s["set"]=="street")

def check_stems(events,stems):
    music=stems["music"]
    a=when("moment.latch")*1600
    b=when("shot.return.start")*1600
    assert not music[a:b].any()
    assert np.std(music[:a])>.03 and np.std(music[b:])>.03


# Part 44's two-scale test. In the long shots the two full size 80px
# eye boxes overlap. Check contrast on the encode and resolve the two
# eyes separately from the same camera position in the same light.
WIDE={"bargain":"S","away":"M"}

def check_eyes(key,opened):
    assert len(opened)>=6, (key,len(opened))
    red,blue,contrast,left,right=np.median(opened,axis=0)
    if key in WIDE:
        assert contrast>20 and np.percentile(opened[:,2],10)>16,(key,contrast)
    else:
        assert red>2 and min(left,right)>15,(key,red,left,right)


def review(play,movie,reports):
    import screening,staging,paint
    from ensemble import men
    from PIL import Image
    for k in "MG":
        assert np.array_equal(men.PLAIN["eye"+k],np.asarray(paint.eyes(k).convert("RGB")))
    assert np.array_equal(men.PLAIN["eyeS"],np.asarray(paint.eyes("D").convert("RGB")))
    for key,actor in WIDE.items():
        rows=reports["eyes"]["measurements"][key]
        samples=[r[0] for r in rows if r[1]<.15]
        zoom=[]
        for i in np.linspace(0,len(samples)-1,9,dtype=int):
            f=samples[i]
            eye=play.lenses[f][0]
            face=screening.landmarks(actor,f,play.pose(actor,f))
            left,right=screening.sockets(play.lenses[f],face)
            if abs(left[0]-right[0])>=80:
                zoom.append(next(r for r in rows if r[0]==f))
                continue
            aim=face["centre"]
            angle=float(np.rad2deg(2*np.arctan(.213/np.linalg.norm(eye-aim))))
            lens=(eye,aim,angle)
            detail=Image.fromarray(staging.draw(f,play.prepare(f),lens=lens))
            zoom.append([f,*screening.eyes(detail,lens,face)[1]])
        # The standard bilateral colour test, now on non-overlapping sockets.
        screening.eye_stats({key:zoom},object())

def crossings(f,people):
    if when("shot.portal.start")<=f<when("shot.portal.end"):
        import blocking, street
        from model import Mesh
        door=Mesh()
        street.door(door,blocking.portal(f))
        yield "Marv", people["M"][1], "oak door", door
    elif (when("shot.alight.start")<=f<when("shot.alight.end")
          or when("shot.return.start")<=f<when("shot.return.end")):
        import blocking, pink_coupe as coupe
        # Include the moving door's inner trim as well as the exterior.
        omit=[k for k,v in coupe.RIG["parts"].items()
              if v["file"]!="exterior" and v["joint"]!="door_L"]
        shell=coupe.make(coupe.Controls(door_left=blocking.door(f)),glass=False,omit=omit)
        yield "Marv", people["M"][1], "coupe and open door", shell
