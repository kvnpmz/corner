"""‘House Money’ • swung sixteenths, clavinet, rim, kick and round bass at 108."""
import numpy as np
import sound
from blocking import HITS,DOWN,SLAP,DROP

GAIN=4.0
def process(event,x):
    if event['id'] not in ('what','card','budget'):
        return sound.speech(x)
    t=np.arange(len(x))/48000
    edge=.28-t if event['id']=='budget' else t-t[-1]+.29
    y=(x+.67*sound.filt(x,[2500,7900]))*(1+1.3*np.clip(edge*9,0,1))
    return sound.speech(y)

def levels(event):
    return dict(db={'clap':-14.3,'budget':-19,'wow':-16.7}.get(event['id'],-18.2),pan={'M':.065,'I':-.07,'G':0}[event['speaker']],fade=.0008)
def reflection(session,event,x):
    if event['id']=='clap':return
    for lag,pan in [(1870,.31),(3235,-.28)]:
        session.add('atmosphere',sound.filt(x,3150,'lowpass'),line=event['id'],offset=lag,db=-40 if event['id']!='wow' else -36,pan=pan)

def design(session):
    rand=np.random.default_rng(486)
    rate=48000
    def clock(d):return np.arange(int(rate*d))/rate
    def noise(t,lo,hi):return sound.filt(rand.normal(size=len(t)),[lo,hi])
    def sine(t,h):return np.sin(2*np.pi*t*h)
    def hit(pitch,body=.15):
        t=clock(.145)
        a=noise(t,860,7320)
        snap=(a+body*sine(t,pitch))*np.exp(-t*52)
        return snap+.54*np.roll(snap,147)+.29*np.roll(snap,515)+noise(t,600,3400)*.13*np.exp(-t*16)
    def fx(f,x,level,pan=0):
        session.add('foley',x,frame=f,db=level,pan=pan,fade=.00064)
    for k,beats in HITS.items():
        for i,f in enumerate(beats):
            # Preserve the full transient at the cut.
            x=hit({'I':660,'M':490,'G':610}[k]+i*7,.36)
            fx(f,x,(-23 if f>=1600 else -30 if f>=985 else -28)-rand.random()*1.5,dict(G=0,M=.22,I=-.36)[k])
    fx(SLAP,hit(252,.92),-22,.24)
    t=clock(.387)
    for f in [DROP,DOWN]:
        fx(f,(sine(t,1472)+.31*sine(t,2760)+.48*sine(t,1990))*np.exp(-t*17)+noise(t,104,780)*np.exp(-t*77)*12,-32 if f==DOWN else -37,-.23)
    for f,d,lo,hi,db in [(777,.83,900,5100,-35),(825,.62,160,1400,-35),(1209,.92,220,1400,-36),(1253,.39,113,740,-31),(1277,1.26,240,2300,-34),(1361,.58,1870,7630,-32),(1455,.85,1700,5900,-38),(1509,.67,110,1100,-30),(1567,.8,340,2200,-30)]:
        t=clock(d)
        fx(f,noise(t,lo,hi)*np.sin(np.pi*t/d)**2*(1+.21*sine(t,26)),db,-.17 if f<900 else .17)
    # Small club, diffuse air and asynchronous audience applause.
    for side in [-1,1]:
        t=clock(session.samples/rate-64/30)
        floor=noise(t,160,800)+.24*noise(t,1800,3700)
        session.add('atmosphere',floor*(1+.23*sine(t,.45))*(1-.79*np.clip((t-46)/6,0,1)),frame=64,db=-44,pan=.68*side)
    for a,b,n,lvl in [(64,167,28,-42),(DROP,935,284,-40),(935,1105,96,-45),(1105,1613,79,-47)]:
        for f in rand.integers(a,b,n):
            session.add('atmosphere',hit(rand.integers(310,870)),frame=int(f),db=lvl-rand.uniform(0,4)-9*(f-a)/(b-a),pan=rand.uniform(-.8,.8),offset=int(rand.integers(960)),fade=.001)
    for i in range(16):
        t=clock(rand.uniform(.4,1.5))
        chant=rand.uniform(221,498)
        session.add('atmosphere',(sine(t,chant+37*np.sin(t*3))+.56*noise(t,251,1532))*np.sin(np.pi*t/t[-1])**2,frame=DROP+int(rand.integers(0,26)),pan=rand.uniform(-.62,.62),db=-43)
    def note(beat,x,vol,pan=0):
        start=64*1600+round(rate*beat*5/9)
        if start>=session.samples:return
        session.add('music',x,offset=start,db=vol,pan=pan,fade=.002)
    chords=[[50,57,60,65,69],[48,55,58,62,67],[43,50,57,58,65],[45,52,55,61,65]]
    for j in range(82):
        b=j-2
        ch=chords[(b//4)%4]
        # The shorter vault question leaves six more frames before the answer.
        # Hold the same music dip across that pause.
        speak=any(ev['start']-9<=64+j*50/3<=ev['end']+(7 if ev['id']=='vault' else 1)
                  for ev in session.events)
        level=(-5 if speak else 0)-max(j-73,0)*1.6
        if j in (40,41):continue
        if j<34 or j>=42:
            if b%4 in (0,2,3):
                t=clock(.41)
                note(j,sine(t,47+92*np.exp(-t*29))*np.exp(-11*t)+.2*noise(t,565,3414)*np.exp(-t*92),-32+level+(5 if j==42 else 0))
            for step in ([0,.78] if b%4==0 else [.52] if b%4==1 else [0] if b%4==2 else [.27,.77]):
                root=ch[0]-12+(7 if step==.52 else 12 if step>.6 else 0)
                t=clock(.235 if step else .37)
                u=t*440*2**((root-69)/12)
                note(j+step,(sine(u,1)+.39*sine(u,2)+.19*sine(u,3))*np.exp(-t*5),-34+level)
            if b%2==1:note(j,hit(230,.86),-36+level,-.11)
        if b%4 in (0,1,3) and j<78:
            t=clock(.468)
            key=sum(sine(t*440*2**((m-69)/12),1+.0017*sine(t,4)) for m in ch[1:])
            note(j+(.54 if b%4!=3 else .27),np.tanh(key)*np.exp(-t*6),-36+level,.23)
        for i in [0,.55]:
            t=clock(.14)
            note(j+i,noise(t,5308,12700)*np.exp(-t*(25 if i else 55)),-43+level,-.26)
    t=clock(1.6)
    note(42,(sine(t,38+43*np.exp(-t*8))+.31*sine(t,76))*np.exp(-t*2),-27)

    # Carve space at the soft consonants, with a smooth way back into the groove.
    for line in session.events:
        if line['id'] not in ('budget','what','card'):continue
        a,b=line['startSample'],line['endSample']
        t=np.arange(a-6720,b+11520)
        env=np.clip(np.minimum((t-a+6720)/6720,(b+11520-t)/11520),0,1)
        for name in ['music','atmosphere']:
            session.stems[name][t]*=(1-.92*env[:,None])
