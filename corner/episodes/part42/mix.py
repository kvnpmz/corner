"""The coupe radio gives way to the band on the first frame inside."""
import numpy as np
import sound
from directions import when

GAIN = 1.75


def reflection(session,event,x):
    session.add("atmosphere",sound.filt(x,[245,2650]),line=event["id"],offset=1260,
                db=-43,pan=.17 if event["speaker"]=="G" else -.17,fade=.004)


def design(session):
    party = when("moment.party")
    start = round(20.460 * sound.rate)
    radio = sound.raw("audio/music/skyline_car.mp3")[start:start + party*sound.spf]
    session.add("music", radio, db=-22, fade=.035)
    session.fx("traffic", db=-42, seconds=party/30)
    session.fx("room", party, db=-46)
    floor = sound.raw("audio/music/neon_drive.wav")[:session.samples - party*sound.spf]
    session.add("music", floor, frame=party, db=-32.5, fade=.025)
    t = np.arange(len(floor))/sound.spf + party
    level = np.interp(t,[party, 172, 189, when("shot.profile.start")-6, when("shot.profile.start")+2,
                         when("line.rhyme.start")-4,when("line.rhyme.start")+3,when("line.rhyme.end"),
                         when("shot.proud.start")+4], [6,5,0,0,8,8,3,3,8])
    # Give the question, the admission and the start of the quote a little room.
    level += np.interp(t, [when("line.told.start")-15, when("line.told.start")-2,
                           when("line.house.end")+1, when("line.want.start")+9], [0,-3.6,-3.6,0])
    session.stems["music"][party*sound.spf:] *= 10**(level[:,None]/20)

    # Arrival, the weight of a hand, three footfalls and two distinct hits of china.
    rng = np.random.default_rng(4219)
    t = sound.clock(1.65)
    tires = sound.air(rng,len(t),90,1020)
    phase = 2*np.pi*(106*t-13*t*t)
    car = (np.sin(phase)+.45*np.sin(2*phase)+.6*tires)*np.exp(-1.1*t)
    session.add("atmosphere",car,db=-36,fade=.09)
    for frame in (46,51,80,83):
        session.fx("knock", frame, db=-32 if frame>60 else -36,pan=.15 if frame%2 else -.15)
    for frame in (125,135,1356,1381,1438):
        session.fx("cloth",frame,db=-43)
    for frame in (91,98,108,114,213,228,243):
        t = sound.clock(.14)
        tap = sound.air(rng,len(t),185,1800)*np.exp(-49*t)+np.sin(600*t)*np.exp(-33*t)
        session.add("foley",tap,frame=frame,db=-39,fade=.004)
    for hit, hz in [("first",1380),("second",1560)]:
        t = sound.clock(.34)
        bell = sum(np.sin(t*2*np.pi*hz*r)*np.exp(-t*d)*v for r,d,v in
                   [(1,17,.6),(1.57,26,.4),(2.06,32,.19),(.18,65,1.3)])
        bell += sound.air(rng,len(t),600,4100)*np.exp(-110*t)
        session.add("foley",bell,frame="moment."+hit,db=-33,fade=.001)
