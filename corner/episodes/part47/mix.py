"""The radio is outside the dialogue. A different record comes through the slam."""
import numpy as np
import sound
from directions import when

GAIN=.65

def levels(e):
    return dict(pan={'M':.04,'G':-.045,'R':-.065}[e['speaker']])

def design(session):
    rng=np.random.default_rng(470047)
    frame=when('shot.exit.start')
    slam=frame+13
    session.fx('room',db=-51)
    session.fx('traffic',db=-42,fade=.18)
    # Across the road, one distant yelp before the first word.
    t=sound.clock(1.47)
    d=2*np.pi*(648*t+96*np.sin(t*3.1))
    session.add('atmosphere',sound.filt((np.sin(d)+.24*np.sin(2*d))*np.exp(-2.9*t),[340,1800]),db=-37,fade=.09,pan=.21)
    def puff(at,db,lo,hi,hz,decay=.065,pan=0):
        t=sound.clock(decay*6)
        a=sound.air(rng,len(t),lo,hi)
        body=np.sin(2*np.pi*hz*t)*(1+.4*np.sin(t*86))
        session.add('foley',(.78*body+.66*a)*np.exp(-t/decay),frame=at,db=db,pan=pan,fade=.0017)
    # Bill, tray and the weight dropping into the leather.
    session.fx('paper',16,db=-35,seconds=.39,pan=.09)
    session.fx('cloth',25,db=-34,seconds=.29,pan=.09)
    puff(53,-41,600,4300,1421,.038,-.12)
    session.fx('cloth',60,db=-35,seconds=.32)
    puff(69,-31,130,1383,225,.049,.08)
    for f in (89,104,118):puff(f,-36,122,660,102,.066,.13)
    offer=when('line.welcome.end-6')
    hands=when('line.hands.start')
    goon=when('line.gooning.start')
    rhyme=when('line.rhyme.end')
    reply=when('line.you.start')
    for f in (242,303,offer-26,offer,when('line.today.start+26'),goon+8,rhyme-18):
        session.fx('paper',f,db=-34 if f==offer else -39,seconds=.44,pan=-.09)
    session.fx('paper',hands+24,db=-47,seconds=.44,pan=-.09)
    session.fx('cloth',hands+40,db=-49,seconds=.51)
    # Door latch, hinge, then two resonances under the shut.
    puff(reply+15,-34,405,4358,511,.039,-.15)
    puff(reply+18,-35,115,1126,145,.057,-.15)
    session.fx('cloth',reply+13,db=-38,seconds=.55,pan=-.1)
    puff(slam,-25,108,1622,94,.069,-.04)
    puff(slam+1,-28,78,339,68,.12,-.04)
    puff(slam+1,-35,757,4257,603,.058,-.04)
    # Engine climbs with wheel travel, then runs out of earshot.
    t=sound.clock((session.samples//1600-slam)/30)
    p=2*np.pi*(61*t+30*t*t)
    x=.48*np.sin(p)+np.sin(2*p)+.36*np.sin(3*p)+.46*sound.air(rng,len(t),100,440)
    session.add('atmosphere',x/(1+1.7*(t-.6)**2),frame=slam,db=-32,fade=.145,pan=.17)
    # Roll off the speaker, dip under "hands", let the last line be dry.
    radio=sound.raw("audio/music/neon_drive.wav")[:reply*1600]
    t=np.arange(len(radio))/1600
    ramp=np.interp(t,[0,13,24,46,53,70,89,hands-14,hands,goon-6,goon+5,rhyme-31,reply-2],[1.91,1.68,1,1,.54,.54,1,1,.61,.61,1,1,0])
    session.add('music',sound.filt(radio,[184,4730])*ramp,db=-34,fade=.036,pan=-.12)
    skyline=sound.raw('audio/music/skyline_car.mp3')
    session.add('music',skyline,frame=slam+3,db=-24.6,fade=.055)
