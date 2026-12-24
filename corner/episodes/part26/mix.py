"""Corner sound stage. Brass up front, a quiet street, no score.
Foley and motor adapted from the series' car and bus sound design (17, 18, 20)."""
import numpy as np
import sound
from sound import filt, norm, rate, spf
from cases import TICKS, BACK, CLICKS, SNAP
from blocking import IGNITION, AWAY
TAU = 2*np.pi
GAIN = 1.55


def levels(event):
    name=event['id']
    db={'charge':-17.2,'bet':-17.2,'reply':-18.5,'hours':-18.9}.get(name,-18.65)
    return dict(db=db, pan=0. if name=='hours' else -.055 if event['speaker']=='M' else .044)


def reflection(session,event,x):
    cabin=event['id']=='hours'
    for i,delay in enumerate((457,784) if cabin else (1776,3250)):
        session.add('atmosphere',filt(x,[250,3400]),line=event['id'],offset=delay,
                    db=(-39 if cabin else -44)-i*4,pan=(-1)**i*.4,fade=.003)


def clock(seconds):
    return np.arange(round(rate * seconds)) / rate


def wave(t, hz):
    return np.sin(TAU * t * hz)


def sweep(hz):
    return np.sin(TAU / rate * np.cumsum(hz))


def noise(rng, t, lo, hi):
    return norm(filt(rng.standard_normal(len(t)), [lo, hi]), 0)


def knock(rng, base, decay, top=3900):
    t = clock(4 * decay)
    body = sweep(base * (1 + .40 * np.exp(-t * 170))) + .48 * wave(t, 2.13 * base)
    return (body + .64 * noise(rng, t, base, top) * np.exp(-t * 3 / decay)) * np.exp(-t / decay)


def rustle(rng, seconds, lo, hi):
    t = clock(seconds)
    fold = np.interp(t, np.arange(0, seconds, .013), rng.uniform(.05, 1, len(np.arange(0, seconds, .013))))
    return noise(rng, t, lo, hi) * fold**2 * np.sin(np.pi * t / seconds)


def design(session):
    rng=np.random.default_rng(2608)
    def hit(frame,base,decay,db,pan=0,top=3900,offset=0):
        session.add('foley',knock(rng,base,decay,top),db=db,frame=frame,pan=pan,fade=.0008,offset=offset)
    def brush(frame,sec,db,hi=3550,pan=0):
        session.add('foley',rustle(rng,sec,245,hi),db=db,frame=frame,pan=pan,fade=.004)

    t=np.arange(session.samples)/rate
    for side in [-1,1]:
        breeze=noise(rng,t,92,410)+.37*noise(rng,t,451,2380)+.063*noise(rng,t,2810,6500)
        air=breeze*(.95+.13*wave(t,.23+.05*side)+.055*wave(t,.61))
        session.add('atmosphere',air,db=-41.2,pan=side*.57,fade=.061)
    for f in [74,512,701,944]:
        t=clock(2.78)
        body=noise(rng,t,62,306)+.25*noise(rng,t,440,1960)
        a=t/2.78
        driveby=body*np.sin(np.pi*a)**2
        session.add('atmosphere',np.stack([driveby*(1-a),driveby*a],1),frame=f,db=-40,fade=.02)
    for f in [13,32]:
        brush(max(0,f-10),.31,-39)
        hit(f,107,.053,-23,-.11)
        hit(f,487,.033,-31,.12,4200,350)
        hit(f+2,1755,.009,-35,.14)
    for f in [42,56]:
        hit(f,312,.022,-28,.15)
    brush(152,.62,-36)
    for f in TICKS:
        hit(f,rng.uniform(1330,1620),.009,rng.uniform(-32,-29),.03,6510)
        hit(f,601,.007,-38,.034,3100,290)
    brush(267,.25,-41)
    brush(317,.39,-37)
    hit(440,472,.023,-32,.16)
    hit(447,163,.046,-23,.16)
    hit(447,529,.022,-28,.2,2170,192)
    hit(BACK,753,.018,-26,-.11)
    hit(BACK,1576,.013,-30,-.11,4800,290)
    for f,pan in zip(CLICKS,[-.24,.24]):
        hit(f,554,.033,-25,pan)
        hit(f,2133,.019,-29,pan,7200,261)
    brush(500,.53,-35)
    brush(564,.41,-40)
    brush(577,1.48,-38,1130)
    hit(625,182,.048,-30)
    hit(626,854,.02,-34)
    brush(975,.79,-36)
    hit(1003,368,.032,-32)
    brush(1092,.8,-36)
    hit(1115,229,.039,-29)
    hit(1116,784,.016,-34)
    brush(1139,.45,-36)
    hit(SNAP,106,.073,-21)
    hit(SNAP,704,.038,-23,0,5500,150)
    hit(SNAP+1,1570,.015,-27)
    brush(SNAP+3,.605,-33,1460)
    hit(SNAP+18,91,.064,-26)
    hit(SNAP+20,317,.025,-31)
    # Starter relay and the little uneven churn before compression takes over.
    hit(IGNITION-4,729,.012,-38)
    for i in range(3):
        hit(IGNITION-3+2*i,102+i*13,.026,-39+2*i)
    t=clock(session.samples/rate-IGNITION/30)
    f=IGNITION+30*t
    hz=np.interp(f,[IGNITION,IGNITION+5,IGNITION+12,IGNITION+25,AWAY-1,AWAY+15,AWAY+45,AWAY+49,AWAY+88],
                 [19,41,69,37,34,54,93,66,105])
    phase=TAU*np.cumsum(hz+.59*wave(t,1.53)+.36*wave(t,4.3))/rate
    motor=sum(a*np.sin(phase*k+.16*wave(t,k*.45)) for a,k in zip(
         [.32,.81,.47,.42,.3,.16,.13,.09],[1,2,3,4,6,9,11,15]))
    grit=.22*noise(rng,t,78,360)+.076*noise(rng,t,530,2300)
    gain=np.interp(f,[IGNITION,IGNITION+8,IGNITION+12,IGNITION+28,AWAY-2,AWAY+14,AWAY+48,AWAY+83],
                    [.18,.59,1.57,.41,.4,.62,.51,.17])
    # Keep the first churn under the vowel, then let the motor bloom after the m.
    gain*=np.interp(f,[1311,1315,1319,1321,1326,1396,1405,1411,1418,1429],
                     [1.,.78,.35,.31,1.,1.,.46,.34,.95,1.])
    session.add('foley',(motor+grit)*gain,frame=IGNITION,db=-31.2,pan=.02,fade=.041)
    brush(AWAY,2.65,-42,1880)
