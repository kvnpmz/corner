"""Meter Running. Original plucked bass, muted keys, brushes, wheel noise and a two-tone receiver."""
from readings import sound,HERE,conform,V
from board import compose
from sound import add,filt
import numpy as np
import subprocess as sp
from scipy import signal
from scipy.io import wavfile

events=conform()
times={e['id']:e['start']/30 for e in events}
n=compose(events)['frames']*1600
rate=48000
folder=HERE/'audio'
stems={k:np.zeros((n,2),'f') for k in ('dialogue','atmosphere','foley','music')}
voice,air,fx,score=stems.values()
rng=np.random.default_rng(413)
def wave(t):return np.sin(2*np.pi*t)
def axis(d):return np.arange(round(d*rate))/rate
def noise(t,a,b):return filt(rng.standard_normal(len(t)),[a,b])
def pop(dst,t0,d,db,lo,hi,pan=.0):
    t=axis(d)
    add(dst,noise(t,lo,hi)*np.exp(-7*t/d),t0,db,pan,.0009)
for e in events:
    f,k,w=e['start'],e['id'],e['speaker']
    raw=sound.wav(e['path'])
    assert raw.std()>.004
    x=sound.speech(raw)
    db={'four':-14.3,'what':-18.7,'one':-18.8,'mints':-17.4,'text':-18.4,'stop':-17.6}.get(k,-18.0)
    add(voice,x,f/30,db,.052 if w=='M' else -.052,.0017)
    if f:
        # Short leather cabin reflections. No response under the opening.
        for side in (-1,1):
            t=axis(.15)
            ir=noise(t,310,4900)*np.exp(-t*48)
            ir[:378]=0
            add(air,signal.fftconvolve(x,ir),f/30,-45,side*.64,.003)
t=axis(n/rate-2.13333333)
drive=t+2.13333333
swells=np.interp(drive,[2,4.52,4.75,6.8,7.1,25.45,25.78,27.7,28.32,29.3,29.6,49.12,51.25,52.56],[.74,1,2.1,2.3,.96,1,3.8,4.6,3.5,2.6,1,.65,1,1.25])
for side in [-1,1]:
    hiss=noise(t,92,410)+.32*noise(t,450,2280)+.03*noise(t,2810,6100)
    add(air,hiss*(.95+.13*wave(.71*t+.14*side))*swells,64/30,-41.8,side*.73,.19)
rpm=np.interp(drive,[2,4.4,6.76,7,9,24,25.3,27.2,27.42,28.9,29.5,31,45,52.56],[37,40,58,43,35,39,42,81,56,76,51,43,38,34])
phase=np.cumsum(rpm+.56*wave(.56*t)+.18*wave(4.3*t))/rate
motor=sum(a*wave(phase*k+.03*wave(t*k*.45)) for a,k in zip([.32,.81,.47,.42,.3,.16,.13,.09],[1,2,3,4,6,9,11,15]))
add(fx,motor*swells**1.53*(.97+.1*wave(.4*t)),64/30,-35.8,.038,.15)
for cue in [4.57,6.73,25.63,27.22,28.36,29.28]:
    u=axis(.68)
    add(fx,noise(u,230,2710)*np.exp(-((u-.3)/.19)**2),cue-.23,-35,-.28,.022)
for onset in (1000,1007):
    u=axis(.123)
    hz=1174 if onset==1000 else 1568
    add(fx,(wave(u*hz)+.15*wave(u*hz*2))*np.exp(-u*21),onset/30,-31,.25,.002)
pop(fx,1118/30,.086,-32,680,4510,.3)
for cue in [3.04,16.9,22.26,30.87,39.14,45.28,51.89]:
    pop(fx,cue,.32,-46,340,1530,-.42)
# Meter Running in D minor. Displace every second eighth, then leave a bar empty for the admission.
def note(midi,at,dur,db,pan,part):
    u=axis(dur)
    p=440*2**((midi-69)/12)*u
    if part=='bass':
        src=(.85*wave(p)+.48*wave(2*p)+.31*wave(3*p)*np.exp(-u*14)+.13*wave(4*p))*np.exp(-u*5)
    elif part=='keys':
        src=wave(p+.13*wave(2*p)*np.exp(-7*u))+.54*wave(2.003*p)+.24*wave(3.008*p)
        src*=np.exp(-4.4*u)
    else:
        src=wave(p+.21*wave(p+.011*wave(5*u)))+.39*wave(2*p)+.21*wave(3*p)
        src*=np.sin(np.pi*u/dur)**.64
    add(score,src,at,db,pan,.011)
beat=.5
start=2.2
for bar in range(19):
    base=start+bar*4*beat
    root=[38,38,41,40,38,38,36,33][bar%8]
    if bar==8:continue
    for tick in range(8):
        at=base+beat*(tick/2+.065*(tick%2))
        if 16.8<at<18.95 or 32.87<at<37.45:continue
        if tick in (0,3,4,6,7):
            step={0:0,3:7,4:12,6:7,7:1}[tick]
            note(root+step,at,.34 if tick==0 else .19,-32 if tick in (0,4) else -36,0,'bass')
        if tick in (0,4):
            u=axis(.16)
            add(score,wave(57*u+1.4*(1-np.exp(-65*u)))*np.exp(-u*25),at,-35.4,0,.002)
        if tick in (2,6):pop(score,at,.122,-40.3,480,3990,-.28)
        pop(score,at,.075,-47 if tick%2 else -44.7,4980,11100,.46)
        if tick in ([1,5] if bar%2==0 else [2,7]):
            for h in (15,22,26):
                note(root+h,at,.28,-41,-.38,'keys')
        if bar in (1,4,7,10,12,13,14,18) and tick in [0,3,5,6]:
            note(62+{0:7,3:5,5:4,6:3}[tick],at,.34 if not tick else .17,-35 if bar in (12,13) else -39,.36,'brass')
score+=.16*np.roll(score[:,::-1],13824,axis=0)
score*=np.clip((times['quiet']-.18-np.arange(n)/rate)/.36,0,1)[:,None]
assert not any(np.any(a[:96000]) for a in (air,fx,score))
sound.master(folder,stems,.45)
p=sp.run(['ffmpeg','-hide_banner','-i',folder/'mix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True)
print(p.stderr.split('Summary:')[-1])
