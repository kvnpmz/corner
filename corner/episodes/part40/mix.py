"""Close voices in a small car. The door seals cut off both flashbacks."""
import numpy as np
from directions import when
import sound
import marv_pistol

GAIN = 0.


def levels(event):
    return dict(pan=-.047 if event["speaker"]=="G" else .047,
                db=-18.55 if event["id"] in ("oh","nap","correction") else -18.)


def reflection(session, event, x):
    for delay,pan,level in [(301,.21,-41),(691,-.23,-45)]:
        session.add("atmosphere", sound.filt(x, [230,3400]), line=event["id"], offset=delay, db=level, pan=pan)


def design(s):
    rng = np.random.default_rng(1940)
    s.fx("room",db=-49)
    s.fx("traffic",db=-51)
    # One radio, two excerpts. Band limit to the dash speaker, hard cuts back to the hall.
    song = sound.raw("audio/music/neon_drive.wav")
    for first, end, offset, db in [("pink","relief",0,-33),("empty","dawns",4,-29)]:
        a,b = when(f"shot.{first}.start"),when(f"shot.{end}.start")
        i = offset*sound.rate
        cue = sound.filt(song[i:i+(b-a)*sound.spf],[182,5100])
        s.add("music", cue, frame=a, db=db, pan=-.09, fade=.009)
        s.fx("traffic", a, seconds=(b-a)/30, db=-43)
    s.fx("paper", 4, db=-39)
    for j,key in enumerate(["first","more","fan"]):
        s.fx("paper", "shot."+key+".start", seconds=.21+j*.035, db=-35+.72*j, pan=-.13)
    s.fx("cloth","cue.whip.peak",db=-36,pan=.16)
    s.fx("cloth","shot.hand.start+3",db=-37)
    bang = when("moment.report")
    cue = sound.raw(marv_pistol.SOUND).copy()
    cue[:30*1600] *= .16
    s.add("foley", sound.filt(cue,11500,"lowpass"),frame=bang-marv_pistol.PEAK,db=-25.4,pan=-.10,fade=.003)
    for delay, pan, db in [(1920,.26,-36),(3863,-.17,-42)]:
        s.add("atmosphere",sound.filt(cue,[150,3200]),frame=bang-marv_pistol.PEAK,offset=delay,pan=pan,db=db)
    # Compressed air and the rim hitting stone. Metal box and mirror land separately.
    t=sound.clock(.713)
    hiss=(sound.air(rng,len(t),1700,8400)+.6*sound.air(rng,len(t),521,2707))*np.exp(-2.9*t)
    s.add("foley",hiss,frame=bang+4,db=-28.7,pan=.107,fade=.017)
    s.fx("knock",bang+21,db=-33,seconds=.21)
    for offset, hz, db in [(0,123,-25),(2,458,-29),(5,871,-34),(8,360,-36),(12,806,-42)]:
        t = sound.clock(.256)
        hit=sound.air(rng,len(t),192,4907)*np.exp(-55*t)
        for k in [1,1.58,2.24,3.98]:
            hit+=np.sin(2*np.pi*hz*k*t)*np.exp(-(18+6*k)*t)/k
        s.add("foley",hit,frame=when("moment.impact")+offset,db=db,pan=.09,fade=.001)
    s.fx("paper","shot.dawns.start+14",db=-43,pan=-.14)
    s.fx("cloth","cue.recoil.peak-17",seconds=.43,db=-41,pan=-.12)
    s.fx("paper","line.rhyme.end+1",db=-39,pan=-.14)
