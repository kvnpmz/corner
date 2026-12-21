"""Standing Anywhere • original miniature for taps, muted bass, plucked glass and roads."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import sosfiltfilt,butter
import sound,marv_pistol
from sound import rate,spf,filt
import blocking as b

GAIN=1.38
def levels(e):
    return dict(db={'whatever':-14.1,'call':-19.5,'send':-16.75,'drive':-16.75,'typing':-16.75,'threat':-16.75,'again':-18,'foryou':-17}.get(e['id'],-17.45),
                pan=0 if not e['start'] else .052 if e['speaker']=='G' else -.035)
def process(e,x):
    y=sound.speech(x)
    if e['speaker']=='S':
        filtphone=butter(3,[390,4170],btype='bandpass',fs=rate,output='sos')
        y=sosfiltfilt(filtphone,np.tanh(2*sosfiltfilt(filtphone,y)))
    return y
def reflection(session,e,x):
    if not e['start']:return
    alley=b.ALLEY<=e['start']<b.ARRIVE
    for i,d in enumerate([872,1638,2891] if alley else [1542,3327]):
        session.add('atmosphere',filt(x,[270,3300]),line=e['id'],offset=d,db=(-37 if alley else -44)-5*i,pan=(-1)**i*.32)

def clock(d):return np.arange(round(d*rate))/rate
tau=2*np.pi
def tone(hz,d,decay=6,bend=0,partials=(1,.18,.04)):
    t=clock(d)
    phase=tau*(hz*t+bend*t*t/2)
    return np.exp(-decay*t/d)*sum(v*np.sin(i*phase) for i,v in enumerate(partials,1))
def design(session):
    rng=np.random.default_rng(20394)
    def hiss(d,l,h):return filt(rng.normal(size=round(rate*d)),[l,h])
    def put(f,y,db,pan=0,fade=.002,stem='foley'):
        if stem=="atmosphere":db-=3.6
        session.add(stem,y,frame=int(f),db=db,pan=pan,fade=fade)
    def tick(f,hz,db,p=0,d=.065):
        put(f,tone(hz,d,8,bend=-hz*3)+hiss(d,650,6200)*np.exp(-83*clock(d)),db,p,.00065)
    def swish(f,d,db,p=0,band=(240,5700)):
        put(f,hiss(d,*band)*np.sin(np.pi*clock(d)/d)**2,db,p)
    def bell(f,hz,db,p=0,d=.68):
        y=tone(hz,d,4)+.33*tone(2.71*hz,d,7)+.24*tone(hz*1.02,d,3)
        put(f,y,db,p,.001)
    def air(f,end,db,l,h):
        d=(end-f)/30;t=clock(d)
        for side in [-1,1]:
            put(f,hiss(d,l,h)*(.92+.14*np.sin(3*t+side)+.09*np.cos(7*t)),db-4,.62*side,.054,'atmosphere')
    air(64,b.ALLEY,-30,72,880);air(64,b.ALLEY,-38,540,3450)
    bell(65,634,-29,-.47,1.46);bell(75,638,-33,-.44)
    bell(88,1513,-32,.38,.42);bell(92,1513,-32,.44,.49)
    for i in range(3):
        for f in range(65+i*6,320,13+i):
            tick(f,137+33*i,-39+rng.normal(),.39*(i-1))
            swish(f,.105,-46,.35*(i-1))
    swish(80,.9,-33,-.25)
    t=clock(2.9)
    put(154,np.sin(np.pi*t/2.9)**2*(tone(144,2.9,.2,-23,(1,.64,.65,.8,.28))+.84*hiss(2.9,470,1900)),-32,.36,.01,'atmosphere')
    swish(261,1.9,-32,.38,(87,1270))
    air(b.ALLEY,b.ARRIVE,-36,71,476)
    put(b.ALLEY,tone(94,479/30,.05,0,(1,.42,.18,.03,.08)),-42,-.22,.09,'atmosphere')
    for f in [333,409,543,666,681,743,779]:
        put(f,tone(915,.114,6,3841),-44,-.48)
    bell(336,782,-33,-.1,.22);bell(339,1193,-34,-.09,.19)
    for f in (570,574):
        put(f,tone(160,.113,.3,26,(1,.6,.32,.38,.12)),-30,-.09,.014)
    air(b.ARRIVE,1512,-29,54,625);air(805,1715,-39,510,3520)
    for f in b.PASS+[818,967,1052,1160,1294,1407]:
        heavy=f in b.PASS
        d=1.88 if heavy else 1.22;t=clock(d)
        v=(t/d-.5)*2
        body=hiss(d,45,244)+.076*tone(78,d,.1,-13,(1,.63,.46,.36,.12,.2))
        tyre=hiss(d,440,4160)
        w=np.sin(np.pi*t/d)**2
        y=w*(body+.17*tyre*(.47+.85*np.exp(-v*v*10)))
        put(f-round(15*d),np.column_stack((y*(1-.64*v),y*(1+.64*v))),-25.8 if heavy else -32,.09,.01,'atmosphere')
    put(805,tone(121,1.31,1,-53,(1,.48,.21,.51)),-29,.2)
    swish(807,1.3,-32,.24,(83,1243))
    for f,h in [(843,244),(847,118),(861,97),(870,116),(877,78)]:
        tick(f,h,-27,.13,.19)
    for a,z in [(64,326),(326,805),(842,1715)]:
        for f in range(a,z,16):
            tick(f,538 if ((f-a)//16)%2 else 414,-37 if f>=1500 else -41,.24)
    for a,z,n in [(64,325,1),(411,794,2),(885,b.DOTS,3)]:
        for j,f in enumerate(range(a,z-6,7)):
            if not j%4 or (n>1 and j%4==2):
                hz=[82.41,98,110,73.42][j//4%4]
                put(f,tone(hz,.3,6,-13,(1,.39,.13,.18)),-34.5,.04,.003,'music')
            if j%4 in (1,3):
                put(f,tone([329.63,392,493.88,369.99][j//2%4],.18,6,0,(1,.09,.25)),-41,-.22,.003,'music')
            if n==3:put(f,hiss(.062,4000,7600)*np.exp(-clock(.062)*98),-44,.28,.001,'music')
    session.stems['music'][b.DOTS*spf:]=0
    for a,z in [(64,336),(929,1029)]:
        for f in range(a,z):
            if abs(np.sin(.91*f))>.90:tick(f,rng.uniform(680,890),-43,-.12,.039)
    tick(453,664,-35);put(1029,tone(453,.22,4,2403),-34)
    tick(b.K,482,-35)
    swish(1369,.42,-32);tick(1399,172,-27,-.38);swish(1398,.3,-31,-.3)
    swish(1405,.32,-32)
    hz,cue=wavfile.read(marv_pistol.SOUND)
    assert hz==rate and cue.shape==(84*spf,2)
    # Tame the top octave of the transient without moving the flash or the report.
    cue=sosfiltfilt(butter(3,14000,fs=rate,output="sos"),cue.astype(float)/32768,axis=0)
    put(b.START,cue,-23.6,0,1/rate)
    swish(b.FLASH+1,.37,-30,-.26,(2300,9400))
    for i in range(24):tick(b.FLASH+2+int(rng.uniform(0,18)),rng.uniform(1550,4100),-42+rng.normal(),rng.uniform(-.58,.16))
    for f in [1454,1500,1510,1584,1596,1631]:swish(f,.24,-36)
    swish(1517,.74,-37,0,(390,1470))
    for start in range(b.RING,1715,49):
        for dt,hz in [(0,659),(5,988),(9,784),(17,1175),(22,1047),(29,784)]:
            f=start+dt
            if f<1715:
                x=tone(hz,.37,3.6,10,(1,.27,.17,.071))+.3*tone(1.009*hz,.37,3)
                put(f,x,-33 if 1636<=f<=1671 else -29.5,.19,.002)
    # Give the short consonants room over traffic, with a gentle four-frame lead.
    for e in session.events:
        if e['id'] not in {'send','drive','typing','threat'}:continue
        a=e['startSample']-6400;z=e['endSample']+6400
        x=np.arange(z-a)
        duck=1-.565*np.sin(.5*np.pi*np.clip(np.minimum(x,len(x)-1-x)/6400,0,1))**2
        for k in ('music','atmosphere','foley'):session.stems[k][a:z]*=duck[:,None]
