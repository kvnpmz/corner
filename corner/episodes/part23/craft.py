from characters import resident
CAST={'R':resident}
ISOLATED_UNTIL=96000
SILENCE=[(s,0,102400) for s in ('atmosphere','music','foley')]
HIDDEN=dict(identity='Gus behind the clipboard',cover='Reverse of the order, only hands',
    tuck='Rail and fingers',foot='Last contact with the rug',treads='Gus from the knees down',
    darn='Repair detail',knock='Splayed foot insert',loss='The same detail on the return')
PRINCIPAL={'orders':'M'}
BLUE=['confer','regret','diagnosis','report']
CONTRAST=['orders','question']
SIGHTS=[('R','G',[11,54],10),('M','G',[142,366],13),('G','M',[330,1037],11),
        ('M','R',[225,400],10),('R','M',[249,400],8),('G','R',[1565,1575,1590,1602],6)]
MATCH=[1,9,21,22,59,60,64,88,111,164,198,332,368,414,425,464,545,578,590,621,
    734,817,856,895,896,939,977,1016,1073,1135,1179,1191,1204,1265,1295,
    1344,1399,1440,1512,1586,1635,1685,1707,1720,1728]
POSES={'M':[366,548,581,896,1345,1698],'G':[88,545,1145,1204,1382,1468,1698],'R':[9,422,1721]}

def check_stems(events,stems):
    import numpy as np
    a=events[0]
    assert a['speaker']=='R' and a['text']=='Movers!' and a['startSample']==0
    assert events[5]['endSample']==events[6]['startSample']
    assert not stems['music'][events[6]['startSample']:].any()
    for k in ('dialogue','premix','mix'):
        assert stems[k][:480].any() and not stems[k][a['endSample']:102400].any()
    def active(e):
        x=stems['dialogue'][e['startSample']:e['endSample']].mean(1)
        energy=(x.reshape(-1,480)**2).mean(1)
        return 10*np.log10(energy[energy>.0009].mean())
    assert active(a)>active(events[1])+2 and active(a)>active(events[3])

def check(play):
    import numpy as np
    assert play.N==1740 and play.events[-1]['text']=="He's following us."
    for k in 'MG':
        assert not play.curves[k][:60,9:13].any()
    assert np.ptp(play.curves['R'][:22,9])>.55 and not play.curves['R'][22:60,9:13].any()
    assert set(play.cut[0]['visible'])=={'R'} and play.lenses[0][2]!=play.lenses[1][2]
    assert all('R' not in play.cut[f]['visible'] for f in range(480,1622))
    assert play.cut[-1]['visible']==list('MGR')

def review(play,movie,reports):
    import json
    from pathlib import Path
    trace=json.loads((Path(__file__).parent/'checks/carry.json').read_text())
    import sound
    assert trace['timeline']==sound.digest(play.HERE/'animation.json')
    reports['matched']['load']=trace['worst']
    assert all(f in reports['matched']['frames'] for f in MATCH)
