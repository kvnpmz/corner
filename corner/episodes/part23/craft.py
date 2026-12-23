from characters import resident
from blocking import edit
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

SIGHTS=[(k,t,[edit(i) for i in frames],limit) for k,t,frames,limit in SIGHTS]
SIGHTS.append(('G','M',[165,202],12))
MATCH=sorted(set(map(edit,MATCH))|{69,93,95,117,145,163,202,216,232,245,260,272,314,317,
    424,437,467,468,492,495,501,514,522,527,536,539,540,834,862,1114,1130,1158,1705,1710,1722,1743,1751,1763,1779,1799})
POSES={k:list(map(edit,frames)) for k,frames in POSES.items()}

def check_stems(events,stems):
    import numpy as np
    a=events[0]
    assert a['speaker']=='R' and a['text']=='Movers!' and a['startSample']==0
    lines={e['id']:e for e in events}
    assert lines['price']['endSample']==lines['done']['startSample']
    assert not stems['dialogue'][lines['getaway']['endSample']:].any()
    assert not stems['music'][lines['done']['startSample']:].any()
    assert all(e['endSample']<=n['startSample'] for e,n in zip(events,events[1:]))
    for k in ('dialogue','premix','mix'):
        assert stems[k][:480].any() and not stems[k][a['endSample']:102400].any()
    def active(e):
        x=stems['dialogue'][e['startSample']:e['endSample']].mean(1)
        energy=(x.reshape(-1,480)**2).mean(1)
        return 10*np.log10(energy[energy>.0009].mean())
    assert active(a)>active(events[1])+2 and active(a)>active(lines['sofa'])

def check(play):
    import numpy as np
    assert play.N==edit(1740) and play.events[-2]['text']=="He's following us."
    for k in 'MG':
        assert not play.curves[k][:60,9:13].any()
    assert np.ptp(play.curves['R'][:22,9])>.55 and not play.curves['R'][22:60,9:13].any()
    assert set(play.cut[0]['visible'])=={'R'} and play.lenses[0][2]!=play.lenses[1][2]
    assert all('R' not in play.cut[f]['visible'] for f in range(edit(480),edit(1622)))
    assert [e['id'] for e in play.events]==('movers him follow remind agents nobody sofa scare price done '
        'joking wasnt ten inch hardest there back boys see following getaway').split()
    line={e['id']:e for e in play.events}
    assert all('R' not in play.cut[f]['visible'] for k in ['wasnt','hardest','boys']
               for f in range(line[k]['start'],line[k]['end']))
    assert not any(play.row('M',f)[9:13].any() for f in range(line['wasnt']['start'],line['wasnt']['end']))
    assert play.curves['M'][492,13]>.65 and play.curves['M'][501,13]<0
    assert line['following']['startSample']==edit(1571)*1600
    order=line['getaway']
    assert order['speaker']=='M' and order['text']=="Good. Don't let us get away."
    assert 1702<=order['start']<order['end']<=1768
    assert np.ptp(play.curves['M'][order['start']:order['end'],9])>.4
    assert play.cut[-1]['visible']==list('MGR')

def review(play,movie,reports):
    import json
    from pathlib import Path
    trace=json.loads((Path(__file__).parent/'checks/carry.json').read_text())
    import sound
    assert trace['timeline']==sound.digest(play.HERE/'animation.json')
    reports['matched']['load']=trace['worst']
    assert all(f in reports['matched']['frames'] for f in MATCH)

def repair(key, name, x):
    # Keep the same Pocket voice and pitch in the quick private exchange.
    import numpy as np
    import subprocess
    tempos={('remind','aside1'):1.22, ('nobody','aside1'):1.16, ('agents','aside1'):1.10}
    speed=tempos[key,name]
    data=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1',
        '-f','f32le','-ar','48000','-ac','1','-i','pipe:0',
        '-af',f'atempo={speed}','-f','f32le','pipe:1'],input=x.astype('<f4').tobytes())
    return np.frombuffer(data,dtype='<f4')
