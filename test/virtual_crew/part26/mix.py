"""Corner sound stage. Brass up front. The owner's music starts on the pull-off.
Foley and motor adapted from the series' car and bus sound design (17, 18, 20)."""
import numpy as np
import sound
from sound import filt, norm, rate, spf
from cases import TICKS, BACK, SNAP
from directions import when
from blocking import IGNITION, AWAY, DIME, GRIN, WIDE, EXIT_TRACK
TAU = 2*np.pi
GAIN = 1.55


def levels(event):
    name=event['id']
    db={'charge':-17.2,'bet':-17.2,'reply':-19.2,'wellness':-17.75,'hours':-18.9}.get(name,-18.65)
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

    # Keep the opening ambience and the original random sequence for the catches.
    air_length=1429*spf
    t=np.arange(air_length)/rate
    for side in [-1,1]:
        breeze=noise(rng,t,92,410)+.37*noise(rng,t,451,2380)+.063*noise(rng,t,2810,6500)
        air=breeze*(.95+.13*wave(t,.23+.05*side)+.055*wave(t,.61))
        air=np.pad(air,(0,session.samples-air_length),mode='reflect')
        session.add('atmosphere',air,db=-41.2,pan=side*.57,fade=.061)
    for f in [74,512,701,1036]:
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
    for f,pan in zip([when('cue.pop1.peak-2'),when('cue.pop2.peak-2')],[-.24,.24]):
        hit(f,554,.033,-25,pan)
        hit(f,2133,.019,-29,pan,7200,261)
    brush(500,.53,-35)
    brush(564,.41,-40)
    brush(577,1.48,-38,1130)
    hit(625,182,.048,-30)
    hit(626,854,.02,-34)
    brush(1067,.79,-36)
    hit(1095,368,.032,-32)
    brush(1184,.8,-44,2070)
    hit(1207,229,.039,-34)
    hit(1208,784,.016,-39)
    brush(1231,.45,-36)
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
    # Fire as Marv takes the wheel. Launch at the plate cut. On "dime"
    # the revs dip and catch again as we track alongside the rear wheel.
    hz=np.interp(f,[IGNITION,IGNITION+5,AWAY-3,AWAY,AWAY+18,AWAY+64,DIME-11,DIME-2,
                    DIME+5,DIME+17,GRIN,GRIN+40,WIDE,1533],
                   [19,47,65,45,62,90,104,68,61,72,78,81,86,91])
    phase=TAU*np.cumsum(hz+.59*wave(t,1.53)+.36*wave(t,4.3))/rate
    motor=sum(a*np.sin(phase*k+.16*wave(t,k*.45)) for a,k in zip(
         [.32,.81,.47,.42,.3,.16,.13,.09],[1,2,3,4,6,9,11,15]))
    grit=.22*noise(rng,t,78,360)+.076*noise(rng,t,530,2300)
    gain=np.interp(f,[IGNITION,IGNITION+7,IGNITION+10,AWAY,AWAY+15,AWAY+32,AWAY+61,
                      DIME-17,DIME-4,DIME,DIME+5,DIME+9,DIME+14,DIME+18,GRIN,GRIN+4,
                      1487,1495,1503,WIDE+2,1532],
                     [.19,.74,1.10,.57,.94,.34,.32,.41,.18,.65,.59,.28,.41,.91,
                      .61,.25,.25,.13,.12,.47,.13])
    session.add('foley',(motor+grit)*gain,frame=IGNITION,db=-31.8,pan=.02,fade=.041)
    brush(AWAY,2.65,-42,1880)
    pull_off(session)
    # Let the street and motor recede with the coupe, past the last beat.
    tail=12*spf
    fade=np.cos(np.linspace(0,np.pi/2,tail))[:,None]**2
    for stem in ('foley','atmosphere'):
        session.stems[stem][-tail:]*=fade


def pull_off(session):
    """An unbroken stereo excerpt, ducked under the voice, then a short tail."""
    from scipy.io import wavfile
    hz,stereo=wavfile.read(EXIT_TRACK,mmap=True)
    assert hz==rate and stereo.shape[1]==2 and stereo.dtype==np.int16
    size=session.samples-AWAY*spf
    excerpt=stereo.astype(float)/32768.
    assert len(excerpt)==size
    # Keep the motor's low register clear.
    excerpt=filt(excerpt,135,'highpass')
    # Preserve the first attack, leave space under the last word, then let
    # the last beat through only when Gus has finished.
    f=AWAY+np.arange(size)/spf
    gain=np.interp(f,[AWAY,AWAY+14,1312,1360,1377,DIME-13,DIME+13,GRIN,1445,1486,1496,1503,1511,1516,1520,1525,1533],
                     [1.16,1.12,.54,.52,.40,.36,.31,.53,.56,.6,.35,.35,1.06,.82,.63,.112,0])
    session.add('music',excerpt*gain[:,None],frame=AWAY,db=-30.9,fade=.009)
