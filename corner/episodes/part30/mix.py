"""An old room above street level. No score. All cues run on the dialogue clock."""
import numpy as np
from scipy.signal import fftconvolve
import sound
import marv_pistol
from directions import when

RATE=48000
GAIN=.78
TAU=2.*np.pi


def levels(event):
    db={"me":-17.4,"oath":-17.7,"fired":-17.4,"gia":-17.45,"who":-18.7}
    return dict(db=db.get(event["id"],-18.),pan=-.053 if event["speaker"]=="M" else .063)


def reflection(s,e,x):
    rng=np.random.default_rng(304)
    t=np.arange(14500)/RATE
    walls=rng.normal(size=len(t))*np.exp(-23*t)
    walls[[0,367,952,1601]]+=[91,-45,29,15]
    echo=fftconvolve(sound.filt(x,[240,4280]),walls)
    s.add("atmosphere",echo,line=e["id"],offset=822,pan=.21 if e["speaker"]=="M" else -.29,db=-39.2,fade=.002)


def design(s):
    rng=np.random.default_rng(398)
    def noise(n,a,b):
        return sound.norm(sound.filt(rng.normal(size=n),[a,b]),0)
    def rub(f,secs,gain,band,pan):
        t=np.arange(round(secs*RATE))/RATE
        env=np.sin(np.pi*t/secs)**1.41*(.76+.19*np.cos(t*45)+.105*np.sin(117*t))
        s.add("foley",noise(len(t),*band)*env,frame=f,db=gain,pan=pan)
    def strike(f,freq,tail,gain,pan=0.,offset=0,ring=.34):
        t=np.arange(int(RATE*tail*5))/RATE
        thud=noise(len(t),max(42,freq*.37),freq*2.91)
        bite=noise(len(t),545,7250)
        resonant=np.sin(TAU*freq*t)+.44*np.sin(TAU*1.79*freq*t)
        x=(thud*np.exp(-2*t/tail)+ring*resonant*np.exp(-t/tail)+.48*bite*np.exp(-5*t/tail))
        s.add("foley",x,frame=f,offset=offset,db=gain,pan=pan,fade=.00095)

    t=np.arange(s.samples)/RATE
    wind=noise(s.samples,87,720)
    room=wind*(.91+.16*np.sin(.86*t))+.15*noise(s.samples,1090,3220)
    s.add("atmosphere",room,db=-48.2,pan=-.08,fade=.155)
    for f,d in [(35,4.6),(244,5.7),(635,5.1),(1001,4.7),(1285,5.9),(1570,4.32)]:
        q=np.arange(round(d*RATE))/RATE
        hiss=noise(len(q),104,966)+.15*noise(len(q),1024,3930)
        hum=np.sin(TAU*(134*q-4*q*q))*.16
        s.add("atmosphere",(hiss+hum)*np.sin(np.pi*q/d)**3,frame=f,db=-48.6 if f<1500 else -35.,pan=.27,fade=.06)
    rub(0,.36,-33,(240,3030),-.22)
    strike(10,163,.066,-21.3,-.15)
    strike(10,809,.033,-25.1,-.08,184,.09)
    rub(10,.25,-29.2,(335,5110),-.02)
    rub(16,.46,-39,(212,1790),-.14)
    # Dry leather and the small hollow snap when the two halves hinge open.
    rub(640,.54,-39,(143,1243),.23)
    rub(646,.38,-36,(231,2215),.17)
    strike(661,346,.035,-34,.13)
    rub(660,.36,-38,(606,3291),.17)
    strike(732,284,.023,-34,.12)
    rub(1123,.63,-38,(156,1150),.14)
    rub(1194,.66,-38,(242,1590),-.1)
    bang=when("moment.bang")
    rub(bang-31,.47,-41,(331,2721),-.21)
    cue=sound.raw(marv_pistol.SOUND).copy()
    cue[:30*1600]*=.23
    s.add("foley",cue,frame=bang-marv_pistol.PEAK,db=-25.4,pan=-.11,fade=.003)
    for i,delay in enumerate([1350,2790,4554]):
        s.add("atmosphere",sound.filt(cue,[121,3410]),frame=bang-marv_pistol.PEAK,
              offset=delay,pan=.36*(-1)**i,db=-35.6-4*i,fade=.02)
    rub(bang+4,.83,-31,(407,5320),.05)
    for j in range(54):
        g=float(rng.uniform(0,1))
        strike(bang+13+int(44*g*g),rng.uniform(390,2070),rng.uniform(.009,.034),
               rng.uniform(-40,-32)-9*g,rng.uniform(-.16,.34),int(rng.integers(0,1600)),.25)
    # Unfastening the grip. One weighty contact and a little metal chatter.
    land=when("moment.land")
    rub(land-25,.54,-34,(136,1217),-.12)
    strike(land,103,.081,-21.7,-.1)
    strike(land,605,.031,-24.4,-.1,191)
    strike(land,1926,.047,-28,-.1,431,.95)
    strike(land+1,954,.023,-29,-.12,977,.66)
    rub(land+7,.59,-36,(385,2430),-.12)
    rub(land+53,.57,-34,(234,2187),.16)

    away=when("shot.away.start")
    start=away-14
    strike(start-1,841,.019,-30)
    t=np.arange(s.samples-start*1600)/RATE
    f=t*30
    hz=np.interp(f,[0,3,7,12,20,45,48,55,83,105],[18,34,64,45,65,107,80,75,100,112])
    phase=TAU*np.cumsum(hz+.57*np.sin(t*7)+.43*np.sin(t*21))/RATE
    engine=sum(a*np.sin(k*phase+.25*np.cos(t*k)) for k,a in
               [(1,.51),(2,.83),(3,.56),(4,.32),(6,.27),(9,.22),(11,.15),(16,.067)])
    body=engine+.25*noise(len(t),66,359)+.089*noise(len(t),381,2469)
    volume=np.interp(f,[0,8,14,22,38,48,55,72,93,107],[.18,.85,.52,1,.83,.42,.51,.29,.135,.045])
    s.add("foley",body*volume,frame=start,db=-24.8,pan=.01,fade=.062)
    rub(away,.83,-33,(793,4263),-.08)
    for part in ("atmosphere","foley"):
        s.stems[part][-12000:]*=np.cos(np.linspace(0,np.pi/2,12000))[:,None]**2
