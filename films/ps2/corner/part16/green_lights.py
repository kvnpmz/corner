"""Every Light Is Green. Original instrumental for The Corner, Part 16.

96 BPM, B minor. All note numbers are MIDI pitches, all durations in beats
unless explicitly in seconds. Oscillators and seeded noise are the only sources.
Run with sh part16/run part16/green_lights.py for the independent 60 s cut.
"""
from pathlib import Path
import math
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
BEAT = 60/96
BAR = BEAT*4
TAU = math.tau
TITLE = "Every Light Is Green"

# Bass notes with open, moving upper voices. The major IV turns minor in
# the middle of the phrase. Keep the ninth hanging over the last bass note.
VOICING = {
    "Bm9":  (35, 50,54,57,61,66),
    "E6/G#":(32, 52,54,59,61,68),
    "G9":   (31, 50,54,57,59,62),
    "D/A":  (33, 50,54,57,61,64),
    "Em9":  (40, 50,55,59,62,66),
    "G/A":  (33, 50,55,59,62,64),
    "Bm/A": (33, 50,54,59,61,66),
    "F#m":  (30, 49,52,57,59,64),
    "Bm":   (35, 50,54,59,61,66),
}
BARS = ("Bm9","E6/G#","G9","D/A", "Em9","G/A","Bm9","Bm/A",
        "G9","Em9","Bm9","E6/G#", "G9","D/A","Em9","F#m",
        "Bm","Bm/A","G9","D/A", "Em9","G/A","Bm9","Bm")
# A pickup, two uneven falling intervals and an answer a third higher.
# Rows list the bar, onset, note, length in beats and velocity.
LINE = (
 (0,1.63,73,.55,.63),(0,2.45,71,1.32,.56),(1,1.24,68,1.59,.50),
 (2,2.52,78,.60,.84),(2,3.26,73,.33,.66),(2,3.75,71,1.16,.95),
 (3,1.46,74,.74,.76),(3,2.38,69,1.13,.61),
 (4,2.99,71,.43,.65),(4,3.5,74,.38,.62),(5,.0,76,1.32,.77),
 (6,2.74,78,.72,.85),(6,3.56,73,.31,.63),(7,.02,71,1.18,.95),
 (7,1.49,74,.64,.8),(7,2.38,78,.76,.73),
 (8,1.68,76,1.05,.65),(8,3.02,74,1.48,.53),
 (10,2.47,73,.69,.68),(10,3.33,71,1.17,.84),(11,1.00,68,1.5,.72),
 (12,1.45,71,.45,.47),(12,2.02,74,.84,.38),(13,1.73,69,1.5,.42),
 (14,.03,78,.65,.94),(14,.79,74,.45,.79),(14,1.44,71,1.02,1.0),
 (14,3.0,76,1.17,.86),(15,.65,73,1.62,.90),(15,2.85,69,.76,.65),
 (16,.05,71,2.23,.91),
 (17,2.53,78,.53,.84),(17,3.25,73,.38,.63),(17,3.76,71,1.44,.98),
 (18,1.62,74,.8,.84),(18,2.76,78,.49,.76),(18,3.54,81,.4,.76),
 (19,.02,76,1.39,.92),(19,1.76,74,1.7,.77),
 (20,.54,71,.94,.88),(20,1.72,76,1.39,.8),(21,.21,74,1.37,.8),
 (21,2.52,69,1.16,.60),(22,.0,73,2.35,.88),(22,3.48,71,2.55,.92),
)
# Different rests in each bar keep some air around the machine rhythm.
BASS = (
 ((0,0,.89,1), (1.5,12,.30,.55),(2.01,0,.66,.82),(2.77,0,.37,.65),(3.5,12,.30,.57)),
 ((0,0,.56,.96),(.77,0,.32,.54),(1.5,12,.35,.72),(2.52,0,.8,.90),(3.48,0,.35,.76)),
 ((0,0,1.22,1),(1.53,12,.30,.57),(2,0,.48,.82),(3.23,0,.59,.78)),
 ((0,0,.83,.95),(1.51,0,.87,.94),(2.53,12,.37,.6),(3,0,.58,.71)),
)


def clock(seconds):
    return np.arange(round(seconds*SR))/SR


def sine(p):
    return np.sin(TAU*p)


def hz(note):
    return 440*2**((note-69)/12)


def amp(db):
    return 10**(db/20)


