from characters import detail
CAST = {"O": detail}

HIDDEN = {
    'siren':'Marv in profile, sight line up to the siren.',
    'music':'The pistol comes down on the desk beside the radio.',
    'elbow':'Close on the fob as Marv leans down.',
    'button':'Marv lifts his keys and cancels the alarm.',
    'shut':'From behind Gus as he closes the blinds.'
}


def repair(key,name,raw):
    """Trim rests inside the two long two-sentence reports."""
    import sound
    for first,end in {'moved':[(82,103),(25,41)],'one':[(72,102),(28,39)]}[key]:
        raw=sound.shorten(raw,first,end)
    return raw

MATCH=[0,24,25,31,63]

def check(play):
    import numpy as np
    import marv_pistol
    from ensemble import hands
    import blocking as b
    import staging
    from directions import when
    # One loaded frame, only the seated man visible. Both forearms
    # stay on the pistol until the recoil has ended.
    for f in range(b.BANG-4,b.BANG+9):
        assert play.cut[f]['visible']==['M']
        p=play.pose('M',f)
        o,r=b.raise_arm(f)
        for side,grip in [('R',b.GRIP),('L',[-.168,-.042,-.078])]:
            assert np.linalg.norm(o+r@grip-p['P']['wrist.'+side])<.002,(f,side)
        if f==b.BANG:
            muzzle=o+r@marv_pistol.MUZZLE
            ray=r[:,0]
            path=b.SIREN-muzzle
            assert ray[1]>.75 and path@ray>.46
            assert np.linalg.norm(path-ray*(path@ray))<.001
            assert max(b.SIREN[2],muzzle[2])<.7  # closed door is at z=2.64
    assert b.DOWN<when('line.done.start')<when('line.done.end')<when('moment.open')
    assert when('moment.bump')==when('line.bump.end')+5
    frame=when('moment.bump')+29
    p=play.pose('M',frame)
    at,r=staging.fob(29)
    assert np.linalg.norm(hands.grip(p,'L',[1])-(at+r@[0,.02,.013]))<.005
    assert np.allclose(staging.fob(42)[0],staging.fob(-1)[0])
    assert when('moment.day')==when('line.dreams.end')+1
    assert play.cut[when('moment.day')]['id']=='parked'
    assert [e['id'] for e in play.events if e['speaker']=='O']==['done']

def check_stems(events,stems):
    from directions import when
    import numpy as np
    day=when('moment.day')*1600
    assert not np.any(stems['music'][day:])
    # The two occurrences share every partial and attack. Ignore gain, the click
    # at the start of the first and the slats on the last.
    def sample(f):
        i=f*1600
        return stems['foley'][i+5600:i+12500,0]
    accent=sample(when('moment.day'))
    for f in [when('moment.bump'),when('moment.bump')+24,when('moment.day')+24,when('moment.day')+48]:
        assert np.corrcoef(accent,sample(f))[0,1]>.92, f
