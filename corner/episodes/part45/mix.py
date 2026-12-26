"""Neon Drive through open windows, wind in the trees, card stock and three single reports."""
import numpy as np
from scipy.signal import resample_poly
from directions import when
import blocking as b
import marv_pistol
import sound

GAIN = 1.0


def levels(e):
    db = dict(reward=-19.1, wanted=-18.9, real=-18.8, bill=-18.2,
              worked=-19.3, found=-18.3, dinner=-19.2, yes=-19.)
    return dict(db=db.get(e["id"],-18.2), pan=.05 if e["speaker"]=="M" else -.05)


def process(e,x):
    # Give the quiet leading words room before the heavy stress on "kept"
    # and "sit". The curves follow the selected takes in seconds.
    accents = {
        "fix": ([0,.052,.071,.106,.12], [15,15,8,6,0]),
        "find": ([0,.052,.106,.15], [6,6,2,0]),
        "goon": ([0,.087,.15,.27,.30,.55,.7,.855,.89,1.023,1.15,1.22],
                 [6,6,3,3,0,0,2,4,0,0,5,0]),
    }
    if e["id"] in accents:
        time, gain = accents[e["id"]]
        x = x * 10**(np.interp(np.arange(len(x))/sound.rate,time,gain)/20)
        x = x + .22*sound.filt(x,[1700,5360])
    return sound.speech(x)


def design(s):
    rng = np.random.default_rng(453)
    first,second,miss = b.reports()
    # Let the radio fill the silence while Marv stares at the bank.
    music = sound.filt(sound.raw("audio/music/neon_drive.wav")[:s.samples],[166,5660])
    f = np.arange(len(music))/sound.spf
    gain = np.interp(f,[0,first-8,first+16,second-38,second,second+24,miss,miss+13,
                        miss+34,miss+49,len(f)/sound.spf],[1.56,1.49,.96,.96,1.29,.96,.94,1.84,1.84,1.,1.15])
    for cue,level,hold in [("find",.65,9),("fix",.43,6),("goon",.47,42)]:
        gain *= np.interp(f-when("line."+cue+".start"),[-8,-1,hold,hold+12],
                          [1.,level,level,1.])
    s.add("music",music*gain,db=-34.1,pan=-.14,fade=.055)
    t=sound.clock(s.samples/sound.rate)
    wind = (.7*sound.air(rng,len(t),135,593)+.25*sound.air(rng,len(t),1570,4500))
    wind *= (.76+.19*np.sin(t*2.1)+.23*np.sin(t*.87))
    wind *= np.interp(t*30,[miss-6,miss+4,miss+38,miss+54],[1,0,0,1])
    s.add("atmosphere",wind,db=-47.5,pan=.17,fade=.09)
    for start in [5,when("line.traits.start-12"),when("line.reward.start-16"),
                  when("line.app.start-17"),when("line.found.end-13")]:
        s.fx("paper",start,db=-36.7,seconds=.48,pan=-.14)
    for frame in (second-27,miss-70,miss+42):
        s.fx("cloth",frame,seconds=.39,db=-39.5,pan=.09)
    # Dry report. The first two get a little paper slap. The last answers with falling grit.
    bang=sound.raw(marv_pistol.SOUND)[31*sound.spf:48*sound.spf]
    for shot,rate,land in [(first,100,34),(second,103,36),(miss,99,35)]:
        x=resample_poly(bang,100,rate)
        s.add("foley",x,frame=shot,db=-23.8,pan=.1,fade=.00035)
        s.add("foley",sound.filt(x,[180,1570]),frame=shot+2,db=-36,pan=-.2,fade=.002)
        if shot!=miss:
            s.fx("paper",shot+1,db=-29,seconds=.18,pan=.04)
        else:
            t=sound.clock(.35)
            grit = (sound.air(rng,len(t),420,3020)+.64*sound.air(rng,len(t),100,305))*np.exp(-9*t)
            s.add("foley",grit,frame=shot+2,db=-26,pan=.43,fade=.002)
        s.fx("knock", shot+land, seconds=.12,db=-29.5 if shot==miss else -35, pan=.18)
    effects = s.stems["foley"]
    effects[:] = .47*np.tanh(effects/.47)
