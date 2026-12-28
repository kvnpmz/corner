"""First the room, then the engine. One glass calls the table back to order."""
import numpy as np
from footsteps import shoe
import sound

GAIN=.9

def levels(e):
    private=e["id"] in ("fed","which","clean","who","spotless","purpose","weather","sick","invent","credit","years","please")
    return dict(db=-19 if private else -18,pan=-.055 if e["speaker"]=="M" else .055)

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
    for f in (77,171,202,224,343,365,431,591,617):
        clink(f,1350+rng.uniform(0,320),-43)
    clink(562,1154,-32,.19,-.16)
    clink(688,1358,-38,.095)
    for f in [175,383,565,679,713,806,823,1077,1093,1115,1137,1301,1360,1375,1395,1407,1436,1498,1580]:
        s.fx("cloth",f,db=-39,seconds=.41)
    for f,db in [(715,-39),(738,-35),(771,-37),(782,-36),(1135,-36)]:
        s.fx("knock",f,db=db)
    s.fx("cloth",739,db=-34,seconds=1.34)
    s.fx("paper",741,db=-41,seconds=1.29)
    for f in [999,1038]:
        s.fx("cloth",f,db=-37,seconds=.16)
    for f in range(1154,1301,15):
        s.add("foley",shoe(rng,"B",frequency=163),frame=f,db=-44+(f-1154)*.053,pan=.23)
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
    for f,g,l in [(1612,-28,.49),(1629,-30,.36),(1704,-28,.26),(1715,-29,.26)]:
        s.fx("cloth",f,seed=337,db=g,seconds=l,pan=.09)
        s.fx("paper",f,seed=166,db=g-11,seconds=l)
    s.fx("click",1680,db=-25)
    s.radio("audio/music/skyline_car.mp3",1680,start=19.26,db=-24,then=[(1736,"muffled",-28,9)])
