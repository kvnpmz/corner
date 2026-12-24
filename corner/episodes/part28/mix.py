"""Corner's local sound stage. Tight dining room, fire, crockery, no score."""
import numpy as np
from scipy.signal import fftconvolve
import sound

GAIN=0.95
RATE=48000

def levels(e):
    db={"dinner":-17.35,"asked":-19.1,"tonight":-18.65,"hang":-19.1,"guy":-17.75}.get(e["id"],-18.)
    return dict(db=db,pan={"C":-.045,"G":.062,"M":.013}[e["speaker"]],fade=.009 if e["id"]=="too" else .002)

def reflection(session,event,x):
    # A short wooden room. Opposite wall, ceiling, then upholstered surfaces.
    rng=np.random.default_rng(287)
    t=np.arange(16800)/RATE
    impulse=rng.normal(size=len(t))*np.exp(-20*t)
    impulse[[0,684,1244,1942]]+=[86,-38,23,13]
    y=fftconvolve(sound.filt(x,[220,4460]),impulse)
    session.add("atmosphere",y,line=event["id"],offset=848,db=-36.4,pan=-.13,fade=.004)

def design(s):
    rng=np.random.default_rng(2801)
    def noise(n,lo,hi):
        return sound.norm(sound.filt(rng.normal(size=n),[lo,hi]),0)
    def brush(f,d,db,lo=200,hi=1460,pan=.0):
        t=np.linspace(0,1,int(d*RATE))
        x=noise(len(t),lo,hi)*np.sin(np.pi*t)**1.8
        x*=.65+.15*np.sin(33*t)+.17*np.sin(59*t)
        s.add("foley",x,frame=f,db=db,pan=pan,fade=.009)
    def china(f,db,size,pan=.0,delay=0):
        t=np.arange(19680)/RATE
        x=noise(len(t),320,6150)*np.exp(-221*t)*.43
        x+=noise(len(t),86,390)*np.exp(-77*t)*.25
        for hz,level,decay in [(692,.47,28),(1433,.38,15),(2102,.23,11),(3327,.18,23),(4874,.11,29)]:
            x+=level*np.sin(2*np.pi*hz*size*t)*np.exp(-decay*t)
        s.add("foley",x,frame=f,offset=delay,db=db,pan=pan,fade=.0016)
    # Air through the chimney and an occasional ember breaking.
    t=np.arange(s.samples)/RATE
    air=.85*noise(s.samples,72,347)+.35*noise(s.samples,314,1560)
    s.add("atmosphere",air*(1+.13*np.sin(1.27*t)),db=-45,pan=.05,fade=.055)
    for f in [23,88,94,261,335,486,601,614,746,875,1050,1072,1185,1278,1284,1425,1517,1539]:
        n=5740
        ember=noise(n,440,3860)*np.exp(-np.arange(n)/rng.uniform(275,1080))
        s.add("atmosphere",ember,frame=f,db=rng.uniform(-59,-53),pan=.34,fade=.002)
    brush(0,.88,-39,135,926,-.23)
    for f,db,size,pan in [(1,-35,1.05,-.12),(11,-39,1.36,.26),(26,-31,.77,-.28),
                          (47,-37,1.15,-.11),(76,-36,.93,.11),(89,-41,1.42,.25),
                          (214,-28.9,.92,-.25),(216,-37,1.24,-.24),(57,-35,.79,.16),
                          
                          (909,-32,.79,.14),(1081,-38,1.25,.08)]:
        china(f,db,size,pan)
    brush(212,.15,-33,74,312,-.23)
    for f,d,db in [(97,.27,-47),(256,.58,-45),(436,.67,-49),(698,.56,-49),
                   (880,.78,-43),(1048,.8,-45),(1127,.4,-45),(1459,.71,-48)]:
        brush(f,d,db,102,710)
    # The chair takes his weight as he nearly obeys.
    t=np.arange(22300)/RATE
    strain=noise(len(t),116,271)*np.sin(np.pi*t/.465)**1.3
    s.add("foley",strain,frame=1057,db=-41,pan=.15,fade=.018)
