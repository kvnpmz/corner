"""The call stays narrow until the creak. Only the correction comes back on speaker."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.signal import bilinear, lfilter
import sound
from directions import when
GAIN=.5
T=2*np.pi
DOOR={"third","hang","visitor","busy","man","paris","rome","home"}

def phone(x):
    y=sound.filt(x,[408,3650])
    return sound.norm(y+.57*sound.filt(y,[1440,3270]),-15)

def door(x):
    # A shallow shelf leaves Marv's chest and the articulation of words intact.
    corner=T*4500
    b,a=bilinear([.76,corner],[1,corner],fs=sound.rate)
    return lfilter(b,a,x)

def process(e,x):
    y=sound.speech(x)
    if e["speaker"]=="M":
        if e["id"] in DOOR:
            y=door(y)
        else:
            y=phone(y)
            if e["id"]=="water":
                # Keep the t release. Soften the long high-frequency tail that reads as a plural.
                y*=np.interp(np.arange(len(y))/48000,[.833,.848,.877],[1.,.21,.035])
    elif e["id"] not in ("fern","terms","safe","under"):
        air=sound.filt(y,[2350,7400])
        # Spoken close and low. Keep the air in his consonants.
        y=.87*y+.76*air
    limit=4.85*y.std()
    peak=maximum_filter1d(abs(y),size=497)
    return y*gaussian_filter1d(np.minimum(1.,limit/np.maximum(peak,.00001)),63)

def levels(e):
    return dict(db=-18.3 if e["id"] in ("lisbon","there","gun","twice","where","room") else -17.5,
                pan=.075 if e["speaker"]=="M" else -.055,fade=.0018)

def reflection(s,e,x):
    if e["id"] in DOOR:
        # Let the onset and tail come through on the phone. Tuck it under the
        # correction itself and let it finish in the gap before Gus reacts.
        if e["id"]=="third":
            delay=.26
            t=delay+np.arange(len(x))/sound.rate
            call=sound.norm(phone(x),-31.5)*np.interp(t,[.33,.48,1.025,1.215],[.8,.32,.32,1.])
            s.add("atmosphere",call,line="third",offset=round(delay*sound.rate),
                  pan=-.29,db=20*np.log10(np.sqrt(np.mean(call**2))),fade=.004)
        return
    wall=sound.filt(x,[155,2810])
    for offset,pan,db in [(1033,.36,-36),(1931,-.26,-40),(3200,.16,-45)]:
        s.add("atmosphere",wall,line=e["id"],offset=offset,pan=pan,db=db-5,fade=.004)

def design(s):
    import footsteps
    import blocking as b
    rng=np.random.default_rng(5686)
    def place(tone,f,level,pan=0,fade=.002):
        s.add("foley",tone,frame=f,db=level,pan=pan,fade=fade)
    def wood(f,duration,hz,db):
        t=sound.clock(duration)
        slip=1+.057*np.sin(t*138)+.022*np.sin(t*469)
        a=T*np.cumsum((hz*(1+.34*np.sin(7*t)+.24*t))*slip)/48000
        texture=sound.air(rng,len(t),380,1720)
        y=(np.sin(a)+.48*np.sin(2.02*a)+.28*np.cos(3.287*a)+.23*texture)
        y*=np.sin(t/duration*np.pi)**.78*(.77+.23*np.cos(117*t))
        place(y,f,db,-.04)
    def tin(f,db,hz):
        t=sound.clock(.285)
        x=sum(r*np.sin(T*hz*m*t)*np.exp(-slope*t) for r,m,slope in
              [(1,1,44),(.46,2.47,14),(.19,4.06,16),(.24,6.93,35)])
        place(x+.53*sound.air(rng,len(t),687,3301)*np.exp(-143*t),f,db,.17,.0011)
    def slosh(f,length,db,pour=False):
        t=sound.clock(length)
        y=.61*sound.air(rng,len(t),370,2250)+.26*sound.air(rng,len(t),3400,7770)
        for i in range(72 if pour else 13):
            start=rng.uniform(0,length)
            dt=np.maximum(0,t-start)
            freq=rng.uniform(650,2400)
            y+=1.5*np.sin(T*(freq*dt+3227*dt**2))*np.exp(-86*dt)
        place(y*np.sin(np.pi*t/length)**1.37,f,db,.16)
    s.fx("room",db=-48)
    s.fx("traffic",db=-52,seconds=57.5)
    s.radio("audio/music/neon_drive.wav",0,"moment.off",db=-33.2,under=.82,heard="muffled",fade=.008,pan=.21)
    s.radio("audio/music/neon_drive.wav","moment.on",db=-28.4,heard="muffled",under=1.,pan=.08,
            then=[(1676,"near",-25.7,5),(1730,"full",-24.4,10)])
    s.fx("latch",0,db=-33)
    wood(1,.53,213,-39)
    for f in [16,39,59,326,353,374,393,833,854,881,898,1578,1594,1610]:
        place(footsteps.shoe(rng,"G"),f,-32 if f in (16,353,854,1578) else -40)
    for f in [36,1486]:
        t=sound.clock(.239)
        place(sound.air(rng,len(t),1230,4910)*np.sin(t/.239*np.pi)**1.4,f,-37 if f<100 else -32,fade=.009)
    for f,db in [(16,-37),(208,-36),(349,-41),(520,-39),(628,-34),(842,-36),(1572,-31)]:
        slosh(f,.38,db)
    s.fx("click",b.OFF,db=-28,pan=.2)
    s.fx("click",665,db=-35)
    for f in [677,694,1268,1647,1680]:
        s.fx("cloth",f,db=-38,seconds=.416)
    for f in [704,1283]:
        s.fx("latch",f,db=-33,seconds=.18)
    wood(b.HEEL+1,.537,316,-25.8)
    for f,hz in zip(b.TAPS,[513,491]):
        s.fx("knock",f,db=-29,pan=.17)
        tin(f,-31,hz)
    s.fx("paper",1503,seconds=.53,db=-32)
    tin(1522,-35,653)
    s.fx("door",1536,db=-32,seconds=.28)
    s.fx("latch","moment.lock",db=-26,pan=.2)
    slosh(1611,.683,-26,True)
    tin(1643,-30,374)
    s.fx("cloth",1655,db=-32,seconds=.48)
    s.fx("cloth",1677,db=-30,seconds=.48)
    s.fx("latch","moment.belt",db=-24,seconds=.15)
    s.fx("click",1695,db=-29)
    s.fx("paper",1709,db=-34,seconds=.228)
    s.engine(1728,key=1718,leave=1737,db=-26.8)
    s.stems["foley"]*=.80
