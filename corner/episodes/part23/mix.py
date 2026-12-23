"""A short bass tail, then only the sound of work. 'At Their Service' ends on the D."""
import numpy as np
from scipy.signal import butter,sosfiltfilt
import sound
from blocking import FLIGHT,footprints,SHIFT,edit
GAIN=4.8
RATE=48000

def levels(e):
    i=e['id']
    return dict(db=dict(movers=-14,him=-20.2,follow=-18,sofa=-17,scare=-20,price=-16.8,done=-16,
        remind=-19.3,agents=-18.5,nobody=-19.1,joking=-20.4,wasnt=-17.7,hardest=-18.4,boys=-18.9,
        ten=-20.5,inch=-18.6,there=-18,back=-18.5,see=-18.3,following=-17.7,getaway=-20.2)[i],
        pan=.22 if i in ('hardest','boys') else {'M':-.077,'G':.09,'R':.015}[e['speaker']],fade=.0016)

def process(e,x):
    y=sound.speech(x)
    if e['id']=='see':y=.84*y+.34*sound.filt(y,2200,'highpass')
    if e['id']=='agents':
        # The weak "it's a" sits under the paper. Ride that syllable group only.
        y*=np.interp(np.arange(len(x)),[0,54500,57100,68100,70300,len(x)],[1,1,1.65,1.65,1,1])
    if e['id']=='joking':
        y=.65*y+.68*sosfiltfilt(butter(2,1950,'highpass',fs=RATE,output='sos'),y)
    if e['id'] in ('hardest','boys'):
        y=sosfiltfilt(butter(2,[80,5600],'bandpass',fs=RATE,output='sos'),y)
    if e['id'] in ('scare','ten','him','remind','nobody'):
        y=.58*y+.30*sound.filt(y,[205,6200])+.43*sound.filt(y,2800,'highpass')
    return y
def reflection(session,e,x):
    if e['id']=='movers':return
    if e['id'] in ('hardest','boys'):
        session.add('atmosphere',sound.filt(x,3100,'lowpass'),line=e['id'],offset=48*53,db=-34,pan=-.31)
    for ms,db,pan in [(39,-39,.35),(87,-42,-.38),(141,-45,0)]:
        session.add('atmosphere',sound.filt(x,2950,'lowpass'),line=e['id'],offset=48*ms,db=db-(7 if e['id']=='agents' else 0),pan=pan)