def filter_audio(x, edge, kind="lowpass", order=2):
    return signal.sosfilt(signal.butter(order,edge,btype=kind,fs=SR,output="sos"),x,axis=0)


def unit(x):
    return x/(np.sqrt(np.mean(x*x))+1e-10)


def envelope(t, rise, sustain, release):
    return (1-np.exp(-t/rise))**1.6 * np.exp(-np.maximum(t-sustain,0)/release)


def voice(track, start, mono, pan=0, gain=1):
    i=round(SR*start)
    n=min(len(track)-i,len(mono))
    if n<=0:
        return
    x=mono[:n]*gain
    x[-min(80,n):]*=np.linspace(1,0,min(80,n))
    track[i:i+n,0] += x * math.sqrt(1-pan)
    track[i:i+n,1] += x * math.sqrt(1+pan)


def table(harmonics):
    p=np.arange(16384)/16384
    wave=sum(a*sine((i+1)*p) for i,a in enumerate(harmonics))
    return np.r_[wave,wave[0]]


def read(tab,p):
    phase=(p%1)*(len(tab)-1)
    i=phase.astype(np.int32)
    return tab[i]+(tab[i+1]-tab[i])*(phase-i)


# Two finite harmonic spectra for a slowly opening, chorus-rich poly synth.
BRASS=table([(-1)**i/(i+1)**1.13 * math.exp(-(i/12)**2) for i in range(24)])
SOFT=table([1,-.28,.20,-.075,.058,-.018,.012])


def pads(bus,rng,bar,tones):
    t=clock(BAR+1.85)
    fade=envelope(t,.132 if bar else .22,BAR-.1,.31)
    shimmer=.15+.37*np.exp(-t/.71)+.12*sine(.212*t+bar*.39)
    for j,note in enumerate(tones):
        level=[.92,.83,.75,.71,.46][j]
        for s in (-1,1):
            f=hz(note)*2**((s*3.4+rng.normal(0,.82))/1200)
            p=t*f+rng.random()+.16*sine(t*rng.uniform(.18,.35)+rng.random())+.008*sine(5.11*t)
            x=read(SOFT,p)
            x+=shimmer*(read(BRASS,p)-x)
            pan=s*(.35+.13*j)
            voice(bus,bar*BAR+rng.uniform(0,.025),x*fade,pan,level*.5)


def low(bus,time,note,length,level):
    t=clock(length*BEAT+.27)
    p=t*hz(note)+.029*(1-np.exp(-t/.014))
    # Gentle saturation leaves the line audible on a small mono speaker.
    attack=.78*np.exp(-t/.061)+.22*np.exp(-t/.4)
    cut=read(BRASS,p)-sine(p)
    x=.86*sine(p)+.28*sine(2*p+.086)+.20*sine(3*p)+attack*cut
    env=envelope(t,.007,length*BEAT-.042,.048)*(.59+.41*np.exp(-t/.23))
    voice(bus,time,np.tanh(x*1.10)*env,0,level)


def key(bus,time,note,duration,level,pan,bell=False,slide=0):
    t=clock(duration*BEAT+1.45)
    vibrato=.0021*(1-np.exp(-t/.23))*sine(4.73*t)
    p=hz(note)*(t+slide*.044*(1-np.exp(-t/.044)))+vibrato*hz(note)/30
    if bell:
        x=sine(p+.21*np.exp(-t/.13)*sine(p*3.003))+.36*sine(p*2.003)
        x*=envelope(t,.005,duration*BEAT,.133)*np.exp(-t/.22)
    else:
        # A breathy, slightly bent pair of oscillators with a glassy attack.
        a=.057+.13*np.exp(-t/.14)
        x=.56*sine(p+a*sine(2.002*p))+.36*read(SOFT,.99877*p+.09)
        x+=.13*sine(2.004*p+.10)+.09*read(BRASS,1.0021*p)
        x*=envelope(t,.024,duration*BEAT,.19)*(.59+.41*np.exp(-t/.23))
    voice(bus,time,x,pan,level)


def kick(bus,time,level):
    t=clock(.46)
    p=51*t+1.26*(1-np.exp(-t/.022))+.146*(1-np.exp(-t/.0027))
    y=sine(p)+.21*sine(2*p+.12)+.06*sine(4*p)
    voice(bus,time,np.tanh(1.2*y)*envelope(t,.002,0,.094),0,level)


