from ensemble import tux,gus
from characters import house
CAST=dict(M=tux,G=gus,I=house,D=house)
ISOLATED_UNTIL=96000

def repair(key,name,raw):
    import numpy as np
    energy=np.std(raw[:len(raw)//480*480].reshape(-1,480),axis=1)
    start=max(0,np.flatnonzero(energy>energy.max()*.036)[0]-2)*480
    if name=='downbeat':
        # Keep the aspirated k and lose just the preroll.
        return raw[start+1104:]
    if name=='tip-pauses':
        # Tighten only the rests after Marv, tip and her. Keep all spoken samples.
        assert key=='tip'
        for a,b in [(270,372),(178,205),(97,125)]:
            i,j=start+480*a,start+480*b
            assert np.max(abs(raw[i:j]))<.016*np.max(abs(raw))
            raw=np.r_[raw[:i],raw[j:]]
            raw[i-96:i]*=np.linspace(1,0,96)
            raw[i:i+96]*=np.linspace(0,1,96)
        return raw
    if name=='cue':
        for a,b in [(64,84),(27,37)]:
            i,j=start+1600*a,start+1600*b
            assert np.max(abs(raw[i:j]))<.016*np.max(abs(raw))
            raw=np.r_[raw[:i],raw[j:]]
            raw[i-96:i]*=np.linspace(1,0,96)
            raw[i:i+96]*=np.linspace(0,1,96)
        return raw
    raise ValueError(name)

SILENCE=[(s,0,102400) for s in ['foley','music','atmosphere']]
PRINCIPAL=dict(rail='I',follow='M',cover='I',ask='G',answer='I',stop='M',tip='G',confide='M',encore='G')
HIDDEN=dict(house='Behind the row, facing the stage',stripe='Close insert looking down on fingers and glass',lift='Rail insert on glass, card and jacket')
POSES=dict(M=[67,1390,1553,1636],D=[678,764,981],G=[783,839],I=[808])
MATCH=[59,60,64,67,423,727,764,783,819,876,1360,1390,1462,1553,1585,1636,1661]

SIGHTS=[('M','I',[0,6,13],10),('G','I',[0,5],10),('G','M',[1021,1082],10),('M','G',[1152,1181],10),
        ('M',[.56,1.028,.422],[1390,1414],13),('G',[.667,.96,.203],[1585],14),('M','D',[1453,1527],14)]

def check_stems(events,stems):
    import numpy as np
    assert events[0]['startSample']==0 and events[0]['text']=='Clap!'
    assert events[0]['endSample']<96000<events[1]['startSample']
    assert not np.any(stems['mix'][events[0]['endSample']:96000])
    assert np.std(stems['dialogue'][:480])>.002
    assert np.array_equal(stems['premix'][:102400],stems['dialogue'][:102400])

def check(play):
    import mesh_checks, blocking as b, numpy as np
    play.make_cast()
    mesh_checks.audit(play,[0,64,258,696,764,783,820,972,1390,1553,1636],floor=lambda k,f,v:b.DECK if k=='D' else 0.)
    assert play.N==1687 and play.cut[-1]['visible']==['G','M']
    for f in [0,53,63,64,67,86,986,1102,1636,1661,1686]:
        for k in (['I','M','G'] if f<96 else ['M']):
            pose,batch=play.person(k,f)
            hands=[v for v in batch.batches['flesh'] if np.allclose(v[:,11],5)]
            assert len(hands)==2
            distance=max(v[:,0].min() for v in hands)-min(v[:,0].max() for v in hands)
            assert (distance<.001)==(f in b.HITS[k]),(k,f,distance)
    print('PASS joins, costume, boot height, palm planes, opening and closing contacts')

def check_eyes(shot,opened):
    """Full figures and profiles have much smaller iris projections than singles."""
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6 and red>2 and contrast>12,(shot,len(opened),red,contrast)
    if shot in ('orbit','bow'):
        # D has her own make-up and turns completely away. Inspect her lit face and full silhouette.
        assert contrast>20 and np.percentile(opened[:,0],75)>10,(shot,red,contrast)
    elif shot in ('rail','follow','tip','encore'):
        assert min(left,right)>4 and left+right>15 and contrast>14,(shot,left,right,contrast)
    else:
        assert min(left,right)>15,(shot,left,right)
