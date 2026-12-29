"""The visiting team and the referee."""
from characters import ringside
CAST = dict.fromkeys("ARD",ringside)

SILENCE=[('dialogue','line.hands.end',None)]
LANDS=[('foley','moment.bang'),('foley','moment.burst')]
HIDDEN={
 'hands':'Looking down over the championship belt at both open palms.',
 'return':'Insert of the pail landing on the hood, no face in shot.',
 'dip':'Follow the hand in the bucket.',
 'label':'A full-frame insert to read LOTION.',
 'pat':'Marv taps the hood twice, framed from the elbow down.',
 'leather':'The passenger headrest past the dashboard.',
 'eleven':'Exactly the same view of the empty seat.',
 'rule':'The door is the point of the rule.',
 'ready':'Past the shoulders of the men down the lane, away from camera.',
 'bell':'The moving hub of the bell.',
 'slippers':'From the legs down to the pompons on his slippers.',
 'stow':'Insert of the pistol going back at his hip.',
 'march':'The slab occludes the men in file.',
 'last':'Gus passes out of view behind the door.',
 'seal':'The closed door, no people in frame.',
 'burst':'The door hides the runner at first.',
 'flight':'The runner passes the lens and gives way to the doctors.'
}

def landmarks(k,f,p):
    import screening
    # R and A wear resculpted Gus heads. D has the other skull.
    return screening.landmarks(dict(A='G',R='G',D='M').get(k,k),f,p)

PRINCIPAL={'verdict':'G'}
MATCH=[0,77,166,312,336,403,432,518,548,615,651,692,757,824,897,911,1039,1081,1141,1200,
       1201,1205,1224,1229,1350,1409,1424,1451,1466,1504,1559,1560,1619,1620,1643,1657,1686,1706,1726,1739,1769]

def check(play):
    """Single shot with no one downrange. Both doors and both cuffs on the same clock."""
    import numpy as np
    import marv_pistol
    import blocking as b
    import pit
    from directions import when
    from ensemble import hands
    assert play.N==1770
    assert {r['speaker'] for r in play.events}=={'G','M'}
    gus=[r for r in play.events if r['speaker']=='G']
    named=[r for r in play.events if 'goon' in r['text'].lower()]
    assert named[0]==gus[2] and named[0]['text']=="It's a gooning contest."
    assert when('shot.label.end')<named[0]['start']
    assert [r['id'] for r in play.events]==[
        'stakes','sides','quick','cold','bottle','nuclear','win','rule','car','corner',
        'days','rival','lifetime','minutes','years','training','generals','hands']
    assert play.events[0]['text']=="So tonight's fight decides if we go to war?"
    assert set(play.cut[0]['visible'])=={'M','G'}
    assert set(play.cut[166]['visible'])=={'D','R'}
    assert play.events[7]['text']=='First man out of that room loses.'
    assert when('shot.rule.start')<=when('line.rule.start')<when('line.rule.end')<=when('shot.rule.end')
    assert all(r['speaker']=='M' for r in play.events[-2:])
    assert play.events[-2]['text']=='The generals have missiles. The generals have plans.'
    assert play.events[-1]['text']=='I keep the peace with my own 2 hands.'
    assert when('shot.stow.end')<=when('line.generals.start')
    assert when('line.generals.end')<when('line.hands.start')
    assert when('shot.hands.start')<=when('word.hands.own')<when('shot.hands.end')
    assert when('line.hands.end')<when('shot.march.start')
    assert when('shot.dmitri.start')<=when('line.days.start')<when('shot.dmitri.end')
    assert when('shot.ringside.start')<=when('line.rival.start')<when('line.rival.end')<=when('line.lifetime.start')
    assert when('line.lifetime.start')-when('line.rival.start')>=30
    assert 'Dmitri' in next(row['text'] for row in play.events if row['id']=='days')
    for f in [326,348,429,454]:
        o,r=b.prop('cream',f)
        p=play.pose('G',f)
        for i in range(1,6):
            tip=(hands.grip(p,'R',[i])-o)@r
            assert tip[1]<.098,(f,'keep fingers off the word',i,tip)
    assert b.BANG==when('moment.bang')==when('moment.ding')-1
    assert when('shot.stow.end')>1231
    for f in range(b.BANG-4,b.BANG+1):
        assert set(play.cut[f]['visible'])=={'M','G'}
        o,r=b.barrel(f)
        muzzle=o+r@marv_pistol.MUZZLE
        delta=b.PIN-muzzle
        assert delta@r[:,0]>3 and np.linalg.norm(np.cross(delta,r[:,0]))<1e-5
        m=play.pose('M',f)
        for side,offset in [('L',b.BRACE),('R',b.GRIP)]:
            assert np.linalg.norm(m['P']['wrist.'+side]-(o+r@offset))<.002
        gus=play.pose('G',f)
        assert min(pt[2] for pt in gus['P'].values())>m['S'][2],f
    shut,burst=when('moment.shut'),when('moment.burst')
    assert (burst-shut)==60
    assert all(pit.angle(f)==0 and not play.cut[f]['visible'] for f in range(shut,burst))
    for f in [*range(1381,1442),*range(1511,1560),*range(1620,1649)]:
        eye=play.lenses[f][0]
        assert eye[0]>4 and 0<eye[2]<1.6 and 0<=pit.angle(f)<=90
    assert play.cut[899]['visible']==['R'] and 'R' in play.cut[1422]['visible']
    assert all(play.cut[f]['visible']==['R'] for f in range(burst,1687))
    assert play.pose('R',1686)['P']['root'][2]>6
    assert all(play.lenses[f][0][2]<7.95 for f in range(1649,1687))
    assert when('shot.decision.start')<when('moment.grip')<when('shot.verdict.start')<when('moment.lift')
    assert all(set(play.cut[f]['visible'])=={'A','G'} for f in range(1687,play.N))
    for f in range(1706,play.N):
        g,a=play.pose('G',f),play.pose('A',f)
        hand=g['P']['wrist.R']
        cuff=g['P']['lowerarm01.R']-hand
        tip=hands.grip(a,'L')-hand
        below=tip@cuff/np.linalg.norm(cuff)
        assert 0.015<below<.135 and np.linalg.norm(tip)<.151,(f,below,tip)
        assert abs(g['H'][0]-hand[0])>.205
        if f>=1739:
            assert hand[1]>1.9 and hand[1]>g['H'][1]+.15
