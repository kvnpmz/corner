"""First the room, then the engine. One glass calls the table back to order."""
import numpy as np
from footsteps import shoe
import sound
from directions import when

GAIN=.9

def levels(e):
    private=e["id"] in ("both","filthy","danger","sick","invent","good","true","cleanup")
    pan={"M":-.055,"G":.055,"B":0.}
    return dict(db=-20 if private else -18,pan=pan[e["speaker"]])

def reflection(s,e,x):
    s.add("atmosphere",sound.filt(x,[200,3700]),line=e["id"],offset=1575,db=-41,pan=.15 if e["speaker"]=="M" else -.15)

def design(s):
    rng=np.random.default_rng(54)
    s.fx("room",db=-49)
    for f in [54,384,824,1038,1460]:
        s.fx("traffic",f,seconds=3.7,db=-47)
    def clink(f,hz,db,d=.062,pan=.08):
        t=sound.clock(d*5.15)
        y=np.sin(t*6.283*hz)+.36*np.sin(t*6.283*2.67*hz)+.27*np.sin(t*6.283*1.017*hz)
        y+=.92*sound.air(rng,len(t),650,6400)*np.exp(-t*230)
        s.add("foley",y*np.exp(-t/d),frame=f,db=db,pan=pan,fade=.001)
    # Movement on the cloth follows the white case all the way to Marv.
    ping=when("moment.ping")
    lift=when("shot.send.start")
    free=when("shot.free.start")
    for ref in ("cue.turnone.peak","cue.turntwo.peak","cue.spool.peak","cue.returnfork.peak"):
        clink(when(ref),1350+rng.uniform(0,320),-47)
    clink(ping,1154,-34,.19,-.16)
    clink(lift-3,1358,-38,.095)
    for f in [when("cue.downlow.peak-19"),when("line.danger.start"),ping+3,lift-24,lift+10,
              lift+103,lift+120,free+7,free+23,free+45,free+67,1301,1360,1375,1395,1407,1436,1498,1580]:
        s.fx("cloth",f,db=-39,seconds=.41)
    for f,db in [(lift+12,-39),(lift+35,-35),(lift+79,-36),(when("cue.pressure.peak"),-37),(free+35,-36)]:
        s.fx("knock",f,db=db)
    s.fx("cloth",lift+36,db=-34,seconds=1.34)
    s.fx("paper",lift+38,db=-41,seconds=1.29)
    s.fx("cloth",when("cue.scroll1.peak"),db=-37,seconds=.16)
    for f in range(when("shot.receive.start+2"),1305,14):
        s.add("foley",shoe(rng,"B",frequency=163),frame=f,db=-36-(1305-f)*.075,pan=.23)
    for f in (1323,1343):
        t=sound.clock(.129)
        kiss=np.sin(6.283*(750-4400*t)*t)*np.exp(-49*t)+.42*sound.air(rng,len(t),940,3300)*np.exp(-32*t)
        s.add("foley",kiss,frame=f,db=-32,fade=.004)
    s.fx("latch",1518,db=-28)
    s.fx("paper",1519,db=-38,seconds=.36)
    clink(1527,350,-28,.062)
    s.fx("traffic",1542,db=-36,seconds=1.15)
    s.fx("door",1568,db=-26,pan=.19)
    s.engine(1594,key=1579,leave=1736,db=-35,heard="muffled",then=[(1736,"full",-27,7)])
    # The same two short rubs on leather and on the metal button.
    for f,g,l in [(1612,-30,.49),(1629,-30,.36),(1704,-30,.26),(1715,-32,.26)]:
        s.fx("cloth",f,seed=337,db=g,seconds=l,pan=.09)
        s.fx("paper",f,seed=166,db=g-11,seconds=l)
    s.fx("click",1680,db=-28)
    s.radio("audio/music/skyline_car.mp3",1680,start=19.26,db=-25,then=[(1736,"muffled",-28,9)])
