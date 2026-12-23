from ensemble import tux,gus
from characters import house
CAST=dict(M=tux,G=gus,I=house,D=house)
ISOLATED_UNTIL=96000

def repair(key,name,raw):
    import numpy as np
    energy=np.std(raw[:len(raw)//480*480].reshape(-1,480),axis=1)
    start=max(0,np.flatnonzero(energy>energy.max()*.036)[0]-2)*480
    if name in ('onset-sh','onset-sh-light'):
        # Jean's initial fricative starts 60 ms before the automatic cut.
        # Lift only the consonant, tapering back to unity before the vowel.
        assert key=='budget'
        t=(np.arange(len(raw))-start)/48000
        peak=18 if name=='onset-sh' else 14
        db=np.interp(t,[-.060,-.040,-.026,.003,.013,.020],[0,14.5,peak,peak,12,0])
        return raw*10**(db/20)
    if name=='release-k':
        # Restore the unvoiced k in the existing Preston recording.
        # Leave every sample in the earlier trim intact.
        assert key=='card'
        end=(np.flatnonzero(energy>energy.max()*.036)[-1]+5)*480
        t=(np.arange(len(raw))-end)/48000
        db=np.interp(t,[.015,.055,.105,.17],[0,12,12,0])
        return raw*10**(db/20)
    if name=='release-p':
        # Jean's unvoiced p sits just below the usual silence trim.
        # Preserve its attack and decay. No time stretch or added sound.
        assert key=='what'
        t=(np.arange(len(raw))-start)/48000
        db=np.interp(t,[.30,.36,.59,.645,.74,.82],[0,2,2,14,14,0])
        return raw*10**(db/20)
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
PRINCIPAL=dict(rail='I',follow='M',cover='I',ask='G',answer='I',stop='M',tip='G',confide='M',encore='M')
HIDDEN=dict(house='Behind the row, facing the stage',stripe='Close insert looking down on fingers and glass',lift='Rail insert on glass, card and jacket')
POSES=dict(M=[67,569,1390,1542,1555,1585,1636],D=[678,764,981],G=[783,839,1579],I=[808])
MATCH=[59,60,64,67,423,569,727,764,783,819,876,1127,1128,1129,1130,1190,1360,1390,1462,1530,1542,1556,1566,1585,1600,1626,1636,1661]

SIGHTS=[('M','I',[0,6,13],10),('G','I',[0,5],10),('G','M',[1021,1082],10),('M','G',[1152,1181],10),
        ('M',[.56,1.028,.422],[1390,1414],13),('G',[.666,.96,.203],[1555],14),('M','D',[1453,1527,1636],14),
        ('M','G',[1577,1593,1605],10),('G','M',[1577,1593,1605],10)]

def check_stems(events,stems):
    import numpy as np
    assert events[0]['startSample']==0 and events[0]['text']=='Clap!'
    assert events[0]['endSample']<96000<events[1]['startSample']
    assert not np.any(stems['mix'][events[0]['endSample']:96000])
    assert np.std(stems['dialogue'][:480])>.002
    assert np.array_equal(stems['premix'][:102400],stems['dialogue'][:102400])

    # A truncated sh can pass a transcript check when given extra context.
    # Check its audible band in the first 60 ms of the actual dialogue stem.
    from scipy.signal import butter,sosfilt
    a=next(e['startSample'] for e in events if e['id']=='budget')
    band=butter(4,[2400,8500],fs=48000,btype='bandpass',output='sos')
    def rms(x):return np.sqrt(np.mean(x.astype(float)**2))
    window=slice(a,a+2880)
    sh=rms(sosfilt(band,stems['dialogue'][window],axis=0))
    room=rms(sosfilt(band,stems['music'][window]+stems['atmosphere'][window]+stems['foley'][window],axis=0))
    assert sh>.026 and sh>5*room,(sh,room)

    spin=slice(623*1600,764*1600)
    assert np.array_equal(stems['premix'][spin],stems['music'][spin])
    assert np.std(stems['music'][spin])>.018
    assert not np.any(stems['foley'][1557*1600:1636*1600])
    assert events[-1]['id']=='tuition' and events[-1]['endSample']<1636*1600

def check(play):
    import mesh_checks, blocking as b, numpy as np
    play.make_cast()
    mesh_checks.audit(play,[0,64,258,696,764,783,820,972,1390,1542,1555,1585,1636],floor=lambda k,f,v:b.DECK if k=='D' else 0.)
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
