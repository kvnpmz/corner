"""Open Channel. Original synthesized stereo underscore, storm, room, comms and Foley."""
from readings import sound, HERE, V, conform
from board import compose,CLICKS
from sound import add, norm, filt
from scipy import signal
import numpy as np
import subprocess as sp
events=conform()
rate=48000
n=compose(events)["frames"]*1600
folder=HERE.parent/"audio/part15"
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
def impact(f,pitch,db,pan=0):
    t=times(.194)
    a=sum(amp*wave(pitch*k*t)*np.exp(-t*(23+4*k)) for amp,k in [(1,1),(.72,1.58),(.37,2.77),(.21,4.14)])
    add(fx,a,f/30,db,pan,.001)
    transient(f,.09,770,3800,db-4,pan)
def tone(layer,f,hz,dur,db,pan=0,attack=.005,slope=3.1):
    t=times(dur)
    x=wave(hz*t+.007*wave(4.5*t))+.24*wave(hz*2.002*t)+.07*wave(hz*3*t)
    add(layer,x*np.exp(-slope*t/dur),f/30,db,pan,attack)
# Dry dialogue on the exact sample clock. Reflections live in the room stem.
for e in events:
    f,k,w=e["start"],e["id"],e["speaker"]
    x=sound.speech(sound.wav(e["path"]))
    if w=="G" and k in ("sure","clock"):
        x=np.tanh(filt(x,[330,3650])*3.)+.26*x
    db=-18.7 if w=="G" else -18
    if k in ("what","water","gus","shit","why","time"):
        db-=1.4
        x+=.18*filt(x,2800,"highpass")
    add(voice,x,f/30,db,.052 if w=="G" else -.023,.004)
    if w=="M":
        for side in (-1,1):
            add(air,slap(x,.074 if f>230 else .148),f/30,-43.1,side*.6)
    if w=="G":
        transient(f-.7,.056,870,4900,-39,.16)
        transient(e["end"],.056,870,4700,-43,.14)
# Rain on glass and the steady hum from the consoles.
t=times(n/rate)
hush=np.interp(t,[0,4.9,5.3,7.99,8.17,44,45.6,53.8,54,58],[.28,.28,1,.95,.46,.39,.2,.18,.04,.04])
for s in (-1,1):
    rain=noise(t,890,6500)+noise(t,110,530)*2.1
    add(air,rain*hush*(1+.18*wave(.21*t+s)),0,-43.6,s*.86,.06)
    add(air,noise(t,90,280),0,-52,s*.73)
for f,db in [(155,-24),(348,-33),(516,-27),(777,-35),(1146,-34),(1377,-42)]:
    t=times(2.44)
    thunder=(noise(t,36,151)+.19*noise(t,120,570))*(1+.29*wave(t*6.2))*(1+.41*wave(t*3.1))
    add(air,thunder*np.exp(-t*1.86),f/30,db,.097,.012)
    transient(f,.46,131,1160,db-6,-.19)
for f in (49,738,839,1234,1622,1630,1657):
    tone(air,f,945 if f%2 else 1230,.089,-41,.29)
add(air,noise(times(4),100,1420),54,-42.7,.1)
# Shoes, breaker, brass latch, zipper.
for i,f in enumerate(range(8,230,15)):
    impact(f,139+(i%2)*28,-36 if i<9 else -33,.1*(-1)**i)
impact(155,96,-27)
t=times(.47)
add(fx,wave(645*t-574*t*t)*np.exp(-5*t),5.17,-32,.17)
for f,hz,db in [(237,92,-26),(242,761,-32),(250,427,-29),(251,1203,-35)]:
    impact(f,hz,db,-.16)
t=times(.482)
zipper=noise(t,1700,7200)*(.62+.52*wave(182*t-140*t*t))+.18*wave(1330*t-780*t*t)
add(fx,zipper*np.sin(np.pi*t/.482)**.6,377/30,-29,.04)
impact(391,1402,-37)
# The sound changes from a soft trickle to a harder spray against porcelain.
t=times(3.12)
spray=(noise(t,1620,7340)*.62+noise(t,617,1970)*1.1)*(.72+.14*wave(t*8.6)+.14*wave(t*10.3))
add(fx,spray*np.interp(t,[0,.15,1.68,2.03,2.93,3.12],[0,.49,.5,1,1,0]),409/30,-33,.045)
for f in rng.uniform(409,506,152):
    t=times(.031)
    hz=rng.uniform(490,1990)
    add(fx,wave(hz*t*(1+t*10))*np.exp(-230*t),f/30,rng.uniform(-47,-38),rng.uniform(-.24,.24),.0004)
for f in [511,516,532,595,609]:
    tone(fx,f,816+f%11*72,.091,-40,.11)
# Waiting feet, knock, and swishes under the dead faucet.
for i,f in enumerate([670,682,693,702,711,1418]):
    impact(f,115+i%2*37,-28 if f!=1418 else -35,-.32+.102*i)
for f in [939,945]:
    impact(f,184,-28,-.35)
    transient(f,.14,196,2260,-32,-.37)
for f in [26,101,213,322,369,391,503,517,561,641,677,872,950,1013,1044,1064,1083,1108,1127,1145,1180,1244,1312,1473,1530,1634,1676]:
    t=times(.315)
    add(fx,noise(t,470,4200)*np.hanning(len(t)),f/30-.11,-36 if 1040<f<1151 else -44,.21)
# Suction release, damped oral cavity resonance, then room bounce.
for f,hz in zip(CLICKS,(801,422)):
    t=times(.153)
    pop=.29*noise(t,910,6100)*np.exp(-t*394)
    pop+=(wave(hz*t*(1+5*t))+.55*wave(2.19*hz*t))*np.exp(-t*77)
    pop+=.5*wave(hz*.56*t)*np.exp(-t*57)
    add(fx,pop,f/30,-25.5 if hz>500 else -23.8,-.012,.00045)
    add(air,slap(pop,.079),f/30,-39,.29,.0008)
# Gala trio: pizzicato bass, brushed cymbal, tremolo electric keys.
for j,hz in enumerate([73.42,110.,130.81,103.83,65.41,98.,123.47,87.31,73.42,110.]):
    f=j*15
    tone(score,f,hz,.528,-32,.082)
    t=times(.31)
    add(score,noise(t,5023,13542)*np.exp(-16*t),f/30,-45,-.28)
    if j in [0,3,4,7,8]:
        for i,k in enumerate([293.66,349.23,440,523.25] if j in (0,3,8) else [246.94,329.63,392.,493.88]):
            tone(score,f+1,k,.84,-41.3-i*.84,-.19)
score[154*1600:]=0
# Low ostinato with stops. Leave the last twelve seconds completely unscored.
for a,b in [(247,375),(479,664),(672,943),(978,1210),(1256,1364)]:
    for j,f in enumerate(range(a,b-6,13)):
        tone(score,f,[73.416,73.416,110.,77.782,73.416,110.,103.826,77.782][j%8],.412,-38.5 if j%4 else -35,.16)
    t=times((b-a)/30)
    for i,hz in enumerate([146.832,220.,310.84]):
        add(score,(wave(t*hz+.04*wave(4*t))+wave(t*(hz+.62)))*np.sin(np.pi*t/t[-1]),a/30,-43.5-i*.84,-.21+i*.23)
score[1365*1600:]=0
sound.master(folder,stems,2.15)
p=sp.run(["ffmpeg","-hide_banner","-i",folder/"mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,check=True)
print(p.stderr.split("Summary:")[-1])
