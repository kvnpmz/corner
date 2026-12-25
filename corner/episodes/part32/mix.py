"""One close receiver and a stone nave. The little red on-air lamp never goes dark."""
import numpy as np
from scipy.signal import fftconvolve
from directions import when
import sound, footsteps

GAIN=0.0
R=48000
def span(t):
    return np.arange(int(R*t))/R

def levels(e):
    return dict(pan=.035 if e['speaker']=='G' else -.035)

def process(e,x):
    x=sound.speech(x)
    if e['speaker']=='M':
        return x
    # Mild speaker presence even as Gus turns to murmur into the radio.
    return .84*x+.22*sound.filt(x,[560,3350])

def reflection(session,e,x):
    if e['speaker']!='G':
        return
    rng=np.random.default_rng(12321)
    t=span(1.46)
    for side in (-1,1):
        echo=sound.filt(rng.normal(size=len(t)),[155,3730])*np.exp(-5.45*t)*.024
        echo[:1700]=0
        for delay,a in [(.031,.74),(.063,.52),(.109,.31),(.165,.22)]:
            echo[round((delay+rng.uniform(-.006,.006))*R)]+=a
        wet=fftconvolve(x,echo)
        session.add('atmosphere',wet,line=e['id'],db=(-36 if e['id'] in ['punctual','radio','lies','tow'] else -39),pan=side*.76)

def design(session):
    rng=np.random.default_rng(823)
    def noise(t,l,h):
        return sound.filt(rng.normal(size=len(t)),[l,h])
    def place(x,f,db,pan=.0,fade=.004):
        session.add('foley',x,frame=f,db=db,pan=pan,fade=fade)
    def thud(f,db,pitch,pan):
        t=span(.34)
        place((noise(t,180,2880)*1.42*np.exp(-53*t)+
               .42*np.sin(6.283*pitch*t)*np.exp(-25*t)+noise(t,75,240)*np.exp(-10*t)),f,db,pan,.001)
    def brush(f,sec,db,pan=0):
        t=span(sec)
        place((noise(t,430,4070)+noise(t,140,430)*1.4)*np.sin(np.pi*t/sec)**1.3*
             (.62+.19*np.sin(89*t)+.18*np.sin(53*t)),f,db,pan,.013)
    room=np.arange(session.samples)
    session.add('atmosphere',noise(room,88,633),db=-49,pan=.18,fade=.11)
    session.add('atmosphere',noise(room,355,2901),db=-61,pan=-.27,fade=.16)
    for first,last in [('alive','alive'),('partners','partners'),('personal','personal'),('offer','offer'),('two','two'),('demonstration','demonstration')]:
        f=when('shot.'+first+'.start')
        t=span((when('shot.'+last+'.end')-f)/30+.10)
        motor=np.sin(2*np.pi*(107*t+.12*np.sin(7*t)))+.25*np.sin(2*np.pi*214*t)
        session.add('atmosphere',noise(t,81,439)*3+motor*.096,frame=f-1,db=-42,pan=-.14,fade=.093)
        session.add('atmosphere',noise(t,800,2637),frame=f-1,db=-56,pan=.19,fade=.08)
    # One toll already decaying in the rafters.
    t=span(3.26)
    tone=sum(a*np.sin(2*np.pi*hz*t)*np.exp(-t*q) for a,hz,q in
             [(1,194,.88),(.64,389,1.2),(.42,471,1.46),(.38,777,1.72),(.35,782,1.81),(.18,1162,2.1)])
    session.add('atmosphere',tone,db=-43,pan=.16,fade=.015)
    snap=when('moment.snap')
    brush(snap-10,.35,-37,.1)
    thud(snap,-31,188,.09)
    click=when('moment.click')
    thud(click,-35,786,-.25)
    thud(click+2,-42,555,-.22)
    brush(when('cue.lower.start'),.54,-39,.07)
    pop=when('moment.pop')
    for i in range(2):
        t=span(.38)
        creak=np.sin(6.283*(213*t+97*t*t)+2.62*np.sin(37*t)+np.sin(103*t))
        place((creak+.7*noise(t,410,1622))*np.sin(8.2*t)**2,pop+4+4*i,-39-2*i,.1-i*.4)
        brush(pop+i*5,.5,-35,.29-i*.45)
        for j in range(7):
            place(footsteps.shoe(rng,'AB'[i],frequency=158+i*35),pop+13+i*5+j*7+(j%3),
                  -36-max(j-2,0)*3.3,.19+.062*j)
    thud(pop+67,-38,129,.48)
    brush(when('line.veto.start+25'),.57,-45,.09)
    brush(when('line.prayer.start-18'),.45,-47)
    brush(when('shot.poet.start+5'),.39,-45)