def design(session):
    rng=np.random.default_rng(2323)
    def clock(seconds):
        return np.arange(int(seconds*RATE))/RATE
    def air(t,lo,hi):
        return sound.filt(rng.standard_normal(len(t)),[lo,hi])
    def tone(t,hz):
        return np.sin(2*np.pi*hz*t)
    def hit(f,x,db=-34,pan=0,fade=.004):
        session.add('foley',x,frame=edit(f),db=db,pan=pan,fade=fade)
    def ring(f,freq,db,pan,d=.20):
        t=clock(d)
        hit(f,sum(tone(t,freq*h)*g*np.exp(-t*a/d) for h,g,a in [(1,1,6),(1.62,.46,9),(3.12,.28,14),(4.4,.12,8)])+
            air(t,310,4400)*np.exp(-t*188),db,pan,.001)
    def swish(f,d,db,pan=0,low=430,high=3300):
        t=clock(d)
        hit(f,air(t,low,high)*np.sin(t*np.pi/d)**1.52*(1+.25*tone(t,12)),db,pan)
    def breath(f,d,k,db=-31):
        t=clock(d)
        b=k=='G'
        hum=123 if b else 94
        wave=air(t,280,1150 if b else 790)+.34*air(t,1260,3500)
        throat=sum(tone(t,h*hum*(1-.08*t/d)+1.25*tone(t,4.1))*(.71**h) for h in range(1,7))
        effort=wave+.135*throat*np.exp(-t*5)
        hit(f,effort*np.sin(np.pi*(t/d)**.76)**1.3*(1+.08*tone(t,9)),db,.29 if b else -.33,.019)
    def strain(f,d,db,pan=0):
        t=clock(d)
        phase=np.cumsum((136+52*t/d+14*tone(t,6.3)+4*tone(t,15))/RATE)
        groan=sum(tone(phase,n)*.68**n for n in range(1,7))
        hit(f,(groan+.37*air(t,60,1350))*(.54+.4*tone(t,16))*(.24+.76*tone(t,3)**2)*np.sin(t*np.pi/d)**.6,db,pan,.014)
    def shoe(f,k,light=False):
        side=.26 if k=='G' else -.24
        ring(f,357 if light else (86 if k=='G' else 115),-37 if light else -34,side,.117 if light else .17)
        swish(f,.095,-42 if light else -38,side,450,3180 if light else 1270)
        if light:ring(f+2,590,-42,side,.09)
    def squeal(f,d,db):
        t=clock(d)
        hit(f,tone(t,722+107*tone(t,4.2)+t*120)*np.sin(np.pi*t/d)**2+.081*air(t,410,1700),db,.18)
    # The previous room and Foley waveforms follow the original action.
    # Overlap a short piece of room at the front to extend the setup.
    t=clock((session.samples-SHIFT*1600)/RATE-2.14)
    for pan in [-.55,.55]:
        room=air(t,64,310)+.031*air(t,890,1900)
        session.add('atmosphere',room,frame=64+SHIFT,db=-51,pan=pan,fade=.22)
        session.add('atmosphere',room[5*RATE:5*RATE+SHIFT*1600+10560],frame=64,db=-51,pan=pan,fade=.22)
    # Muted bass strings, brushed offbeat, a pair of dry vibraphone notes.
    stop=next(e['startSample'] for e in session.events if e['id']=='done')
    for n in range(64):
        if n==44:foley_state=rng.bit_generator.state
        f=65+n*8
        if f*1600>=stop:break
        t=clock(.41)
        pitch=[82.407,123.47,155.56,116.54,82.407,98.,103.826,77.78][(n//2)%8]
        if n%2==0:
            x=sum(tone(t,pitch*i+.15*tone(t,5))*np.exp(-t*(8+2*i))/i for i in range(1,7))
            session.add('music',x,frame=f,db=-32 if n%4==0 else -36,pan=-.11,fade=.007)
        elif n%4==3:
            session.add('music',air(t,2200,7200)*np.exp(-35*t),frame=f,db=-48,pan=.24,fade=.002)
        if n in (3,5,15,29,35,37,42):
            freq={3:622,5:659,15:494,29:392,35:311,37:330,42:415}[n]
            session.add('music',(tone(t,freq)+.24*tone(t,2.01*freq))*np.exp(-6*t),frame=f,db=-39,pan=.22)
    rng.bit_generator.state=foley_state
    session.stems['music'][stop-320:stop]*=np.linspace(1,0,320)[:,None]
    session.stems['music'][stop:]=0
    swish(65,.31,-38,.24);swish(153,.74,-37,.22,1600,5500)
    ring(197,256,-35,.24);swish(183,.38,-39,.3)
    for f in (207,218,226,237):shoe(f,'M' if f%2 else 'G')
    shoe(435,'R',True)
    swish(490,.84,-34);swish(527,.53,-33,.18)
    ring(546,220,-34,-.25);ring(550,164,-35,.13)
    for f,d,k,db in [(503,.73,'M',-31),(540,.69,'G',-32),(559,1.23,'M',-29),(581,1.16,'G',-29),
        (618,.72,'M',-29),(692,.54,'G',-29),(724,.67,'M',-32),(777,1.42,'G',-30),(806,1.24,'M',-28),
        (860,.92,'G',-29),(867,.84,'M',-31),(924,.75,'G',-30),(926,.71,'M',-30),(985,.68,'G',-32),
        (1055,.79,'M',-31),(1091,.75,'G',-31),(1127,.81,'M',-31),(1188,.71,'G',-30),(1234,.84,'M',-31),
        (1298,.65,'G',-30),(1341,1.03,'M',-29),(1350,.91,'G',-30),(1418,.73,'G',-31),(1453,.91,'M',-31),
        (1526,.58,'M',-32),(1616,.83,'G',-31),(1656,.74,'M',-33),(1682,.74,'G',-32)]:
        breath(f,d,k,db)
    for f,d in [(563,.77),(588,.95),(713,.52),(795,1.29),(845,1.52),(953,.88),(1100,.83),(1163,.46),(1335,.81),(1417,.62),(1468,.62),(1534,.55),(1652,.61),(1685,.76)]:
        strain(f,d,-32 if f!=953 else -29)
    for k in 'MG':
        for s in [-1,1]:
            for a,b,*_ in footprints(k,s)[1:]:
                shoe(b,k)
                if a>1320 and k=='G':swish(a,.28,-39,.17)
    for f,d in [(581,.28),(730,.17),(869,.24),(1110,.19),(1184,.14),(1194,.18),(1329,.25),(1458,.18),(1690,.25)]:
        squeal(f,d,-39)
    ring(896,186,-26,.3,.27);ring(897,294,-34,.12)
    swish(954,.69,-35,.21,130,2800)
    ring(1182,236,-35,.25)
    shoe(1720,'R',True)
    ring(1728,2160,-37,.19,.264);ring(1729,3265,-42,.13,.18)

    # Leave the swish audible behind the explanation of the disguise.
    cue=next(e for e in session.events if e['id']=='agents')
    a,b=cue['startSample'],cue['endSample']
    for k,level in (('foley',.26),('music',.47)):
        window=np.arange(a-4800,b+4800)
        session.stems[k][window]*=np.interp(window,[a-4800,a,b,b+4800],[1,level,level,1])[:,None]
    # Pull back the shoe noise for the whispered question.
    a,b=edit(1491)*1600,edit(1525)*1600
    session.stems['foley'][a:b]*=np.interp(np.arange(a,b),[a,a+7200,b-7200,b],[1,.37,.37,1])[:,None]
    # Marv catches his breath between "Good" and the order. Leave the last step clear.
    a,b=1735*1600,1773*1600
    session.stems['foley'][a:b]*=np.interp(np.arange(a,b),[a,a+6000,b-8000,b],[1,.52,.52,1])[:,None]
