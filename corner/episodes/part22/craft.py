from ensemble import tux
CAST = {"M": tux}
ISOLATED_UNTIL = 96000

def repair(key,name,raw):
    # Select the second call, cutting in the long silence. No pitch/time processing.
    assert key=="meat" and name=="second1"
    return raw[len(raw)//2:]

SILENCE=[(k,0,105600) for k in ('atmosphere','music','foley')]
HIDDEN={'beam':'Torch insert on the grille below his waist.','ring':'Fingertip and lid in macro.'}
POSES={'M':[6,195,303,539,666,837,1049,1349,1379,1392,1409,1485]}
MATCH=[6,16,59,60,181,303,411,512,650,751,837,891,1044,1138,1254,1320,1349,1378,1379,*range(1385,1401),1409,1485,1554,1559]
SIGHTS=[('M',[.34,.907,-.089],[520,547,555],12),
        ('M',[-.085,.67,-.326],[1330,1354,1368],10),
        ('M',[.13,.30,0],[1479,1483,1492,1507,1559],10)]
CONTRAST=['ledger','lullaby','faith']

def check_stems(events,stems):
    import numpy as np
    first=events[0]
    assert first['text']=='Kitty!' and first['speaker']=='M' and first['startSample']==0
    assert events[1]['startSample']==105600 and first['endSample']<92000
    for k in ('premix','dialogue','mix'):
        assert stems[k][:960].any() and not stems[k][first['endSample']:105600].any()
    end=events[-2]['end']*1600
    assert not stems['music'][end:].any()
    assert not stems['atmosphere'][end:events[-1]['startSample']].any()
    assert not stems['premix'][end:end+76*1600].any()
    def level(a):
        x=stems['dialogue'][a['startSample']:a['endSample']]
        ms=(x.reshape(-1,480,2)**2).mean((1,2))
        return 10*np.log10(ms[ms>.001].mean())
    assert level(first)>level(events[1])+2 and level(first)>level(events[-1])+2

def check(play):
    import numpy as np
    assert 1500<=play.N<=1800
    assert all(s['visible']==['M'] for s in play.shots)
    assert all(play.cut[f]['id']=='carpet' for f in range(60))
    assert np.all(np.diff([a[0][2] for a in play.lenses[:60]])>0)
    assert not play.curves['M'][14:60,9:13].any()
    assert play.shots[-1]['id']=='lane'
    for f in range(play.shots[-1]['start'],play.N):
        assert all(np.array_equal(a,b) for a,b in zip(play.lenses[f],play.lenses[-1]))

def check_eyes(shot,opened):
    import numpy as np
    red,_,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6 and red>2,(shot,len(opened),red)
    if shot=='carpet':
        assert max(left,right)>15 and contrast>17,(shot,left,right,contrast)
    elif shot in ('survey','lane','supper','witness','objection'):
        # At full length the vivid-pixel mask can be smaller than 15 pixels per eye.
        assert contrast>13 and np.percentile(opened[:,0],75)>10,(shot,red,contrast)
    else:assert min(left,right)>15,(shot,left,right)
