"""Inside a concrete car park. Steel, terrycloth, leather and one brass bell."""
import numpy as np
import sound
import marv_pistol
from blocking import BANG

GAIN=.92


def levels(event):
    return dict(db=-17.16 if event['id'] in ('bottle','generals','hands','days') else -17.49,
                pan=-.047 if event['speaker']=='M' else .047)


def process(event,x):
    y=sound.speech(x)
    if event['id']=='generals':
        # The second "the" is quiet against the radio. Match the first
        # article, returning to unity before the stress on "generals".
        sec=np.arange(len(y))/sound.rate
        gain=np.interp(sec,[1.26,1.30,1.385,1.417],[0,7,7,0])
        y=y*10**(gain/20)
    return y


def design(s):
    rng=np.random.default_rng(5500)
    s.fx('room',db=-47.5)
    s.fx('traffic',db=-52.0)
    # The same record is running even when we can only hear the fans.
    s.radio('audio/music/skyline_car.mp3',start=3.60,db=-33.2,heard='near',under=.62,
        then=[(283,'muffled',-38,21),(459,'near',-32,16),(597,'distant',-36,12),
              (952,'near',-32,8),(1072,'distant',-42,10),(1230,'near',-38,6),
              (1379,'near',-31,12),(1540,'distant',-68,19),(1620,'full',-24.85,3)],
        pan=-.053,fade=.033)

    def ring(f,hz,db,life=.072,kind=0,pan=0.):
        t=sound.clock(life*4.3)
        a=2*np.pi*hz*t
        y=(np.sin(a)+.34*np.sin(a*1.008)*np.cos(31*t)) * np.exp(-t/life)
        y+=(.58*np.sin(a*2.37)+.31*np.sin(a*4.11))*np.exp(-1.83*t/life)
        y+=sound.air(rng,len(t),566,7200)*np.exp(-t*15/life)*(.65+kind)
        s.add('foley',y,db=db,frame=f,pan=pan,fade=.001)
    def foot(f,db,pan):
        t=sound.clock(.138)
        r=sound.air(rng,len(t),86,277)*np.exp(-41*t)
        r+=.37*sound.air(rng,len(t),586,1890)*np.exp(-36*t)
        s.add('foley',r,frame=f,db=db,pan=pan,fade=.003)
    for f in (6,50,176,212,294,469,527,588,804,838,866,896,1066,1155,1178,1211,1329):
        s.fx('cloth',f,seconds=.37,db=-39)
    for f in (22,290,310,499,548):
        ring(f,463,-38 if f!=548 else -32,.066,.8,.22)
    for f in (315,502,549,1039,1052):
        s.fx('knock',f,seconds=.19,db=-31,pan=-.18)
    s.fx('click',889,db=-33)
    s.fx('click',930,db=-35)
    foot(1168,-32,-.06)
    s.fx('latch',1173,db=-32)
    bang=sound.raw(marv_pistol.SOUND)[31*sound.spf:47*sound.spf]
    s.add('foley',bang,frame=BANG,db=-26,fade=.0004)
    s.add('atmosphere',sound.filt(bang,[148,2100]),frame=BANG+3,db=-36.4,fade=.0015)
    ring(BANG+1,827,-28.7,.32,.2,.15)
    ring(BANG+1,1229,-33,.26,0,.12)
    s.fx('latch',1230,db=-32)
    for f in (1382,1559,1620):
        s.fx('latch',f,db=-26.5)
        ring(f,208,-32,.081,1.2)
    for f in (1410,1560,1620):
        s.fx('door',f,db=-26 if f==1560 else -29)
        ring(f,82,-29,.155,1.1)
    for i,f in enumerate([1394,1403,1411,1419,1427,1435,1444,1518,1526,1534,1543,1551]):
        foot(f,-30-.97*(i%4),.14 if i%2 else -.12)
    for f in [1449,1457,1470,1484,1497,1535,1703,1717,1733]:
        s.fx('cloth',f,db=-32,seconds=.33)
    for f in range(1634,1687,5):
        foot(f,-29-.019*(f-1634),.17-(f-1634)*.008)
    for f in range(1656,1698,3):
        foot(f,-32,.12)
    # Applause spreads outward. No crowd voices.
    for i,f in enumerate([1669,1675,1681,1682,1687,1691,1693,1695,1701,1702,1709,1711,1715,1718,1722,1725,1726,1732,1734,1737,1741,1742,1744,1748,1751,1755,1757,1760,1763,1766]):
        t=sound.clock(.119)
        x=sound.air(rng,len(t),480+rng.random()*460,4800)
        x*=np.exp(-t*38)+.6*np.exp(-((t-.022)/.008)**2)
        s.add('foley',x,frame=f,db=-36+2.8*rng.random(),pan=(-1)**i*.53,fade=.0008)
    y=s.stems['foley']
    y[:]=.439*np.tanh(y/.52)
