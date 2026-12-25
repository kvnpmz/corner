"""Air through a ceiling grille, paper on oak, and a very small, opinionated relay."""
import numpy as np
import sound
from directions import when

GAIN=.65
RATE=48000


def levels(event):
    return dict(pan=-.048 if event["speaker"]=="M" else .048)


def reflection(session,event,x):
    for delay,db in [(1037,-43),(1810,-46)]:
        session.add("atmosphere",sound.filt(x,[220,3800]),line=event["id"],offset=delay,db=db,fade=.004)


def design(session):
    rng=np.random.default_rng(341)
    air=sound.filt(rng.standard_normal(session.samples),[90,480])
    session.add("atmosphere",air,db=-49,fade=.06,pan=-.11)
    air=sound.filt(rng.standard_normal(session.samples),[350,1910])
    session.add("atmosphere",air,db=-55,fade=.09,pan=.16)
    # Transformer stops under the snap of the clamp.
    free=when("moment.free")
    t=np.arange(free*1600)/RATE
    hum=np.sin(t*120*np.pi*2)+.37*np.sin(t*240*np.pi*2)+.17*np.sin(t*360*np.pi*2)
    session.add("atmosphere",hum,db=-49,fade=.027)
    def tap(frame,freq,db,duration=.13,pan=0.,ring=0.):
        t=np.arange(int(duration*RATE))/RATE
        n=sound.norm(sound.filt(rng.standard_normal(len(t)),[400,5500]),-3)
        x=n*np.exp(-185*t)+sum(amp*np.sin(2*np.pi*f*freq*t)*np.exp(-fall*t)
             for f,amp,fall in [(1,.72,49),(1.67,.55,70),(3.53,.34,111),(4.11,.22,89),(2.32,ring,21)])
        session.add("foley",x,frame=frame,db=db,pan=pan,fade=.001)
    def slide(frame,duration,low,high,db,pan):
        n=int(duration*RATE)
        t=np.linspace(0,1,n)
        x=sound.filt(rng.standard_normal(n),[low,high])
        x*=np.sin(t*np.pi)*(.89+.17*np.cos(t*26)+.11*np.sin(t*53))
        session.add("foley",x,frame=frame,db=db,pan=pan,fade=.02)
    for line in ("fact","yes","seen"):
        f=when(f"line.{line}.end")+3
        tap(f,660,-31,.17,ring=.54)
        tap(f+1,315,-39,.085)
    for line in ("like","bargain"):
        f=when(f"line.{line}.end")+3
        tap(f,262,-26,.125,.043)
        tap(f+4,187,-26,.14,-.032,.24)
    # The file, the notepad and its rolling pencil.
    f=when("line.case.start")
    slide(f-21,.67,660,4300,-36,.14)
    tap(f+3,139,-35,.16,.11)
    f=when("line.paper.start")
    slide(f+3,.78,210,2300,-35,-.03)
    tap(f+26,440,-37,.082,-.16)
    slide(free-8,.34,480,4500,-36,.05)
    tap(free,488,-31,.105)
    tap(free+2,845,-35,.10)
    tap(free+31,163,-40,.16,.1)
    slide(when("line.oath.start")-17,.49,240,2700,-43,-.1)
    f=when("line.enough.start")-27
    slide(f-2,.69,370,2800,-38,.11)
    tap(f+19,128,-33,.19,.14)
    slide(f+17,.16,400,4300,-37,.11)
