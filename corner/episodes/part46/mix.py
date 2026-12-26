"""Dry interview dialogue. Skyline comes and goes with the pink coupe."""
import numpy as np

from directions import when
import sound

GAIN = .4
ARRIVALS = ("tank", "navy", "sisters")
RADIO = "audio/music/skyline_car.mp3"


def levels(event):
    secret = event["id"] in ("room", "discovery", "good", "promise")
    over_radio = event["id"] in ("volunteer", "me", "mom")
    level = -18.9 if secret else (-17.05 if over_radio else -18.15)
    return dict(db=level, pan=.042 if event["speaker"]=="G" else -.042)


def reflection(s, event, x):
    wall = sound.filt(x,[225,3650])
    for delay,pan,level in [(402,-.18,-40.5),(912,.26,-44)]:
        s.add("atmosphere",wall,line=event["id"],offset=delay,db=level,pan=pan)


def switch(s, frame, rng):
    # Latch, spring and the wood taking the shock.
    for gap,hz,db in ((0,1560,-26.5),(.026,735,-29.5),(.064,218,-35)):
        t = sound.clock(.111)
        x = (.72*sound.air(rng,len(t),900,6450) + np.sin(2*np.pi*hz*t))*np.exp(-104*t)
        x += .47*np.sin(2*np.pi*hz*.47*t)*np.exp(-47*t)
        s.add("foley",x,frame=frame,offset=int(gap*sound.rate),db=db,fade=.0008,pan=.065)


def transport(s, first, last, rng):
    t = np.arange((last-first)*sound.spf)/sound.rate
    motor = .45*sound.air(rng,len(t),160,1800) + .52*np.sin(2*np.pi*121*t)
    motor += np.sin(2*np.pi*243*t)*(.43+.09*np.cos(18*t))
    s.add("atmosphere",motor,frame=first,db=-41.5,fade=.005)


def radio(song, duration):
    i = round(19.26*sound.rate)
    cue = sound.filt(song[i:i+duration*sound.spf],[150,6000])
    # A clear downbeat, then leave the middle of the car speaker to the voices.
    t = np.arange(len(cue))/sound.rate
    cue -= .33*sound.filt(cue,[680,3300])
    return cue*(1+.46*np.clip((.32-t)/.13,0,1))


def design(s):
    rng = np.random.default_rng(4608)
    off, on = when("moment.off"), when("moment.on")
    s.fx("room",db=-49)
    transport(s,0,off,rng)
    transport(s,on,when("end"),rng)
    for t in (off,on):
        switch(s,t,rng)
    for cue,level in [("moment.off+4",-40),("line.room.end",-45),("line.good.start-12",-41),
                      ("moment.on-15",-38),("moment.on+9",-42)]:
        s.fx("cloth",cue,seconds=.35,db=level)
    song = sound.raw(RADIO)
    for name in ARRIVALS:
        first = when(f"shot.{name}.start")
        duration = when(f"shot.{name}.end")-first
        s.add("music",radio(song,duration),frame=first,db=-29.45,pan=-.09,fade=.004)
        s.fx("traffic",first,seconds=duration/30,db=-41)
