"""Carbon Copy. Prepared string, muted octave bass and the little rattle of a loose bridge."""
import numpy as np
from scipy import signal
import sound
GAIN=1.45
R=48000
pi=np.pi
def levels(e):
    return dict(db={'duck':-15.6,'backup':-19.35,'camera':-18.8}.get(e['id'],-18.25),
                pan=dict(M=.034,G=-.08,K=-.057,L=.095)[e['speaker']] if e['id']!='duck' else 0,fade=.0015)

def process(e,x):
    y=sound.speech(x)
    if e['speaker']=='K':
        # close earpiece, phase-aligned bandpass with dry parallel
        band=signal.sosfiltfilt(signal.butter(2,[300,4600],fs=R,btype='band',output='sos'),y)
        return .425*y+.575*np.tanh(1.37*band)
    return y

def reflection(s,e,x):
    if e['speaker']!='L':return
    for delay,pan in ((1489,-.43),(2763,.29)):
        s.add('atmosphere',sound.filt(x,[330,3000]),line=e['id'],offset=delay,db=-43,pan=pan)

def time(t):return np.arange(round(t*R))/R
def design(s):
    rng=np.random.default_rng(1919)
    def noise(t,a,b):return sound.filt(rng.normal(size=len(t)),[a,b])
    ev={e['id']:e for e in s.events}
    start=64
    t=time(s.samples/R-start/30)
    # City bed. Distant clusters of vowels on independent clocks.
    for side in (-1,1):
        bed=noise(t,83,420)+.22*noise(t,690,5400)
        s.add('atmosphere',bed,frame=start,pan=side*.66,db=-43,fade=.08)
        for f in rng.integers(66,len(t)//1600+40,94):
            z=time(rng.uniform(.38,1.48))
            hz=rng.uniform(97,232)*(1+.12*np.sin(z*8)+.041*np.sin(z*22))
            ph=np.cumsum(hz)*2*pi/R
            y=sum(np.cos(ph*k)/k**.8 for k in range(1,12))
            y=sound.filt(y,[390,1980])*(.6+.4*np.sin(z*23))**2*np.sin(pi*z/z[-1])**2
            s.add('atmosphere',y,frame=int(f),pan=side*.45,db=rng.uniform(-56,-47),fade=.09)
    # distant cars and the overtaking motorino
    for f,d,h,db in [(64,3.7,112,-34),(269,4.2,47,-42),(661,5.4,41,-43),(927,6.2,54,-42),(1333,7.2,45,-42),(1589,3.3,62,-45)]:
        z=time(d); u=z/d; r=2.8*(u-.32); ph=np.cumsum(h*(1-.13*np.tanh(5*r)+.14*u))*2*pi/R
        y=(np.sin(ph)+.61*np.sin(2*ph)+.25*np.sin(4*ph+.22)+.14*np.sin(7*ph)+1.5*noise(z,225,1620))/(1+6*r*r)
        s.add('atmosphere',y,frame=f,pan=-.4 if f==64 else .28,db=db,fade=.26)
    z=time(1.65)
    s.add('foley',(1-z/1.65)*(.7*noise(z,46,230)+.17*noise(z,700,2900))*(.7+.3*np.sin(174*z-51*z*z)),frame=start,db=-35,fade=.042)
    def hit(f,h,v,db,d=.16,pan=.1,material=2):
        z=time(d)
        y=(noise(z,h,v)+.12*np.sin(z*pi*h*material))*np.exp(-z*6/d)
        s.add('foley',y,frame=f,db=db,pan=pan,fade=.0009)
    hit(108,76,247,-36,.33)
    for f in (120,217,535,678,1148,1179):
        z=time(.52)
        s.add('foley',noise(z,610,4700)*np.sin(pi*z/.52)**3,frame=f,db=-43,fade=.04)
    for f in range(365,684,17): hit(f,183,1360,-47,.14,.4)
    # muted bass in 3+3+2, with answers in wire
    for i in range(8):
        root=[38,38,41,40,38,38,34,33][i]
        for j,step in [(0,0),(3,12),(6,7),(7,13 if i%2 else 10)]:
            f=69+80*i+10*j
            if f>677:break
            z=time(.62 if j==0 else .37)
            h=440*2**((root+step-69)/12)
            ph=2*pi*h*z+.16*(1-np.exp(-z*60))
            y=sum(np.sin(k*ph)*np.sin(k*1.22)*np.exp(-z*(6+k*3))/k**.81 for k in range(1,10))+.13*noise(z,800,3900)*np.exp(-z*110)
            s.add('music',y,frame=f,db=(-36 if j==0 else -39)+(4 if i==0 else 0),pan=.21 if j else -.13,fade=.003)
    sig=ev['sign']['end']
    hit(sig-22,230,1670,-34)
    hit(sig+2,1800,5800,-38,.097)
    hit(sig+25,870,3700,-39,.11)
    z=time(65/30)
    y=(noise(z,1380,6020)+.16*np.sin(2*pi*z*995+10*np.sin(z*21)))*(.58+.42*np.cos(17*z+np.sin(z*5)))**1.1
    s.add('foley',y,frame=sig+43,db=-32,pan=.16,fade=.033)
    hit(sig+128,390,2000,-37,.27)
    hit(sig+189,1560,4230,-34,.11)
    shutter=ev['seconds']['end']+62
    hit(shutter,965,7600,-26,.095,0,3)
    hit(shutter+1,249,2250,-27,.13,0)
    hit(shutter+3,1800,5120,-32,.068,0)
