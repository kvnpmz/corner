"""Street at midnight. The stereo comes on at the dash and disappears behind glass."""
import numpy as np
import sound
from directions import when

GAIN = 0.
TAU = 2*np.pi


def levels(event):
    return dict(pan=-.045 if event["speaker"] == "M" else .045)


def reflection(s, event, voice):
    s.add("atmosphere", sound.filt(voice,[180,2300]), line=event["id"],
          offset=1139, db=-45, fade=.004, pan=-.19)


def radio(s):
    on = when("moment.on")
    n = s.samples-on*sound.spf
    x = sound.raw("audio/music/neon_drive.wav")[:n]
    f = on + np.arange(n)/sound.spf
    # Open up as they stop talking, then lose the top and bottom through glass.
    close = np.clip((f-when("moment.close")-5)/22,0,1)
    duck = np.ones(n)
    for e in s.events:
        a,b = e["startSample"]/sound.spf,e["endSample"]/sound.spf
        space = np.maximum(a-f,f-b)
        duck = np.minimum(duck, .5+.5*np.clip((space-1)/12,0,1))
    live = sound.filt(x,[95,5000])
    thin = .42*sound.filt(x,[340,1360])
    s.add("music", ((1-close)*live+close*thin)*duck, frame=on, db=-33, pan=-.11, fade=.023)


def design(s):
    rng = np.random.default_rng(4312)
    s.fx("room",db=-49)
    s.fx("traffic",0,db=-44,seconds=6.3)
    radio(s)

    def noise(t,lo,hi):
        return sound.air(rng,len(t),lo,hi)

    # Distant shells: a low report, a longer tail bouncing off the street
    # and a cluster of small crackers drifting down. Let the wait go quiet.
    for i,start in enumerate(range(0,when("line.go.start"),180)):
        for delay in (19,74,124):
            if i and (i+delay)%3 == 0:
                continue
            t = sound.clock(1.27)
            report = noise(t,57,221)*np.exp(-5.1*t)
            report += .32*noise(t,265,1185)*np.exp(-12*t)
            flecks = sum(np.exp(-180*np.abs(t-u)) for u in rng.uniform(.09,.62,16))
            report += .13*noise(t,800,3140)*flecks
            s.add("atmosphere",report,frame=start+delay,db=-35 if not i else -42,
                  pan=rng.uniform(-.69,.69),fade=.014)
    t = sound.clock(.68)
    s.add("atmosphere",noise(t,66,246)*np.exp(-5*t),frame="moment.close+10",db=-33,pan=.24,fade=.014)

    # Key turns, latch unlocks, door closes across the cut to the dash.
    for frame,low,high,db in [(8,600,4200,-32),(12,159,1100,-27),(14,365,2100,-34),
                              ("moment.radio-2",60,480,-28),("moment.on",390,3260,-31)]:
        t = sound.clock(.21)
        s.add("foley",noise(t,low,high)*np.exp(-low**.58*t),frame=frame,db=db,fade=.002)
    for at in [23,41,"moment.buzz","moment.pivot-17","moment.lift"]:
        s.fx("cloth",at,db=-39,seconds=.42)
    for frame in (18,29,41,"moment.pivot-8","moment.pivot+1"):
        t = sound.clock(.16)
        s.add("foley",noise(t,75,193)*np.exp(-23*t),frame=frame,db=-39,pan=.22,fade=.007)

    # Notification: bright attack and the case vibrating against his hand.
    t = sound.clock(.51)
    ring = np.sin(TAU*942*t)+.33*np.sin(TAU*1972*t)
    pulse = np.sin(TAU*181*t)+.51*np.sin(TAU*362*t)
    s.add("foley",ring*np.exp(-8*t)+.47*pulse*np.exp(-14*t),frame="moment.buzz",db=-29,pan=.1,fade=.005)

    def button(frame, level):
        t = sound.clock(.084)
        x = (noise(t,900,4500)+1.7*np.sin(TAU*682*t))*np.exp(-111*t)
        s.add("foley", x, frame=frame, db=level, fade=.001)

    # The motor takes the load, whines, slows down into the rubber stop.
    for f, frames, hz in [(when("moment.close"),29,186)]:
        button(f-1,-36)
        t = sound.clock(frames/30)
        u = t*30/frames
        rate = hz*(1-.34*np.exp(-35*u)-.25*u**9+.011*np.sin(44*t))
        phase = np.cumsum(TAU*rate/sound.rate)
        motor = .79*np.sin(phase)+.36*np.sin(2*phase)+.18*np.sin(4*phase)
        felt = .36*noise(t,144,876)+.13*noise(t,880,3320)
        s.add("foley", motor+felt, frame=f, db=-29, fade=.043, pan=-.09)
        t = sound.clock(.116)
        stop = (noise(t,120,730)+np.sin(TAU*141*t))*np.exp(-44*t)
        s.add("foley", stop, frame=f+frames-1, db=-30, fade=.003)


