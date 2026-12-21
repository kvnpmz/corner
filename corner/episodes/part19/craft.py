from characters import dinner, market, press
import marv_pistol
CAST = dict(M=dinner,L=market,K=market,P=press)
ISOLATED_UNTIL=96000
def inputs():
    return marv_pistol.inputs()+['episodes/part19/assets.json']

def repair(id,name,raw):
    import numpy as np
    if name=="diction2":
        return raw*np.interp(np.arange(len(raw))/48000,[0,.18,.22,.245,.41,.435],[1,2.6,2.6,.65,.65,1.95])
    assert id=='duck' and name=='releaseK1'
    # The quiet /k/ of these readings otherwise falls outside the trim threshold.
    return raw*np.interp(np.arange(len(raw))/48000,[0,.407,.432,.72],[.74,.74,3.7,3.7])

SILENCE=[(k,0,102400) for k in ('atmosphere','foley','music')]
HIDDEN=dict(barrel='Lens between geraniums',arrival='Wide car and scooter',reach='Inside the lapel',
            closeGrip='Right hand and pistol',release='Holster insert',reverse='Camera hides the eye',
            red='Order book fills the frame',longHood='Over the bonnet, side-on',
            match='Right hand accepts pen',loop='Nib on paper',above='View of signing from balcony',
            keep='Welt and pen')
PRINCIPAL=dict(alarm='M',fan='L',cover='M',hood='L',recover='L',offer='L',
               peek='L',question='L',portrait='M',**{'return':'M'})
CONTRAST=['star','alarm','portrait','cover']
BLUE=['understudy','answer']
SIGHTS=[('M',[2.32,3.51,15.5],[10,27,1623],5),('M','G',[580,646],12),
        ('G','M',[590,609],9),('L','M',[722,752,839,1410,1425],11),
        ('M','L',[755,804,817],9),('G','L',[1322,1350,1530,1562],9)]
MATCH=[4,22,59,60,98,151,197,222,411,551,818,849,998,1023,1031,1081,1116,1202,1231,1289,1551,1630,1654]
POSES={'M':[10,152,225,1028,1090,1202,1655],'L':[410,730,848,1028,1090,1202,1417],'G':[15,31,541,560,832,1530,1655]}

def check_stems(events,stems):
    import numpy as np
    assert events[0]['text']=='Duck!' and events[0]['startSample']==0
    tail=events[0]['endSample']
    for name in ('dialogue','premix','mix'):
        assert np.any(stems[name][:2400]) and not np.any(stems[name][tail:102400])
    assert not stems['music'][721*1600:].any()

def check(play):
    assert play.N==1672 and all('K' not in s['visible'] for s in play.shots)
    assert play.cut[0]['id']=='alarm' and play.cut[59]['id']==play.cut[60]['id']=='barrel'
    assert play.pose('L',849)['blink']>.99
    assert play.pose('M',1653)['gaze']<-25 and play.pose('G',1653)['smile']>.95
    assert play.pose('M',1653)['smile']>.7
    print('PASS opening, hidden Control, blink and smile')

def check_eyes(shot, opened):
    """Ordinary series colour checks in singles. Measure glass two-shots in projected pixels."""
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6 and red>2, (shot,red)
    if shot in ('alarm','return','cover','portrait'):
        # Transmission attenuates the red channel and the 80px patches can include both eyes.
        assert red>15 and contrast>20,(shot,red,contrast)
    else:
        assert min(left,right)>15,(shot,left,right)
