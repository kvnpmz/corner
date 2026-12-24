"""Camera coverage and continuity checks."""
from pink_coupe.cabin import FLOOR as FOOTWELL

HIDDEN={
    'spin':'Hands and lock.',
    'miss':'Macro of the dial and catch.',
    'last':'Both latches, with his hands.',
    'contents':'Overhead insert of the open case.',
    'owner':'Nameplate on the end of the case.',
    'lift':'Bottle and the recess under it.',
    'seat':'Insert of the bottle going home.',
    'snap':'Lid and hands.',
    'drive':'Behind the coupe, hearing Gus inside.'
}
def floor(k,f,xyz):
    return FOOTWELL if f>=1247 else 0.

MATCH=[0,13,32,55,95,157,192,253,275,323,420,441,447,470,484,551,601,631,
       728,820,900,933,973,974,1001,1015,1032,1062,1117,1158,1174,1176,1207,1216,1246,1247,1281,1282,1314,1403,1445,1446,1515,1532]

def repair(key,name,raw):
    # Cut only the centres of the two silent intervals, preserving the consonants
    # of the original Javert take and leaving space for the ignition to turn over.
    import numpy as np
    assert (key,name)==('hours','meter')
    x=raw.copy()
    for a,b in [(150,169),(66,91)]:
        i,j=a*1600,b*1600
        assert abs(x[i:j]).max()<.003
        x=np.r_[x[:i],x[j:]]
        x[i-96:i]*=np.linspace(1.,0.,96)
        x[i:i+96]*=np.linspace(0.,1.,96)
    return x

def crossings(f,people):
    """Check the actual skinned hand meshes against the objects they touch."""
    from model import Mesh,rx
    import mesh_checks
    import cases as c
    import play
    def lid(second=False):
        m=Mesh()
        angle=rx(-c.lid(f))
        with m.at(c.at(f,[0,.093,-.15],second),c.TILT@angle):
            m.box([0,.044,.15],[.432,.02,.3],'995132')
            m.box([0,.054,.15],[.414,.004,.279],'ba774a')
        return m
    if f<53:
        yield 'Marv hands',mesh_checks.hands(people['M'][1],play.cast['M']),'near lid',lid(),.003
        yield 'Marv hands',mesh_checks.hands(people['M'][1],play.cast['M']),'far lid',lid(True),.003
    if 'G' not in people:
        return
    pose,m=people['G']
    fingers=mesh_checks.hands(m,play.cast['G'])
    if f<53 or 567<=f<617 or 1228<=f<1247:
        yield 'Gus hands',fingers,'near lid',lid(),.004
    if 180<=f<515:
        head=m.batches[play.cast['G'].design['maps']['head']][0]
        yield 'Gus face',head,'near lid',lid()
    if 1083<=f<1133 or 1174<=f<1216:
        bottle=Mesh()
        with bottle.at(c.CASE,c.TILT):
            c.bottle(bottle,f,True,False)
        yield 'Gus grip',fingers,'lotion',bottle,.002

def check(play):
    import numpy as np
    from model import A
    import look, cases as c, blocking as b, subtitles
    line={ev['id']:ev for ev in play.events}
    shots={s['id']:s['start'] for s in play.shots}
    captions=subtitles.read((play.HERE/'candidate.srt').read_text())
    assert 1518<=play.N<=1548
    assert shots['owner']==next(t['start'] for t in captions if t['text']=='your case?')
    assert shots['owner']==line['reply']['start']+74  # first "your" begins 2.47 s into Jean's read
    assert shots['lotion']<next(t['start'] for t in captions if 'your lotion?' in ' '.join(t['text'].split()))
    assert next(t['start'] for t in captions if t['text']=='Corporate wellness.')==line['wellness']['start']
    # Either out of the frustum or on the blind side of the leather end panel.
    for f,(eye,aim,angle) in enumerate(play.lenses[:shots['owner']]):
        if eye[0]<=c.CASE[0]+.2231:
            continue
        vp=look.view(eye,aim,angle,9/16)[0]
        corners=A([vp@np.r_[c.at(f,[.2231,y,z]),1.] for y in (.02,.072) for z in (-.076,.076)])
        assert any(np.all(s*corners[:,axis]>corners[:,3]) for s in (-1,1) for axis in (0,1,2)),f
    assert not any(line['cheat']['end']<=t<line['seven']['start'] for t in c.TICKS)
    assert c.catch(441,1)>50 and c.catch(448,1)==0
    assert line['two']['start']<c.BACK<min(c.CLICKS)<max(c.CLICKS)<line['one']['start']
    assert c.step(420)-c.step(474)==1 and all(c.catch(490,j)>140 for j in [0,1])
    assert c.lid(560)==0 and c.lid(630)>90 and c.lid(c.SNAP)==0
    assert c.raised(1116)==1 and c.raised(1207)==0
    assert c.SNAP==shots['wheel'] and 150<=b.PLATE-line['reply']['end']<=240
    assert shots['drive']==b.PLATE and line['hours']['start']-b.PLATE>=30
    assert captions[-2]['start']==b.AWAY and captions[-3]['start']<b.IGNITION<b.AWAY
    assert all(b.travel(f)==0 for f in range(b.PLATE,b.AWAY+1))
    # In this close-up even a camera retreat reads as the car rolling.
    assert all(all(np.array_equal(a,z) for a,z in zip(play.lenses[f],play.lenses[b.PLATE]))
               for f in range(b.PLATE,b.AWAY+1))
    assert b.travel(b.AWAY+1)>0 and b.travel(play.N-1)>7
    packed=line['wellness']
    assert [e['id'] for e in play.events if e['start']>=line['reply']['end'] and e['end']<=line['hours']['start']]==['wellness']
    assert shots['seat']<=packed['start']<packed['end']<=shots['snap']<c.SNAP
    assert c.raised(packed['start'])==1 and c.raised(packed['end'])==0
    assert all(c.lid(f)>90 for f in range(packed['start'],packed['end']))

def check_stems(events,stems):
    from cases import TICKS,BACK,CLICKS,SNAP
    import blocking as b
    import numpy as np
    fx=stems['foley']
    for f in [13,32,*TICKS,447,BACK,*CLICKS,SNAP,b.IGNITION]:
        assert np.std(fx[f*1600:(f+1)*1600])>.001,f
    line={ev['id']:ev for ev in events}
    voice=stems['dialogue']
    for before,after in [('reply','wellness'),('wellness','hours')]:
        assert not voice[line[before]['endSample']:line[after]['startSample']].any()
    music=stems['music']
    pull=b.AWAY*1600
    assert not music[:pull].any() and np.std(music[pull:pull+1600])>.001
    # Keep the rhyme well above the only music cue, including the very last word.
    for a,z in [(b.AWAY,b.AWAY+33),(b.AWAY+33,line['hours']['end'])]:
        window=slice(a*1600,z*1600)
        assert .001<np.std(music[window])<np.std(voice[window])*.24
