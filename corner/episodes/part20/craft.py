from ensemble import men, women
from characters import tux
men.SEED.setdefault("S", 2003)
CAST={"M":tux,"S":women}
ISOLATED_UNTIL=96000
SILENCE=[(k,0,64*1600) for k in ("music","atmosphere","foley")]

def check_stems(events,stems):
    import numpy as np,blocking as b
    assert not stems['music'][b.DOTS*1600:].any()
    for k in ('foley','premix','mix'):
        x=np.abs(stems[k].astype(float))
        assert x.argmax()//3200==b.FLASH,(k,x.argmax()//3200,b.FLASH)

def inputs():
    import city
    return ['library/tex/'+s+'.png' for s in city.MAPS.values()]

HIDDEN=dict(swerve="Passenger is behind opaque reverse glass, cutting to the bicycle clearing the open door.",
            drop="Ground-level view of telephone and feet, faces above frame",green="Long lens on van and signals",shoes="Foot insert only",barrel="Single arm supplied by the take",grit="Ground impact")
PRINCIPAL=dict(quote="M",street="M",escape="M",alley="M",arrival="M",shoulder="M",pitch="M",**{"return":"G"})
MATCH=(1,7,14,15,30,51,59,60,63,66,87,98,125,178,231,266,273,290,310,331,362,424,453,524,592,665,694,777,815,840,852,865,878,888,908,975,1036,1037,1067,1128,1157,1190,1191,1208,1272,1288,1344,1360,1381,1385,1398,1399,1418,1425,1426,1427,1435,1461,1507,1544,1586,1599,1617,1645,1695)
POSES=dict(M=[2,64,350,453,888,1030,1360,1381,1419,1450,1500],G=[128,410,910,1127,1586,1600,1645])
SIGHTS=[("M","G",range(1290,1345),6),("M","G",range(1685,1715),6),("G","M",range(1290,1345),7),
        ("G","M",range(670,676),6),("M",[-2.73,.007,.84],range(1400,1420),5)]
def landmarks(k,f,p):
    import screening
    face=screening.landmarks(k,f,p)
    rest=.065 if k=='M' else .098
    face['blink']=max(0,(p['blink']-rest)/(1-rest))
    return face
def check_eyes(key,opened):
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6 and contrast>11,(key,contrast)
    if key in ('quote','code','news','side','innocent','stare','defence'):
        assert red>=3 and max(left,right)>1,(key,red,left,right)
def check(play):
    import re,blocking as b
    assert all('S' not in s['visible'] for s in play.shots)
    for s in play.shots:
        if 'barrel'==s['id']:assert not s['visible'] and s['start']<b.FLASH<s['end']
    bad=[(word,e['start']) for e in play.events for word in re.findall(r'\b(?:bullshit|shit)\b',e['text'])]
    assert [w for w,f in bad]==['shit','bullshit'] and min(f for w,f in bad)>=240
    assert play.events[0]['text']=='Whatever?!' and play.events[0]['startSample']==0
    assert all(play.cut[f]['id']=='quote' for f in range(61))
    assert all(play.cut[f]['visible']==['M','G'] and b.owner(f)==('stowed','pocket') for f in range(play.N) if b.moving(f))
def review(play,movie,reports):
    import soundstage,sound,blocking as b,numpy as np
    from scipy.signal import resample_poly
    y=soundstage.decode(movie,play.N*1600)
    peak=int(abs(y).argmax()//3200)
    assert abs(peak-b.FLASH)<=1,peak
    assert not y[96000:98400].any()
    levels={}
    for e in play.events:
        if e['id'] in ('whatever','pulled','drive','call','foryou'):
            x=y[e['startSample']:e['endSample']]
            a=np.mean(x.astype(float).reshape(-1,480,2)**2,axis=(1,2))
            levels[e['id']]=dict(activeDB=float(10*np.log10(a[a>a.max()*.001].mean())),attack50=soundstage.db(x[:2400]),
                tail40=soundstage.db(x[-1920:]),dBTP4x=float(20*np.log10(abs(resample_poly(x,4,1,axis=0)).max())),takeSHA=sound.digest(e['path']))
    assert levels['whatever']['activeDB']>levels['pulled']['activeDB']
    reports['performance']['sound']=dict(peakFrame=peak,lines=levels)
