"""A radio playing all the way through. No voice on the return channel."""
import numpy as np
from directions import when
import footsteps
import marv_pistol
import sound

GAIN=.15


def levels(event):
    k=event['id']
    return dict(db={'followed':-17.5,'best':-17.55,'love':-18.8,
                    'blue':-18.45,'poem':-18.35,'worse':-17.75}.get(k,-18.0),
                pan=-.044 if event['speaker']=='G' else .044)


def skyline(s):
    start=round(19.26*sound.rate)
    song=sound.raw('audio/music/skyline_car.mp3')[start:start+s.samples]
    speaker=sound.filt(song,[146,5880])
    speaker-=.36*sound.filt(speaker,[570,3450])
    t=np.arange(s.samples)/sound.spf
    shot=when("moment.pop")
    end=when("moment.press")
    level=np.interp(t,[0,15,23,48,when("line.dinner.start"),when("line.agency.start"),
                       when("line.best.start-8"),when("line.best.end+4"),shot-20,shot,shot+29,end-15,end],
                      [4.75,4.3,1.12,1.,1.38,1.,.81,.88,1.25,.78,1.19,1.12,.81])
    # Give the quiet name and the second half of Denise's question room over the radio.
    gus=when('line.spy.start')
    why=when('word.said.why')
    level*=np.interp(t,[gus-7,gus,gus+11,gus+27],[1,.70,.70,1])
    level*=np.interp(t,[when('line.said.start-8'),when('line.said.start'),why-7,why,
                        when('line.said.end'),when('line.said.end+10')],[1,.66,.66,.50,.50,1])
    s.add('music',speaker*level,db=-33.5,pan=-.098,fade=.004)


def click(s,rng,at,vol):
    t=sound.clock(.097)
    pulse=(sound.air(rng,len(t),720,5830)+np.cos(2*np.pi*786*t))*np.exp(-108*t)
    s.add('foley',pulse,frame=at,fade=.00065,db=vol,pan=-.08)
    s.add('foley',pulse,frame=at,offset=1320,fade=.00065,db=vol-6,pan=-.08)


def design(s):
    import play
    skyline(s)
    rng=np.random.default_rng(5051)
    t=np.arange(s.samples)/sound.rate
    wind=(sound.air(rng,len(t),110,697)+.27*sound.air(rng,len(t),1350,4710))
    wind*=.7+.21*np.sin(1.02*t)+.125*np.sin(2.18*t)
    s.add("atmosphere",wind,db=-46.2,pan=.2,fade=.09)
    s.fx('traffic',seconds=len(t)/sound.rate,db=-49,pan=.09)
    for f,who,side in footsteps.contacts({'G':play.curves['G'][:,play.columns.index('walk')]}):
        s.add('foley',footsteps.shoe(rng,who),frame=round(f),db=-35,pan=-.17)
    for frame,level,length in ((22,-36,.42),('cue.neat.start',-39,.32),('moment.slide-13',-35,.4),
                               ('moment.lift-6',-38,.31),('shot.bank.start',-35,.43),
                               ('shot.message.start',-36,.49)):
        s.fx("cloth",frame,db=level,seconds=length)
    for frame,level in ((16,-32),('moment.slide',-34)):
        t=sound.clock(.27)
        glass=sum(np.sin(2*np.pi*hz*t)*np.exp(-decay*t)*amp
                  for hz,decay,amp in [(1557,19,1),(3543,25,.41),(323,59,1.8)])
        s.add('foley',glass,frame=frame,fade=.001,db=level)
    hit=when('moment.pop')
    bang=sound.raw(marv_pistol.SOUND)[31*sound.spf:48*sound.spf]
    s.add('foley',bang,frame=hit,db=-23.85,pan=.118,fade=.0003)
    t=sound.clock(.38)
    pressure=np.sin(2*np.pi*(612*t-1360*t*t))*np.exp(-23*t)
    s.add('foley',pressure,frame=hit+1,fade=.002,db=-30,pan=.21)
    s.add('atmosphere',sound.filt(bang,[140,1580]),frame=hit+4,db=-39.5,pan=.33)
    fizz=sound.air(rng,len(t),2000,9300)*np.exp(-5*t)
    s.add("foley",fizz,frame=hit+2,db=-37,pan=.27)
    for i in (13,15,18):
        s.fx("paper",hit+i,seconds=.34,db=-35,pan=(17-i)*.078)
    s.fx("cloth",hit+14,db=-29,seconds=.32)
    s.stems['foley'][:]=.52*np.tanh(s.stems['foley']/.52)
    click(s,rng,'moment.press-3',-32)
    click(s,rng,'moment.release+1',-33)
    click(s,rng,'moment.reply-3',-32)
