"""On the curb, across the courtyard, and down the line."""
import numpy as np
import sound, marv_pistol
from directions import when

GAIN = 0.
TAU = 2*np.pi


def levels(event):
    return dict(pan=-.043 if event["speaker"]=="G" else .043,db=-18.6 if event["id"]=="oh" else -18.)


def reflection(s,event,x):
    s.add("atmosphere",sound.filt(x,[173,2950]),line=event["id"],offset=1241,db=-43,pan=-.14)


def design(s):
    rng=np.random.default_rng(4438)
    def air(t,a,b):
        return sound.air(rng,len(t),a,b)

    s.fx("room",db=-49)
    s.fx("traffic",db=-47)
    # Tires passing in the next street. Leave the gun's tail alone.
    for at in [0,"line.thirty.start","line.request.start","line.fifty.start","line.noon.start"]:
        t=sound.clock(3.62)
        v=t/3.62
        motor=np.sin(TAU*(95*t-3*t*t))
        tires=(air(t,145,1329)+.33*air(t,731,3314)+motor)/(1+46*(v-.48)**2)
        s.add("atmosphere",np.column_stack([tires*v,tires*(1-v)]),frame=at,db=-45,fade=.3)

    def foot(f,db):
        t=sound.clock(.23)
        grit=air(t,620,3730)*np.exp(-27*t)
        heel=(np.sin(TAU*(118-78*t)*t)+.65*air(t,80,370))*np.exp(-24*t)
        toe=air(t,380,2100)*np.exp(-38*abs(t-.072))
        s.add("foley",heel+.32*grit+.22*toe,frame=f,db=db,pan=.21,fade=.003)
    for j,f in enumerate([1,14,27,40,53,67,79]):
        foot(f,-37+j*.78)
    s.fx("cloth","line.oh.end+3",db=-44)
    for i,name in enumerate(["one","two"]):
        f=when("moment."+name)
        foot(f,-26.9-i*.6)
    bang=when("moment.report")
    s.fx("cloth",bang-46,db=-41)
    t=sound.clock(.066)
    tick=np.exp(-122*t)*(air(t,1700,4300)+np.sin(TAU*2260*t))
    s.add("foley",tick,frame=bang-30,db=-39,fade=.001)
    s.fx("cloth",bang-21,db=-37)
    s.fx("knock",bang-14,db=-37,seconds=.091)
    cue=sound.raw(marv_pistol.SOUND).copy()
    cue[:30*1600]*=.04
    s.add("foley",sound.filt(cue,10400,"lowpass"),frame=bang-marv_pistol.PEAK,db=-28,pan=.11,fade=.002)
    for delay,pan,db in [(2739,-.32,-38),(5300,.2,-42)]:
        s.add("atmosphere",sound.filt(cue,[150,2940]),frame=bang-marv_pistol.PEAK,offset=delay,pan=pan,db=db)
    t=sound.clock(.47)
    dust=air(t,790,3711)*np.exp(-12*t)
    for j in range(11):
        dust+=.42*air(t,409,2638)*np.exp(-310*np.abs(t-rng.uniform(.02,.41)))
    s.add("foley",dust,frame=bang+2,pan=-.18,db=-32,fade=.002)
    s.fx("cloth",bang+36,db=-42)
    s.fx("cloth","line.again.end",db=-34)
    s.fx("cloth","line.noon.end",db=-42)
    s.fx("cloth","shot.rescue.start+17",db=-31)
    s.fx("knock","shot.rescue.start+23",seconds=.15,db=-32)
    key,fire,relief,road=[when("moment.key"),when("moment.catch"),when("shot.rescue.start"),when("moment.leave")]
    # The passenger door shuts on the cut, before the ignition catches.
    t=sound.clock(.323)
    thump=(air(t,56,162)+.52*air(t,325,700))*np.exp(-21*t)
    s.add("foley",thump,frame=key-14,db=-28,pan=-.2,fade=.004)
    s.fx("knock",key-12,seconds=.116,db=-29,pan=-.23)
    for frame,db,hz in [(key-4,-29,1807),(key,-27,983),(key+1,-32,2902),(key+13,-33,1599)]:
        t=sound.clock(.092)
        snap=(air(t,734,5261)+np.sin(TAU*hz*t)+.8*np.sin(TAU*hz*1.546*t))*np.exp(-69*t)
        s.add("foley",snap,frame=frame,db=db,fade=.0008)

    t=sound.clock((fire-key)/30+.08)
    phase=TAU*np.cumsum(443+53*np.sin(42*t)+176*t)/sound.rate
    crank=(np.sin(phase)+.46*np.sin(2*phase)+air(t,180,1400))*(.66+.32*np.cos(42*t))
    s.add("foley",crank,frame=key,db=-28,fade=.019)
    t=np.arange(s.samples-fire*sound.spf)/sound.rate
    acceleration=np.maximum(t-(road-fire)/30,0)
    revs=53+65*np.exp(-2.9*t)+64*acceleration+1.75*np.sin(24*t)
    phase=TAU*np.cumsum(revs)/sound.rate
    motor=sum(np.sin(i*phase+.11*i*i)/i**.88 for i in range(1,16))
    motor+=.39*air(t,78,345)+.15*air(t,355,871)*(.65+.35*np.cos(phase))
    motor*=1+.88*np.exp(-6*t)
    first=round(19.26*sound.rate)-(road-fire)*sound.spf
    song=sound.raw("audio/music/skyline_car.mp3")[first:first+len(t)]
    # Preserve elapsed time on the record through both changes of perspective.
    for begin,end,rpm,radio,band in [(fire,relief,-25,-29,[72,8300]),(relief,road,-30,-36,[437,2560]),
                                      (road,s.samples//sound.spf,-27,-23,[43,13500])]:
        segment=slice((begin-fire)*sound.spf,(end-fire)*sound.spf)
        s.add("foley",sound.filt(motor,band)[segment],frame=begin,db=rpm,fade=.006)
        s.add("music",sound.filt(song,band)[segment],frame=begin,db=radio,fade=.009)
