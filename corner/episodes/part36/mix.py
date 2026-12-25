"""Morning street through the casement. The flight amplifies every footfall."""
import numpy as np
import sound
from footsteps import shoe
from directions import when

GAIN=0.0
RATE=48000

def reflection(session, event, x):
    # Short early reflections from the plaster opposite the stairs.
    damp=sound.filt(x,[220,3700])
    for delay,pan,gain in [(1017,-.27,-42),(2052,.19,-45),(3371,-.14,-50)]:
        session.add('atmosphere',damp,line=event['id'],offset=delay,db=gain,pan=pan)

def design(session):
    rng=np.random.default_rng(3607)
    def noise(n,band):
        return sound.norm(sound.filt(rng.standard_normal(n),band),-6)
    def axis(sec):
        return np.arange(round(RATE*sec))/RATE
    def place(x,f,level,p=0,fade=.006):
        session.add('foley',x,frame=int(f),db=level,pan=p,fade=fade)
    # Passes in the street below. Keep the final quiet breath intact.
    air=noise(session.samples,[115,923])+.33*noise(session.samples,[1400,2690])
    session.add('atmosphere',air,db=-49,fade=.15)
    for frame in [71,504,973]:
        t=axis(6.4)
        u=t/6.4
        street=(noise(len(t),[65,355])+.29*noise(len(t),[378,1288])+
                .17*np.sin(2*np.pi*(147*t-2*t*t)))*np.sin(np.pi*u)**2
        session.add('atmosphere',street,frame=frame,db=-46,pan=-.21,fade=.24)
    # Six heels land in tight succession, then a weaker answering step.
    for n,f in enumerate([14,31,48,65,82,99,when('shot.pivot.start')+8,when('shot.pivot.start')+19,
                          when('shot.pivot.start')+30,when('shot.pivot.start')+41]):
        if f<121 and f>=when('shot.landing.start'): continue
        for i in range(6):
            step=shoe(rng,'A',frequency=132+13*i)
            session.add('foley',step,frame=f-1,offset=int(270+i*380+rng.integers(0,330)),
                        db=-36-i*.85-(3 if n%2 else 0),pan=(-1 if i%2==0 else 1)*.29,fade=.003)
        t=axis(.46)
        room=noise(len(t),[118,345])*np.exp(-9*t)
        session.add('atmosphere',room,frame=f+1,db=-43,pan=.04,fade=.022)
    # Skipping paper edge and the dry scuff of a moving carton.
    for f,level in [(when('shot.seized.start')+4,-34),(when('line.everything.end')-5,-38),
                    (when('moment.take')-15,-39)]:
        t=axis(.32)
        x=noise(len(t),[712,5940])*(.31+.68*np.sin(2*np.pi*(14*t+36*t*t))**4)
        place(x*np.sin(np.pi*t/.32)**2,f,level,.14)
    # Pulley under tension. A single stick and slip, outside the glass.
    t=axis(.71)
    cycles=np.cumsum(266+58*np.sin(t*5)+7*np.sin(86*t)+2*noise(len(t),[50,130]))/RATE
    fibre=(.49*np.sin(2*np.pi*cycles)+.32*np.sin(4*np.pi*cycles)+noise(len(t),[292,1170]))
    place(fibre*np.sin(np.pi*t/.71)**2*(.41+np.sin(87*t+2.4*np.sin(33*t))**2),
          when('word.proof.piano')-10,-37,-.18,.022)
    # Books shift inside the carton a fraction after it hits the palms.
    f=when('moment.take')
    t=axis(.366)
    weight=noise(len(t),[68,209])*np.exp(-17*t)+.75*noise(len(t),[345,1231])*np.exp(-44*t)
    place(weight,f,-25.5,0,.002)
    place(noise(len(t),[202,738])*np.exp(-21*t),f+3,-32,-.04,.004)
