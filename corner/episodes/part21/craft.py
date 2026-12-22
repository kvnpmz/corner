from characters import dinner, lobby
CAST={'M':dinner,'B':lobby,'P':lobby}
ISOLATED_UNTIL=96000

def repair(key,name,raw):
    import numpy as np
    assert name=='rests1' and key in ('courier','job')
    # Remove only the centre of internal dead air. Keep 90ms each side.
    hot=np.flatnonzero(np.abs(raw)>.009*abs(raw).max())
    for i in np.flatnonzero(np.diff(hot)>14400)[::-1]:
        a,b=hot[i]+4320,hot[i+1]-4320
        edge=np.linspace(1,0,240)
        raw=np.r_[raw[:a-240],raw[a-240:a]*edge,raw[b:b+240]*edge[::-1],raw[b+240:]]
    return raw

def inputs():
    return ['episodes/part21/assets.json']

SILENCE=[(s,0,102400) for s in ('music','atmosphere','foley')]
PRINCIPAL={'warning':'G'}
HIDDEN={
    'approach':'Low tracking shot of a courier in profile and then from behind. Gus is behind the hood.',
    'entrance':'Under the partition at ankle level','probe':'Case foot and metal tip only',
    'abort':'Macro of the trigger', 'hold':'Thumb and lost grip', 'snap':'Foot, live bug and empty tip',
    'reprieve':'Shoes under the door'}
MATCH=[12,25,59,64,80,111,167,202,304,363,413,496,577,642,677,710,798,861,889,
       946,947,948,990,1070,1109,1174,1290,1350,1386,1492,1570,1660,1683,1694]
POSES={'M':[265,595,643,848,890,947,1580,1684,1696],'G':[12,1076,1109],'B':[33,85],'P':[128],'F':[94]}
BLUE=['warning','advice','monitor']
CONTRAST=['ready','spring','delay','breath']
SIGHTS=[('M',[.38,1.145,.451],[768,1464,1491,1579,1619],12),
        ('G',[-.45,1.072,2.83],[24],8),('G',[.25,1.072,2.83],[42],8)]

def check_stems(events,stems):
    import numpy as np
    a=events[0]
    assert a['speaker']=='G' and a['text']=='Incoming!' and a['startSample']==0
    assert a['endSample']<94000 and events[1]['startSample']==102400
    for s in ('dialogue','premix','mix'):
        assert np.any(stems[s][:480]) and not stems[s][a['endSample']:102400].any()
    assert not stems['dialogue'][events[-1]['endSample']:].any()
    assert not stems['music'][events[-1]['end']*1600:].any()
    assert not stems['foley'][(events[-1]['end']+1015)*1600:].any()
    def active(e):
        v=stems['dialogue'][e['startSample']:e['endSample']].mean(1)
        rms=np.sqrt(np.mean(v.reshape(-1,480)**2,axis=1))
        return 10*np.log10(np.mean(rms[rms>.03]**2))
    assert active(a)>active(events[1])+2

def check(play):
    import numpy as np
    assert 1500<=play.N<=1800
    assert [e['speaker'] for e in play.events]==list('GGMGMG')
    assert play.shots[0]['end']==60 and play.shots[0]['lines']==['incoming']
    assert all(play.cut[f]['camera']=='window' for f in range(60))
    assert np.ptp(play.curves['G'][:3,3])>0
    assert not play.curves['M'][play.events[-1]['end']:,9:13].any()
    assert max(play.silent['M'][-30:])>1

def check_eyes(shot,opened):
    """Keep the series bilateral test in singles. At distance also test red support,
    contrast and colour coverage across the open frames, including through glass."""
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6 and red>2,(shot,len(opened),red)
    if shot in ('warning','perch','drop'):
        # One iris can occupy fewer than fifteen vivid pixels when the whole
        # figure is visible. Check both eyes against their projected area below.
        assert red>15 and contrast>15 and np.percentile(opened[:,0],75)>28,(shot,red,contrast)
    else:
        assert min(left,right)>15,(shot,left,right)

def review(play,movie,reports):
    import numpy as np
    from screening import landmarks,project
    # On wide shots the iris occupies a different area as the camera moves.
    sizes={}
    for key in ('warning','perch','drop'):
        k='G' if key=='warning' else 'M'
        rows=reports['eyes']['measurements'][key]
        coverage=[]
        for f,blink,red,blue,contrast,l,r in rows:
            if blink>.14:continue
            points=landmarks(k,f,play.pose(k,f))['eyes']
            span=np.linalg.norm(np.diff([project(play.lenses[f],q) for q in points],axis=0))
            coverage.append([span,red/(span*.22)**2,l,r])
        v=np.asarray(coverage)
        med=np.median(v,axis=0)
        assert med[0]>30 and med[1]>.24 and min(np.percentile(v[:,2:],85,axis=0))>3,(key,med)
        sizes[key]=dict(eyeSpacing=float(med[0]),colourAreaRatio=float(med[1]),samples=len(v))
    reports['eyes']['projected']=sizes
    from test_clearance import check
    for k,frames in [('B',[30,76,87]),('F',[81,97]),('G',[1043,1070,1109]),
                     ('M',[171,304,540,593,642,848,861,884,947,1122,1261,1683,1698])]:
        for f in frames:check(play,f,k)