def snare(bus,time,rng,level):
    t=clock(.344)
    n=rng.standard_normal(len(t))
    hiss=unit(filter_audio(n,[1100,6800],"bandpass"))
    shell=unit(filter_audio(n,[380,1800],"bandpass"))
    snap=(.44*hiss+.26*shell)*np.exp(-t/.078)
    skin=sine(187*t+.55*(1-np.exp(-t/.019)))*np.exp(-t/.052)
    clap=(.63+.37*sine(t*71)*np.exp(-t/.046))
    voice(bus,time,(snap*clap+.39*skin)*np.minimum(1,t/.002),.04,level)
    # Short, gated stereo room bloom on the backbeat.
    for s in (-1,1):
        tail=unit(filter_audio(rng.standard_normal(len(t)),[470,3100],"bandpass"))
        gate=np.clip((.233-t)/.056,0,1)*envelope(t,.014,0,.125)
        voice(bus,time+.018+s*.002,tail*gate,s*.79,level*.10)


def hat(bus,time,rng,level,open_hat):
    t=clock(.27 if open_hat else .106)
    n=unit(filter_audio(rng.standard_normal(len(t)),[5750,11500],"bandpass"))
    y=n*envelope(t,.002,0,.046 if open_hat else .016)
    voice(bus,time,y,rng.uniform(-.47,.47),level)


def space(dry, rng):
    """Dark cross-fed dotted eighth repeats and a diffuse stereo plate."""
    repeats=np.zeros_like(dry)
    for i in (1,2,3,4):
        start=round(SR*BEAT*.75*i)
        y=dry[:-start,::-1] if i%2 else dry[:-start]
        repeats[start:]+=y*(.325**i)*([1.36,.6] if i%2 else [.60,1.36])
    wet=filter_audio(repeats,[330,3500],"bandpass")
    mono=(dry+wet*.4).mean(axis=1)
    t=clock(2.51)
    for i in range(2):
        z=rng.standard_normal(len(t))*envelope(t,.027,0,.394)
        z[:1390]=0
        z/=np.linalg.norm(z)
        wet[:,i]+=.28*signal.oaconvolve(mono,z)[:len(mono)]
    return filter_audio(wet,[167,5530],"bandpass").astype('f')


def compose(bars=24, explain=None):
    """The film and the clean instrumental share the very same performance."""
    rng=np.random.default_rng(411639)
    n=round(bars*SR*BAR)
    layers={k:np.zeros((n,2),'f') for k in ('poly','bass','lead','keys','kick','snare','hats')}
    for b in range(bars):
        root,*chord=VOICING[BARS[b]]
        origin=b*BAR
        pads(layers['poly'],rng,b,chord)
        stripped=b in (0,8,9,16,23)
        # Delay the bass entrance, interrupt the pattern at the aunt question.
        pattern=BASS[b%4]
        if stripped:
            pattern=[(0,0,2.78,.74)] if b not in (0,9) else [(2.5,0,.98,.57)]
        if b==1:
            pattern=BASS[2]
        for off,octave,length,velocity in pattern:
            low(layers['bass'],origin+off*BEAT,root+octave,length,velocity)
        if b not in (8,9,16,23):
            offsets=(.5,1.28,2.49,3.52) if b%2==0 else (.51,1.51,2.26,3.01)
            for j,off in enumerate(offsets):
                pitch=chord[(2,1,3,0)[j]]+12
                key(layers['keys'],origin+off*BEAT,pitch,.38,.81 if j==0 else .60,(-1)**j*.45,True)
        if b in (1,9):
            kick(layers["kick"],origin+3.48*BEAT,.47)
        if stripped or b==1:
            continue
        kicks=(0,1.50,2.5) if b%4==3 else ((0,2,3.5) if b%4==1 else (0,2.02))
        if b in (7,15,22):
            kicks=(0,1.52)
        for off in kicks:
            kick(layers["kick"],origin+off*BEAT,1 if off==0 else .79)
        for off in (1,3):
            if off==3 and b in (7,15,22):
                continue
            snare(layers["snare"],origin+off*BEAT+rng.uniform(.008,.016),rng,.82 if off==1 else 1)
        for off in ((.5,1.5,3.5) if b%2 else (.5,2.5,2.75,3.5)):
            if b in (7,15,22) and off>2.6:
                continue
            hat(layers["hats"],origin+off*BEAT+rng.uniform(.001,.012),rng,
                .52 if off==2.75 else rng.uniform(.71,.96),off==3.5 and b%3==0)
    last_pitch=71
    for b,off,note,length,velocity in LINE:
        if b>=bars:
            break
        bend=np.clip(2**((last_pitch-note)/12)-1,-.05,.05)
        key(layers['lead'],(b*4+off)*BEAT,note,length,velocity,.035*(-1)**b,slide=bend)
        last_pitch=note

    # Use a fixed reference interval so extending the piece cannot alter the
    # gain of a part. Warm low middle, clear upper register, small drum kit.
    level=dict(poly=-23.6,bass=-23.6,keys=-31.8,lead=-26.7,kick=-27.3,snare=-34.6,hats=-43.0)
    ref=slice(round(2*BAR*SR),round(8*BAR*SR))
    for k,part in layers.items():
        part *= amp(level[k])/np.sqrt(np.mean(part[ref]**2))
    # Independent random stream for the plate across both arrangements.
    layers['space']=space(layers['lead']+.72*layers['keys']+.31*layers['poly'],
                          np.random.default_rng(12503))
    mix=np.zeros((n,2),'f')
    for k,part in layers.items():
        if explain is not None:
            explain(k,part)
        mix+=part
    mix=filter_audio(mix,29,'highpass')
    mix=np.tanh(1.43*mix)/1.43
    mix[:240]*=np.linspace(0,1,240)[:,None]
    return mix.astype('f')


