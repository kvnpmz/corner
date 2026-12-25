"""Quiet courtyard, far traffic, two loose chair feet on kitchen tile."""
import numpy as np
import sound
from directions import when

R=48000
GAIN=0.

def levels(event):
    return dict(pan=-.042 if event['speaker']=='M' else .042,
                db={'regret':-18.4,'sorry':-20.,'happy':-18.7,'team':-18.9,'well':-18.7,'oh':-19.8}.get(event['id'],-18.))

def design(session):
    rng=np.random.default_rng(3303)
    def air(n,lo,hi):
        return sound.filt(rng.normal(size=n),[lo,hi])
    def bed(x,db,at=0,pan=0,fade=.1):
        session.add("atmosphere",x,frame=at,db=db,pan=pan,fade=fade)
    def spot(x,db,at,pan,fade=.003):
        session.add("foley",x,frame=at,db=db,pan=pan,fade=fade)
    def clock(sec):
        return np.arange(round(R*sec))/R
    # Keep the end of the code phrase clear of the morning traffic.
    room=.25+.75*np.clip((np.arange(session.samples)/R-2.12)/.9,0,1)
    bed(air(session.samples,80,560)*room,-49,pan=-.13)
    bed(air(session.samples,570,2580)*room,-59,pan=.14)
    t=clock(3.3)
    for start in [0,when("line.code.end")-3,when("line.happy.start")+17,when("line.eyes.start")]:
        # A scooter heard through the window. It passes into the distance.
        u=t-1.28
        ph=2*np.pi*(rng.uniform(118,154)*u-5.2*u**2+.43*np.sin(3*u))
        x=(air(len(t),120,740)+.105*np.sin(ph)+.034*np.sin(2*ph)+.018*np.sin(3*ph))
        bed(x/(1+(u*1.54)**2),-61 if start==0 else -43,start,-.19,.21)
    def scrape(at,length,base,db,pan,weight):
        t=clock(length/30)
        s=t/t[-1]
        p=2*np.pi*base*(t+.16*t*t+.0007*np.sin(t*53)+.0003*np.sin(t*139))
        wood=.46*np.sin(p)+.19*np.sin(1.97*p)+.16*np.sin(3.4*p)
        chatter=1+.18*np.sin(124*t)+.12*np.sin(192*t)
        texture=air(len(t),189,1290)*chatter+.066*air(len(t),1300,3150)
        drag=(texture+.27*wood)*np.sin(np.pi*s)**.65
        spot(drag,db,at,pan,.008)
        t=clock(.146)
        knock=(air(len(t),64,418)*2+.21*np.sin(2*np.pi*103*t)+.056*air(len(t),430,2600))*np.exp(-32*t)
        spot(knock,db-2,at+length,pan)
        # Jacket and kit settle after the seat stops.
        t=clock(.36)
        spot(air(len(t),285,2790)*np.sin(np.pi*t/.36)**1.7,db-7,at+weight,pan)
    for i,freq in enumerate([189,235]):
        pan=[-.2,.215][i]
        scrape(when("moment.off")+8+i*5,13,freq,-37-i,pan,8)
        scrape(when("moment.back")+7+i*3,8,freq*1.09,-32-i,pan,1)
    for cue in ["moment.off","moment.back"]:
        for i in (range(1) if cue=="moment.off" else range(4)):
            t=clock(.235)
            spot(air(len(t),290,1850)*np.sin(np.pi*t/t[-1])**2,-46,when(cue)+13*i,.17,.01)
