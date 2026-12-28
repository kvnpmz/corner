"""Things the regular checks can't infer from a view over the roof."""
import numpy as np
PRINCIPAL={"report":"G","wash":"G","other":"G","correction":"G","catch":"M","whole":"G","appeal":"G","drop":"G","protest":"G"}
HIDDEN={
    'skid':'Just the slipping heels at the cornice.',
    'twelve':'Down past the boots to the parked car.',
    'look':'Gus asks Marv to look straight down. Cut on land.',
    'align':'The comparison frame before the cutaway to the dial.',
    'clear':'The same boots just clear of the coupe.',
    'depart':'The door shuts behind Marv as he disappears into the stairwell.',
    'rattle':'Detail of handle and padlock.',
    'fingers':'Insert on the clasped wrist.'
}

def floor(k,f,xyz):
    # Each vertex above the coping has the roof under it. Beyond that, twelve storeys of air.
    return np.where(xyz[:,2]<=.106,0.,-36.)

MATCH=[5,28,75,502,537,960,989,1019,1049,1239,1253,1271,1285,1293,1418,1464,1465,1479,1494,1620,1703,1754]

def check(play):
    import blocking as b
    import town
    from ensemble import hands
    from directions import when
    # Test both skeletons separately. The right hand's local rotation
    # is constant, so the fingers must keep the same offset as the palm.
    finger=None
    for f in [*range(28,1234,14),*range(1234,1300)]:
        m,g=play.pose('M',f),play.pose('G',f)
        w=g['P']['wrist.L']
        assert np.linalg.norm(m['P']['wrist.R']-w-b.CLASP)<.001,(f,'wrist')
        relative=hands.grip(m,'R')-w
        if finger is None:finger=relative
        assert np.linalg.norm(relative-finger)<.001,(f,'closure')
        if 1241<=f<=1293:
            assert g['blink']>.99,(f,'eyes shut')
            assert m['P']['lowerleg01.R'][1]>.09 and m['P']['lowerleg01.L'][1]>.09
            for s in ['foot.R','foot.L']:
                sole=g['P'][s]+np.array([[x,-.092,z] for x in [-.06,.06] for z in [-.075,.209]])@g['R'][s].T
                if f<1293:
                    assert np.all((sole[:,2]>.106)|(sole[:,1]>0)),(f,s,'lip')
                else:
                    assert np.max(abs(sole[:,1]))<.001 and sole[:,2].max()<-.09,(f,s,'landing')
    assert np.allclose([town.seconds(f) for f in [0,960,1020,1653]],[0,32,99,120])
    assert when('line.sorry.end')<1241<1293<when('line.pull.start')
    assert all(play.cut[f]['id']=='lift' for f in range(1241,1298))
    assert when('line.cancel.end')<1700<when('line.soap.start')
    assert b.tx(1752)==1 and b.tx(1754)==0
    for f in [1657,1678,1700,1714,1752]:
        o,r=b.radio(f)
        p=play.pose('G',f)
        assert np.linalg.norm(p['P']['wrist.R']-o-r@[-.053,-.071,.042])<.002,(f,'radio')
    for f in [1418,1426,1431]:
        m=play.pose('M',f)
        assert np.linalg.norm(hands.grip(m,'R')-b.handle(f))<.032,(f,'latch')
    # There is only one trigger event. Check aim at the instant of
    # ignition, both hands to the end of recoil and the latch sequence.
    for f in range(b.BANG-5,b.BANG+11):
        assert play.cut[f]['visible']==['M','G']
        o,r=b.gun(f)
        p=play.pose('M',f)['P']
        for side,hold in [('R',b.GRIP),('L',b.BRACE)]:
            assert np.linalg.norm(o+r@hold-p['wrist.'+side])<.002,(f,side)
        farthest=max(x[0] for x in play.pose('G',f)['P'].values())
        assert farthest+.6<p['root'][0],(f,'Gus behind')
        if f==b.BANG:
            muzzle=o+r@b.marv_pistol.MUZZLE
            d=b.LOCK-muzzle
            v=r[:,0]
            assert np.linalg.norm(d-v*(d@v))<.001 and d@v>.2 and v[0]>.92
    assert b.BANG+18<1494<1498
    assert all(np.allclose(b.leaf(f),np.eye(3)) for f in range(1400,1499))
    assert np.allclose(b.leaf(1644),np.eye(3))

def crossings(f,people):
    # One grip compresses the thick shirt cuff. Use the 3D hand and
    # all three surfaces around the wrist, including the cuff edge.
    if 28<=f<=1324 and 'M' in people and 'G' in people:
        m=people['M'][1].batches
        g=people['G'][1].batches
        yield ('Marv right hand',m['flesh'][1],'Gus left cuff',
               [g['flesh'][0],g['cloth'][1],g['Gfront'][0]],.018 if f<=1302 else 0.)
