"""Half a Mile. Soft shoes, Every Light Is Green and the dorm door."""
from readings import sound, HERE, V, conform
from board import compose
from sound import add, filt
from shoes import walk_track
from green_lights import underscore
from scipy import signal
import numpy as np
import subprocess as sp
events=conform()
rate=48000
n=compose(events)["frames"]*1600
folder=HERE.parent/"audio/part16"
stems={k:np.zeros((n,2),"f") for k in ("dialogue","atmosphere","foley","music")}
voice,air,fx,score=stems.values()
rng=np.random.default_rng(7441)
def times(d):
    return np.arange(round(d*rate))/rate
def noise(t,lo,hi):
    return filt(rng.standard_normal(len(t)),[lo,hi])
def wave(p):
    return np.sin(2*np.pi*p)
def slap(x,decay=.14):
    t=times(3*decay)
    ir=noise(t,270,5000)*np.exp(-t/decay)
    ir[:610]=0
    return signal.fftconvolve(x,ir)
def transient(f,dur,lo,hi,db,pan=0,tail=6):
    t=times(dur)
    add(fx,noise(t,lo,hi)*np.exp(-t*tail/dur),f/30,db,pan,.001)
for e in events:
    f,k,w=e["start"],e["id"],e["speaker"]
    raw=sound.wav(e["path"])
    # Reject digital near-silence before dialogue normalization amplifies the noise floor.
    if np.sqrt(np.mean(raw**2))<.005:
        raise ValueError(f"{k} has no usable signal. Audition a voiced replacement.")
    x=sound.speech(raw)
    db={"okay":-14.4,"date":-19.6,"laugh":-21.4,"hand":-18.1,"campus":-19.4,
        "last":-18.6,"fourth":-17.8,"stairs":-17.6,"mile":-18.9,"good":-18.5}.get(k,-18)
    pan=dict(M=.015,C=-.053,G=.084,F=-.13)[w]
    add(voice,x,f/30,db,pan,.002)
    if f:
        for side in (-1,1):
            add(air,slap(x,.089 if f>1190 else .13),f/30,-43.6,side*.61)
# A few faint insects on the green. Wind through branches, far-off tyres.
for s in (-1,1):
    t=times(n/rate-2.13)
    hush=(.89+.21*wave(t*.143)+.13*wave(t*.29+s)) *np.interp(t,[0,38,42,47,53,55.75],[1,1.1,.72,.51,.59,.31])
    add(air,hush*(noise(t,145,690)+.43*noise(t,870,3800)),2.13,-43.1,s*.77,.28)
    for i in range(20):
        t=times(rng.uniform(.41,1.41))
        x=wave(rng.uniform(2800,3870)*t+.61*wave(13*t))*(.55+.44*wave(t*21))**2*np.sin(np.pi*t/t[-1])
        add(air,x,2.45+2.47*i+rng.uniform(0,1),-61+s,s*.84,.021)
t=times(5)
add(air,(noise(t,93,381)*1.26+noise(t,720,2802))*np.sin(np.pi*t/5)**2,17.95,-42.7,-.29,.3)
# Spot the shoes from the plant curves. A separate stream for fabric and
# door details keeps later sounds stable across music and gait revisions.
fx[:],_=walk_track(n)
rng=np.random.default_rng(47941)
for f in [878,894,1228,1376]:
    transient(f,.37,330,3100,-39.7 if f<1000 else -45,-.16,2.6)
# The lobby door slides open as Nell approaches. Keep the motor very low.
t=times(.84)
add(fx,wave(t*332+1.1*wave(3.4*t))+noise(t,590,1269),1193/30,-45.6,-.33,.14)
# An elevator arrives just after Gus points. Leave the answer completely clear.
t=times(.87)
chime=(wave(740*t)+.26*wave(1481*t)+.055*wave(2234*t))*np.exp(-t*6.25)
add(fx,chime,1416/30,-41.6,-.32,.008)
score[:]=underscore(n,events)
# A gentle dip beneath the long pause after "Baby".
t=np.arange(n)/rate
score*=10**(np.interp(t,[0,36.18,36.55,39.07,39.58],[0,0,-3.6,-3.6,0])[:,None]/20)
assert all(not s[:96000].any() for s in (score,air,fx))
sound.master(folder,stems,3.24)
p=sp.run(["ffmpeg","-hide_banner","-i",folder/"mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,check=True)
print(p.stderr.split("Summary:")[-1])
