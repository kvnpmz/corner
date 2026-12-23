"""Stage playback from the two Corner records, in stereo at the rail."""
from pathlib import Path
import json
import subprocess
import numpy as np
import sound
from blocking import HITS,DOWN,DROP

GAIN=4.45
# Keep the EQ and the music dip on the original vowel as the sh comes in earlier.
BUDGET_LEAD=2880
def process(event,x):
    if event['id'] not in ('card','budget'):
        return sound.speech(x)
    lead=BUDGET_LEAD if event['id']=='budget' else 0
    t=(np.arange(len(x))-lead)/48000
    edge=.28-t if event['id']=='budget' else t-t[-1]+.29
    y=(x+.67*sound.filt(x,[2500,7900]))*(1+1.3*np.clip(edge*9,0,1))
    return sound.speech(y)

def levels(event):
    return dict(db={'clap':-14.3,'budget':-19,'wow':-16.7,'what':-17.05,'tuition':-18.0}.get(event['id'],-18.0),pan={'M':.065,'I':-.07,'G':0}[event['speaker']],fade=.0008)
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
    t=clock(.387)
    for f in [DROP,DOWN]:
        fx(f,(sine(t,1472)+.31*sine(t,2760)+.48*sine(t,1990))*np.exp(-t*17)+noise(t,104,780)*np.exp(-t*77)*12,-32 if f==DOWN else -37,-.23)
    for f,d,lo,hi,db in [(777,.83,900,5100,-35),(825,.62,160,1400,-35),(1209,.92,220,1400,-36),(1253,.39,113,740,-31),(1277,1.26,240,2300,-34),(1361,.58,1870,7630,-32),(1455,.85,1700,5900,-38),(1509,.67,110,1100,-31),(1533,.78,210,1800,-31)]:
        t=clock(d)
        fx(f,noise(t,lo,hi)*np.sin(np.pi*t/d)**2*(1+.21*sine(t,26)),db,-.17 if f<900 else .17)
    # Small club, diffuse air and asynchronous audience applause.
    for side in [-1,1]:
        t=clock(session.samples/rate-64/30)
        floor=noise(t,160,800)+.24*noise(t,1800,3700)
        session.add('atmosphere',floor*(1+.23*sine(t,.45))*(1-.79*np.clip((t-46)/6,0,1)),frame=64,db=-48,pan=.68*side)
    # Fade diffuse air out of the spin. Only the record plays through the turn.
    t=np.arange(587*1600,764*1600)/1600
    session.stems['atmosphere'][587*1600:764*1600]*=np.clip((618-t)/31,0,1)[:,None]
    for a,b,n,lvl in [(64,167,28,-42),(DROP,935,241,-42),(935,1105,88,-46),(1105,1533,63,-48)]:
        for f in rand.integers(a,b,n):
            session.add('atmosphere',sound.filt(hit(rand.integers(310,870)),3700,'lowpass'),frame=int(f),db=lvl-rand.uniform(0,4)-9*(f-a)/(b-a),pan=rand.uniform(-.8,.8),offset=int(rand.integers(960)),fade=.001)
    for i in range(16):
        t=clock(rand.uniform(.4,1.5))
        chant=rand.uniform(221,498)
        session.add('atmosphere',(sine(t,chant+37*np.sin(t*3))+.56*noise(t,251,1532))*np.sin(np.pi*t/t[-1])**2,frame=DROP+int(rand.integers(0,26)),pan=rand.uniform(-.62,.62),db=-43)
    stage_music(session)


def record(name):
    root=Path(__file__).parent/'media'
    asset=root/name
    info=json.loads((root/'manifest.json').read_text())['files'][name]
    assert sound.digest(asset)==info['sha256']
    args=['ffmpeg','-v','error','-xerror','-threads','1','-i',asset,
          '-ac','2','-ar','48000','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(args),'<f').reshape(-1,2)


def stage_music(session):
    # Stay clear of the hook. The rail lights come on with the first beat.
    start=64*1600
    landing=DROP*1600
    bed=session.stems['music']
    def curve(frames,points):
        phase=np.interp(frames,[k[0] for k in points],range(len(points)))
        i=np.minimum(phase.astype(int),len(points)-2)
        u=phase-i
        y=np.array([k[1] for k in points])
        return (y[i]+(y[i+1]-y[i])*u*u*(3-2*u))[:,None]

    # 118 bpm. Bring the melodic midrange forward on a phone speaker.
    a=record('neon_drive_bed.wav')[:landing-start]
    f=(np.arange(len(a))+start)/1600
    a=a+.93*sound.filt(a,[245,3150])
    thin=curve(f,[(598,0),(664,.46),(712,1)])
    turn=sound.filt(a,[175,2390])
    a=a*(1-thin)+turn*thin*1.36
    a*=curve(f,[(64,0),(64.22,1),(90,1),(202,.96),(600,1),
                (670,1.07),(725,1.23),(749,.75),(759,0)])
    bed[start:landing]=sound.norm(a,-28.35)

    # Cue 19.258 s, the kick that opens the first full 100 bpm phrase.
    # The two records meet across a brief break, with no overlapping beats.
    j=round(19.258*48000)
    b=record('skyline_car_song.mp3')[j:j+len(bed)-landing]
    f=np.arange(len(b))/1600+DROP
    b=sound.filt(b,[34,9650])
    b+=.28*sound.filt(b,[265,2250])
    b=sound.norm(b,-29.05)
    b*=curve(f,[(764,0),(764.09,1.4),(823,1.22),(920,1.07),(965,.93),
                (1211,.92),(1388,.87),(1470,.87),(1540,.71),(1608,.58),(1635,.34),(1686,.17),(1687,0)])
    bed[landing:]=b

    # Ride both channels together. Let small gaps between lines breathe gently.
    gain=np.ones((len(bed),1))
    for line in session.events[1:]:
        a,b=line['startSample'],line['endSample']
        if line['id']=='budget':a+=BUDGET_LEAD
        start=a-11520
        end=min(len(bed),b+18240)
        depth={'what':.26,'card':.14,'budget':.32,'tuition':.52}.get(line['id'],.42)
        ramp=curve(np.arange(start,end),[(start,1),(a,depth),(b,depth),(end,1)])
        gain[start:end]=np.minimum(gain[start:end],ramp)
    bed*=gain