def underscore(size, events):
    # Come up after the two-second naked opening. Resolve before the first
    # syllable of the farewell. The door, the hesitation and the tag play dry.
    music=compose(17)
    start=round(2.125*SR)
    t=np.arange(len(music))/SR+start/SR
    # Give the bass some room on phone speakers while keeping upper mids out
    # of the centre of the dialogue. Only duck for the line, never each syllable.
    center=music.mean(axis=1)
    notch=filter_audio(center,[880,3550],"bandpass")
    music-=.25*notch[:,None]
    gain=np.zeros(len(music))
    for cue in events:
        a=cue['startSample']/SR
        b=cue['endSample']/SR
        if a>=t[-1] or b<=t[0]:
            continue
        weight=np.clip(np.minimum((t-a+.24)/.238,(b+.39-t)/.38),0,1)
        gain=np.maximum(gain,.5-.5*np.cos(np.pi*weight))
    scenic=np.interp(t,[2.125,3.6,8,10,15,20,22.5,24.5,27,30,34,36.6,38.9,41,42.3],
                     [-1,0,-.7,-1,-.5,1.1,-1.9,-2,-1.6,0,-.3,.8,1.4,.55,.1])
    ramp=np.clip(np.minimum((t-2.125)/.48,(44.625-t)/1.85),0,1)
    music*= (amp(-9.0+scenic-4.4*gain)*np.sin(ramp*np.pi*.5)**2)[:,None]
    out=np.zeros((size,2),'f')
    out[start:start+len(music)]=music
    return out


def standalone():
    import hashlib, json, subprocess as sp
    out=Path(__file__).resolve().parent.parent/'out/part16/music'
    out.mkdir(exist_ok=True,parents=True)
    stats={}
    def info(name,part):
        stats[name]=dict(rms=float(10*np.log10(np.mean(part**2))),peak=float(np.max(np.abs(part))))
    x=compose(24,info)
    x[-SR:]*=np.sin(np.linspace(np.pi/2,0,SR))[:,None]**2
    x*=amp(-1.85)/np.max(abs(x))
    path=out/'every-light-is-green.wav'
    wavfile.write(path,SR,(x*2147483647).astype('<i4'))
    def run(args):
        sp.run(['ffmpeg','-y','-v','error','-nostdin','-i',path,'-metadata','title='+TITLE,
                '-metadata','album=The Corner, Part 16',*args],check=True)
    packed=out/'music-24.wav'
    run(['-codec:a','pcm_s24le',packed])
    packed.replace(path)
    run(['-codec:a','aac','-b:a','256k','-movflags','+faststart',path.with_suffix('.m4a')])
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    details=dict(title=TITLE,bpm=96,duration=60,key="B minor",bars=24,rate=SR,
                 components=stats,script=sha(__file__),wav=sha(path),aac=sha(path.with_suffix('.m4a')))
    (out/'recording.json').write_text(json.dumps(details,indent=2)+'\n')
    print(TITLE,details['wav'],np.max(abs(x)),10*np.log10(np.mean(x**2)))


if __name__=='__main__':
    standalone()
