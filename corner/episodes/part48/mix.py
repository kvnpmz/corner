"""An office radio, a pen, a spring timer and dry cardboard over varnish."""
import numpy as np

import sound
from directions import when

GAIN = .35


def levels(e):
    db = {"and":-16.9, "doctor":-18.6, "thanks":-18.5, "trust":-17.9}.get(e["id"], -18)
    return dict(db=db, pan=-.048 if e["speaker"]=="M" else .048, fade=.0015)


def reflection(session, event, x):
    early = sound.filt(x,[210,4700])
    tail = np.zeros(len(early)+4500)
    for offset, level in [(693,.95),(1312,.63),(2010,.34),(3093,.22),(4091,.14)]:
        tail[offset:offset+len(early)] += level*early
    session.add("atmosphere",tail,line=event["id"],db=-42.5,fade=.002)


def design(session):
    rng = np.random.default_rng(4848)
    session.fx("room", db=-50)
    session.fx("traffic",74,seconds=5.4,db=-44,pan=.32,fade=.79)
    music = sound.filt(sound.raw("audio/music/neon_drive.wav")[:session.samples], [130,8200])
    f = np.arange(len(music))/1600
    ding = when("moment.ding")
    slide = when("cue.slide.peak")
    music *= np.interp(f, [0,205,233,394,446,760,803,ding-15,ding,ding+92,slide-68,slide-38,slide+48],
                       [1.1,1.1,1,1,.77,.76,1,1,.28,.83,.81,.23,.23])
    session.add("music",music,db=-34,pan=-.14,fade=.066)
    for start in [120,343,448,836,1147,1354,1587]:
        session.fx("cloth",start,db=-44,seconds=.61,pan=.07)
    for start in (85,93,101,387):
        t = sound.clock(.182)
        rub = sound.air(rng,len(t),790,5300)*np.sin(t*np.pi/t[-1])**2
        session.add("foley",rub,frame=start,db=-43,pan=-.15)
    t = sound.clock(1.33)
    bell = .44*sound.air(rng,len(t),900,5000)*np.exp(-131*t)
    for hz,a,loss in [(976,1,3.65),(981,.26,5.4),(2452,.25,6.3),(4087,.13,10),(516,.14,15)]:
        bell += a*np.exp(-t*loss)*np.sin(2*np.pi*hz*t)
    session.add("foley",bell,frame=ding,db=-30,pan=.32,fade=.0016)
    session.fx("paper",slide-33,db=-39,seconds=.17,pan=-.25)
    t = sound.clock(29/30)
    u = t/t[-1]
    dry = .74*sound.air(rng,len(t),320,1470) + .38*sound.air(rng,len(t),1300,5900)
    rub = .47*sound.air(rng,len(t),134,341)
    brush = (rub+dry)*np.sin(np.pi*u)**.71*(1+.16*np.sin(t*69)+.19*np.cos(27*t)+.06*np.sin(t*163))
    stereo = np.column_stack([brush*(1.24-.48*u),brush*(.76+.48*u)])
    session.add("foley",stereo,frame=slide-29,db=-31,fade=.012)
    session.fx("paper",slide-1,db=-42,seconds=.20,pan=.2)
