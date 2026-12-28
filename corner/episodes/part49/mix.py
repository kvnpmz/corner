"""The two downbeats belong to the car. The church gets the creak and the footsteps."""
import numpy as np
import sound, footsteps
from directions import when

GAIN=.15
RADIO="audio/music/skyline_car.mp3"

def levels(e):
    level={"cover":-20.7,"leaving":-19.3,"bulk":-16.45,"prayer":-18.7}.get(e["id"],-18.15)
    return dict(db=level,pan=.047 if e["speaker"]=="M" else -.047,fade=.0016)

def process(e,x):
    voice=sound.speech(x)
    if e["id"]=="cover":
        # Keep the consonants close and drop the projected chest register.
        voice=.58*voice+.42*sound.filt(voice,410,"highpass")
    return voice

def reflection(s,e,x):
    wall=sound.filt(x,[225,3320])
    for delay,pan,level in [(994,-.26,-38),(2034,.26,-41),(3648,-.18,-44),(5536,.18,-48)]:
        s.add("atmosphere",wall,line=e["id"],offset=delay,db=level-(4 if e["id"]=="cover" else 0),pan=pan)

def design(s):
    rng=np.random.default_rng(4901)
    def fx(x,f,level,pan=0,fade=.002):
        s.add("foley",x,frame=f,db=level,pan=pan,fade=fade)
    def wood(at,hz,level,pan=.0,size=1):
        t=sound.clock(.34*size)
        y=t/size
        grain=sound.air(rng,len(t),hz*.6,hz*4.7)*np.exp(-22*y)
        ring=np.sin(2*np.pi*hz*t)*np.exp(-19*y)+.51*np.sin(2*np.pi*1.61*hz*t)*np.exp(-28*y)
        hit=sound.air(rng,len(t),550,5300)*np.exp(-95*y)
        fx(ring+.68*grain+.53*hit,at,level,pan,.0009)
    def latch(at,level,pan):
        wood(at,768,level-3,pan,.28)
        wood(at+1,351,level,pan,.53)
    def creak(at,level,pan,fall=False):
        t=sound.clock(.343)
        x=np.sin(2*np.pi*(198*t+(1-2*fall)*105*t*t)+1.26*np.sin(48*t)+.68*np.sin(99*t))
        x=(.78*x+.45*sound.air(rng,len(t),245,1176))*np.sin(np.pi*t/.343)**1.7
        fx(x,at,level,pan)
    def step(f,level,pan,k):
        x=footsteps.shoe(rng,k,frequency=216 if k=="S" else 176)
        fx(x,f,level,pan)
        fx(sound.filt(x,[160,1890]),f+3,level-11,-pan*.71)
    s.fx("room",db=-50.3)
    off=when("moment.latch")
    on=when("shot.return.start")
    song=sound.raw(RADIO)
    for a,b,db in [(0,off,-28.65),(on,when("end"),-28.15)]:
        count=(b-a)*sound.spf
        start=round(19.26*sound.rate)
        songpart=sound.filt(song[start:start+count],[144,6940])
        t=np.arange(count)/sound.rate
        if a==0:
            songpart*=np.interp(t,[0,1.04,1.46,2.4,3.15],[.78,1,1.19,.94,.64])
        else:
            songpart*=np.interp(t,[0,.77,1.31,3.22,3.5],[.8,.84,1.2,1,.36])
        s.add("music",songpart,frame=a,db=db,pan=.04,fade=.006)
        s.fx("traffic",a,seconds=count/sound.rate,db=-42)
        v=68*t+(-3.2*t*t if not a else 12*np.maximum(t-1.16,0)**2)
        car=.58*np.sin(4*np.pi*v)+.32*np.sin(6*np.pi*v)+sound.air(rng,count,80,415)
        s.add("atmosphere",car,frame=a,db=-35.6,fade=.04)
    latch(32,-31,-.16)
    s.fx("cloth",46,db=-38)
    step(62,-34,-.09,"M")
    step(77,-34,.06,"M")
    latch(off,-29,.05)
    wood(off,91,-27,.04,1.8)
    wood(off+3,113,-40,-.21,2.4)
    latch(when("moment.click"),-30,.28)
    s.fx("cloth",110,db=-38,pan=.25)
    creak(when("moment.creak"),-33,.27,True)
    wood(when("moment.creak")+2,164,-35,.23)
    for i in ["line.cover.start-12","line.count.start-7","word.days.off","word.ahead.ahead-9","line.leaving.end-10"]:
        s.fx("cloth",i,db=-43)
    bulk,yet=when("moment.bulk"),when("moment.yet")
    for at in [bulk-30,yet+1]:
        s.fx("cloth",at,db=-36,pan=.08)
        creak(at+5,-36,.08)
    # Give the final k in bulk space before the bench answers.
    wood(bulk+17,127,-32,.08)
    creak(bulk+16,-37,.08,True)
    for i,delay in enumerate([28,34,45,57,69,81,94,107]):
        step(yet+delay,-32.5-2.42*i,.07+.05*i,"S")
    s.fx("cloth",on,db=-36)
    wood(on+19,163,-34)
    latch(when("moment.launch-2"),-32,.15)
    wood(when("moment.launch-2"),94,-29,.15)
