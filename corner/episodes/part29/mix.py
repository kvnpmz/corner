"""A very small office. The only sounds with a rhythm are his shoes and the clock."""
import numpy as np
import sound
import footsteps
from directions import when

GAIN=0.
R=sound.rate

def timebase(seconds):
    return np.arange(round(R*seconds))/R

def knock(rng,hz,seconds=.18):
    t=timebase(seconds)
    pressure=np.exp(-6*t/seconds)
    grain=sound.filt(rng.standard_normal(len(t)),[hz*.65,hz*1.4])
    return pressure*(.27*np.sin(2*np.pi*hz*t)+sound.norm(grain,-3)+
                     .25*np.exp(-98*t)*rng.standard_normal(len(t)))

def drag(rng):
    t=timebase(1.39)
    rough=sound.filt(rng.standard_normal(len(t)),[88,413])
    u=np.sin(np.pi*t/1.39)
    grain=np.interp(t,t[::850],rng.uniform(.6,1.4,len(t[::850])))
    rattle=.65+.29*np.sin(26*t-3.3*np.sin(t*5))
    bark=np.sin(2*np.pi*294*t+21*np.sin(15*t)+.67*np.sin(68*t))
    return u**1.8*grain*rattle*sound.norm(rough,-5)+.36*bark*np.exp(-42*(t-.43)**2)

def chair(session,rng,start):
    session.add('foley',knock(rng,145,.23),frame=start+17,db=-37,pan=-.15)
    session.add('foley',drag(rng),frame=start+26,db=-34,pan=-.23)
    session.add('foley',knock(rng,233,.17),frame=start+64,db=-38,pan=-.28)

def tick(session,rng,f):
    session.add('foley',knock(rng,1640,.068),frame=f,db=-30,fade=.001)
    session.add('foley',knock(rng,510,.105),frame=f+2,db=-34,fade=.002)

def air(session,rng):
    t=np.arange(session.samples)/R
    air=sound.filt(rng.standard_normal(len(t)),[106,638])
    air=sound.norm(air,-3)+.17*np.sin(2*np.pi*119.8*t)+.074*np.sin(2*np.pi*239.9*t)
    session.add('atmosphere',air,db=-48,fade=.12)

def paper(rng,duration):
    t=timebase(duration)
    base=sound.filt(rng.standard_normal(t.size),[420,5800])
    fold=sound.filt(rng.standard_normal(t.size),[233,890])
    env=np.interp(t,t[::430],rng.random(len(t[::430]))**2)
    return (base*.42+fold)*env*np.sin(np.pi*t/duration)**2

def levels(event):
    return dict(pan=-.065 if event['speaker']=='M' else .065)

def reflection(session,event,x):
    for delta,gain,pan in ((.032,-42,-.43),(.056,-46,.51),(.088,-49,-.28)):
        session.add('atmosphere',sound.filt(x,[145,2870]),line=event['id'],offset=int(R*delta),
                    db=gain,pan=pan,fade=.004)

def design(session):
    import play
    rng=np.random.default_rng(2907)
    air(session,rng)
    session.add('foley',knock(rng,327),frame=0,db=-29,pan=.18,fade=.002)
    t=timebase(.83)
    hinge=np.sin(2*np.pi*177*t+9*np.sin(11*t)+.37*np.sin(t*27))
    session.add('foley',hinge*sound.filt(rng.standard_normal(t.size),[25,137])*np.sin(np.pi*t/.83),
                frame=1,db=-40,pan=.17)
    session.add('foley',knock(rng,121,.23),frame=25,db=-36,pan=.27)
    for f,k,side in footsteps.contacts({'G':play.curves['G'][:,play.columns.index('walk')]}):
        session.add('foley',footsteps.shoe(rng,k),frame=round(f),db=-35,pan=.085,fade=.003)
    for stamp,dur,level in [('line.company.start+1',.39,-42),('line.sheet.start+8',.51,-37),
                            ('line.honest.start+3',.53,-39),('line.hazard.start-4',.27,-42),
                            ('line.federal.start+6',.52,-39),('line.deleting.start-5',.4,-37),
                            ('line.cant.start',.23,-39)]:
        session.add('foley',paper(rng,dur),frame=when(stamp),db=level,pan=.11)
    session.add('foley',knock(rng,132),frame=when('line.cant.start+5'),db=-35,pan=-.12)
    chair(session,rng,when('line.why.end+2'))
    tick(session,rng,when('line.traffic.end+39'))
