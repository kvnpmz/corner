"""A small computer in a very large room. Two exact copies of the error."""
import numpy as np
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
import sound, marv_pistol
from blocking import KEYS,CHANGE
from directions import when

GAIN=.45
T=2*np.pi

def levels(e):
    return dict(db=-17.4 if e["id"]=="twice" else -17.86,
                pan=.044 if e["speaker"]=="M" else -.044,fade=.0018)

def process(e,x):
    a=sound.speech(x)
    if e["speaker"]=="M":
        limit=4.45*a.std()
        peak=maximum_filter1d(abs(a),size=521)
        return a*gaussian_filter1d(np.minimum(1.,limit/np.maximum(peak,.00001)),71)
    return a

def reflection(s,e,x):
    wall=sound.filt(x,[180,2910])
    for offset,pan,db in [(1351,-.27,-38),(2420,.26,-42),(3793,-.14,-46)]:
        s.add("atmosphere",wall,line=e["id"],offset=offset,pan=pan,db=db,fade=.004)

def error():
    t=sound.clock(.319)
    p=T*(278*t+4.7*(1-np.exp(-36*t)))
    return (.83*np.sin(p)+.37*np.sin(2.03*p)+.27*np.sin(3.12*p)+.117*np.sin(4.71*p))*np.exp(-14*t)

def design(s):
    rng=np.random.default_rng(5308)
    def hit(f,hz,db,pan=.04):
        t=sound.clock(.155)
        a=T*hz*t
        x=(np.sin(a)+.42*np.sin(2.163*a)+.27*np.sin(4.312*a))*np.exp(-41*t)
        x+=.57*sound.air(rng,len(t),787,4494)*np.exp(-116*t)
        s.add("foley",x,frame=f,db=db,pan=pan,fade=.001)
    def pop(f,db):
        t=sound.clock(.209)
        a=T*(350*t+11.21*(t-(1-np.exp(-61*t))/61)+1837*t*t/(1+7*t))
        s.add("foley",(np.sin(a)+.24*np.sin(2.12*a))*np.exp(-28*t),frame=f,db=db,fade=.001)
    def creak(f,hz,db):
        t=sound.clock(.449)
        a=T*np.cumsum(hz*(.76+.25*np.sin(t*8))*(1+.024*np.sin(t*295)))/48000
        x=(np.sin(a)+.4*np.sin(1.992*a)+.25*sound.air(rng,len(t),386,2016))
        s.add("foley",x*np.sin(np.pi*t/.449)**2,frame=f,db=db,fade=.003)
    s.fx("room",db=-49)
    t=sound.clock(s.samples/48000)
    s.add("atmosphere",.33*np.sin(T*119.4*t)+sound.air(rng,len(t),177,556),db=-53)
    pop(0,-28)
    for f in CHANGE:pop(f+6 if f==899 else f,-35 if f<1100 else -27)
    for at,level in [(96,-41),(440,-43),(453,-40),(493,-40),(757,-35),(1617,-36),(1694,-34)]:
        s.fx("paper",at,db=level,seconds=.427,pan=-.125)
    s.fx("click",638,db=-27)
    s.fx("click",641,db=-34)
    hit(672,251,-32)
    s.fx("cloth",667,db=-36,seconds=.694)
    s.fx("latch",683,db=-31)
    shot=sound.raw(marv_pistol.SOUND)[30*1600:48*1600].copy()
    s.add("foley",shot,frame=708,db=-23.8,fade=.003)
    s.add("atmosphere",sound.filt(shot,[143,2866]),frame=710,db=-34,pan=.214)
    hit(710,1697,-31)
    bonk=error()
    for f in (645,717):
        s.add("foley",bonk,frame=f,db=-24.2,pan=.05,fade=.0015)
    hit(925,1054,-31)
    for j in range(8):
        at=932+j*4
        # The third bolt is exactly under Gus's quiet “It”. Let the first
        # two sell the lock and hear the others recede down the corridor.
        dip=(0,1,24,10,8,8,8,8)[j]
        s.fx("latch",at-2,db=-27-j*1.84-dip,pan=-.19+.05*j,
             seconds=.13 if j==1 else .22)
        hit(at,137+j*7,-30-1.5*j-dip)
    s.fx("latch",1191,db=-28)
    creak(1196,327,-35)
    s.fx("cloth",1218,db=-40)
    s.fx("cloth",1348,db=-35,seconds=.676)
    for f in (1371,1378,1385,1393,1401,1410,1418,1428):
        hit(f,146 if f%2 else 210,-32-.061*(f-1386),pan=.09)
        s.fx("cloth",f,db=-46,seconds=.18)
    s.fx("traffic",1433,until=1550,db=-39)
    s.fx("cloth",1434,db=-35,seconds=.64)
    hit(1459,92,-30)
    s.fx("door",1478,db=-24,pan=-.12)
    s.engine(1485,key=1479,leave=1495,until=1554,db=-31,fade=.093)
    s.radio("audio/music/skyline_car.mp3",1478,start=19.26,heard="near",db=-23.6,
            then=[(1497,"full",-22.3,9),(1550,"near",-31.7,8),(1696,"muffled",-35,12)],
            under=.46,pan=.014,fade=.013)
    creak(1636,459,-30)
    hit(1646,93,-28)
    s.fx("click",1691,db=-30)
    for j,f in enumerate(KEYS):
        # The taps are Gus's whole answer. No voice to duck under.
        db=-28.6
        hit(f,272+(j*109)%127,db,.07)
        s.fx("click",f,db=db-3,pan=.068)
        s.fx("click",f+1,db=db-9,pan=.057)
