"""One blank, five pairs of trainers, a worn car radio and a paper finish line."""
import numpy as np
import sound
import marv_pistol
from directions import when
from footsteps import shoe
import blocking as b

GAIN = .8


def levels(event):
    return dict(pan=.055 if event["speaker"]=="M" else -.055)


def design(s):
    rng = np.random.default_rng(380)
    stop = when("moment.stop")
    snap = when("moment.snap")

    def impact(f, frequency, decay, db, pan=0, brightness=.48):
        t = sound.clock(decay*6)
        lo = np.sin(2*np.pi*frequency*t*(1+.25*np.exp(-24*t)))
        tick = sound.air(rng,len(t),873,5100)
        x = (lo + .31*sound.air(rng,len(t),68,815))*np.exp(-t/decay)
        x += brightness*tick*np.exp(-4*t/decay)
        s.add("foley",x,frame=f,db=db,pan=pan,fade=.001)

    s.fx("traffic",db=-46)
    s.fx("traffic",seconds=b.DOOR/30,seed=65,db=-36)
    # The peak of the library shot is 71 samples into frame 31.
    cue = sound.raw(marv_pistol.SOUND)[17*1600:47*1600].copy()
    cue[:b.BANG*1600] *= .28
    s.add("foley",cue,db=-23.5,pan=-.1,fade=.01)
    s.add("atmosphere",sound.filt(cue,[135,2960]),offset=3510,db=-35,pan=.28)
    for i,k in enumerate(b.TEAM):
        for f in range(20,155):
            phase = b.stride(k,f)[3]*2
            prev = b.stride(k,f-1)[3]*2
            if int(phase)==int(prev):
                continue
            x = shoe(rng,k,frequency=205+i*20)
            db = np.interp(f,[20,28,44,55,83,85,155],[-36,-28,-31,-36,-38,-46,-53])
            s.add("foley",x,frame=f,db=db-i*.8,pan=([0,-.28,.28,-.17,.17][i]),fade=.002)
    s.fx("cloth",47,db=-33)
    impact(59,325,.021,-33,.17)
    s.fx("cloth",64,db=-37)
    impact(b.DOOR,93,.049,-24,.32)
    impact(b.DOOR+1,318,.016,-32,.33)
    for f in [b.ON,stop]:
        impact(f,632,.011,-30,brightness=1.)
        impact(f+1,326,.009,-35)
    # Radio speaker rolls off the high and low ends, with the song at normal speed.
    n = (stop-b.ON)*1600
    track = sound.raw("audio/music/neon_drive.wav")[:n]
    s.add("music",sound.filt(track,[139,6820]),frame=b.ON,db=-32,fade=.028)
    t = sound.clock(s.samples/48000)
    speed = np.interp(t*30,[0,b.ON,b.ON+22,snap,stop,stop+1],[0,0,1,1,0,0])
    phase = np.cumsum((45+28*speed+1.2*np.sin(4*t))*2*np.pi/48000)
    motor = np.sin(phase)+.36*np.sin(phase*2)+.14*np.sin(phase*4)
    s.add("atmosphere",motor*(.21+.79*speed),db=-44,fade=.16)
    s.add("atmosphere",sound.air(rng,len(t),104,532)*speed,db=-43,fade=.12)
    s.fx("paper",snap-5,seconds=.47,db=-31,pan=-.16)
    impact(snap,232,.031,-25,.0,1.8)
    s.fx("paper",snap+3,seconds=.59,db=-35,pan=.29)
    s.fx("cloth","line.pace.end+5",db=-38,pan=.18)
    s.fx("cloth","line.pace.end+30",seconds=.31,db=-45,pan=-.24)
