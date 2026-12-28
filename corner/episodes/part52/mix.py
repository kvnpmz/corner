"""Skyline climbing from an open car. Gravel, wind, clockworks and brass."""
from math import pi
import numpy as np
import sound,marv_pistol
from blocking import BANG
R=48000
tau=pi*2
GAIN=.84

def levels(event):
    return dict(db=-17.6 if event['id'] in ('after','drop','soap','sorry') else -17.85,pan=-.038 if event['speaker']=='M' else .038)

def process(event,x):
    from scipy.ndimage import maximum_filter1d,gaussian_filter1d
    dry=sound.speech(x)
    if event['speaker']=='M':
        envelope=maximum_filter1d(abs(dry),size=589)
        dry=dry*gaussian_filter1d(np.minimum(1.,4.2*dry.std()/np.maximum(envelope,1e-8)),72)
    return dry

def design(s):
    rng=np.random.default_rng(5201)
    def tap(f,hz,db,life=.032,dust=.42,pan=.04,delay=0):
        t=sound.clock(life*5)
        a=t*tau*hz
        x=(np.sin(a)+.56*np.sin(a*1.677)+.21*np.sin(a*2.327))*np.exp(-t/life)
        x+=dust*sound.air(rng,len(t),370,5200)*np.exp(-t*3/life)
        s.add('foley',x,frame=f,offset=delay,db=db,fade=.001,pan=pan)
    def grit(f,db,n):
        tap(f,138,db,.044,.77,-.09)
        for i in range(n):
            tap(f,rng.uniform(549,2731),db-rng.uniform(10,17),rng.uniform(.009,.028),1.18,rng.uniform(-.23,.23),int(rng.uniform(50,8901)))
    # Updraft and traffic. Leave a draft in the pause before the shoes hit.
    s.fx('traffic',db=-48)
    t=np.arange(s.samples)/R
    gust=.66+.15*np.sin(t*2.006)+.14*np.cos(3.8*t)+.166*np.sin(1.027*t)
    wind=(sound.air(rng,len(t),82,583)+.26*sound.air(rng,len(t),730,2490))*gust
    s.add('atmosphere',wind,db=-43.5,fade=.26)
    source=sound.raw('audio/music/skyline_car.mp3')
    start=round(19.26*R)
    music=source[start:start+s.samples-63*1600]
    film=np.arange(len(music))/1600+63
    thin=sound.filt(music,[394,3600])
    env=np.interp(film,[63,85,103,290,350,451,475,524,573,853,888,918,945,962,1018,1031,1057,1137,1196,1241,1310,1400,1438,1487,1516,1635,1685,1752,1755],[-30,-30,-39,-38,-39,-40,-44,-43,-38,-39,-35,-38,-33,-42,-43,-34,-37,-39,-41,-56,-45,-40,-38,-38,-40,-43,-43,-45,-55])
    # Keep the consonants at the end of Gus's question clear of the car radio.
    env-=np.interp(film,[409,421,445,462],[0,6,6,0])
    opening=np.interp(film,[1752,1755],[0,1])
    x=sound.norm(thin,0)*10**(env/20)*(1-opening)+sound.norm(music,0)*opening*10**(-20.85/20)
    s.add('music',x,frame=63,db=20*np.log10(x.std()),fade=.012,pan=.023)
    # The skid, air rushing past and abrupt cuff contact.
    grit(0,-30,16)
    grit(6,-29,21)
    s.fx('cloth',7,db=-31,seconds=.663)
    grit(12,-34,10)
    tap(27,232,-25,.043,.92)
    s.fx('cloth',25,db=-33,seconds=.312)
    s.fx('cloth',473,db=-44,seconds=.645)
    s.fx('cloth',573,db=-42,seconds=.45)
    s.fx('cloth',801,db=-41,seconds=.6)
    grit(937,-38,8)
    grit(1030,-38,8)
    for f in [298,328,1169,1196]:
        tap(f,650,-37,.051,.51,-.11)
        tap(f,1305,-41,.029,.25,-.11,451)
    # A ratchet spinning up, coasting and seating in its next notch.
    for j in range(36):
        f=959+int(j*1.732)
        tap(f,834+(j%2)*302,-38.7+2*np.sin(j*.082),.019,.57,.06)
        if j%6==1: tap(f,222,-37,.027,.78,-.035)
    tap(983,367,-30,.059,.4)
    tap(1020,282,-31,.083,.7)
    s.fx('cloth',1241,db=-37,seconds=.51)
    grit(1262,-34,7)
    s.fx('cloth',1262,db=-32,seconds=.79)
    grit(1293,-25.6,27)
    tap(1294,92,-30,.079,.25)
    for f in [1397,1412,1443,1501,1519,1621,1635]:grit(f,-35,6)
    for f in [1418,1426,1431]:
        tap(f,330,-31.2,.05,.61,.19)
        tap(f,1718,-35.2,.06,.71,.2,583)
        tap(f,660,-34,.033,.41,.21,1927)
    s.fx('cloth',1441,seconds=.39,db=-36)
    tap(1453,1920,-38,.029)
    shot=sound.raw(marv_pistol.SOUND)[30*1600:57*1600].copy()
    s.add('foley',shot,frame=BANG-1,db=-25.7,pan=-.018,fade=.003)
    s.add('atmosphere',sound.filt(shot,[133,2570]),frame=BANG+2,db=-34,pan=.23)
    tap(BANG+1,1706,-31,.089,.51,.18)
    for f,db in [(1481,-29),(1484,-34),(1486,-38)]:
        tap(f,630,db,.043,.61,.19)
        tap(f,2130,db-6,.071,.58,.179,510)
    s.fx('cloth',1478,seconds=.51,db=-37)
    tap(1496,155,-34,.06,.31)
    for f,d in [(1498,.58),(1628,.51)]:
        t=sound.clock(d)
        x=np.sin(tau*433*t+13*np.sin(t*76))+.44*np.sin(tau*869*t)+.19*sound.air(rng,len(t),220,1920)
        s.add('foley',x*np.sin(pi*t/d)**2,db=-39,frame=f)
    tap(1644,84,-27,.08,.43)
    tap(1645,582,-33,.041,.71)
    # Two strokes and the spring on Gus's radio switch.
    t=sound.clock(2.28)
    bell=sum(w*np.sin(tau*t*hz)*np.exp(-t/d) for w,hz,d in [(1,318,1.1),(.53,318.83,1.13),(.49,159,.93),(.73,381,.68),(.45,475,.67),(.52,639,.54),(.33,844,.38),(.29,1251,.23),(.13,1783,.15)])
    for f in (1650,1700):
        s.add('foley',bell,db=-36.6,frame=f,fade=.006,pan=-.15)
        tap(f,980,-40,.042)
    for f in [1655,1695,1713,1753]:
        tap(f,865,-35,.017,.72,-.19)
        u=sound.clock(.092)
        s.add('foley',sound.air(rng,len(u),670,3619)*np.exp(-39*u),frame=f,db=-37,pan=-.14,fade=.003)
