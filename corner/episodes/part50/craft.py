"""Physical and story checks for Lookout Point."""
HIDDEN = {
    'two':'The flutes and the hand placing one on the hood.',
    'dozen':'Over the bonnet with the roses and Marv’s hand.',
    'answer':'The answer is in the position of the two glasses.',
    'uncork':'Only the hands, the bottle, and the flight into the sky.',
    'duck':'No people visible. The hedge gives them away.'
}

def check(play):
    from directions import when, require
    import numpy as np
    import business
    import blocking as b
    import marv_pistol
    f=when('moment.pop')
    p,r=b.barrel(f)
    nose=p+r @ marv_pistol.MUZZLE
    cork=b.flyer(f)[0]
    axis=r[:,0]
    span=cork-nose
    require(span@axis>.15 and np.linalg.norm(np.cross(span,axis))<.001,
            'anniversary','muzzle must line up with the cork')
    require(axis[0]>.84 and axis[1]>.23 and nose[0]>.25 and cork[0]>.5 and cork[2]<0,
            'anniversary','fire into the sky over the drop')
    for k in 'MG':
        head=play.pose(k,f)['H']
        require((head-nose)@axis<-.18,'clearance',k+' must be behind the muzzle')
    require(when('shot.duck.start')>=f+10 and b.flyer(f+10)[0][1]>cork[1]+.52,
            'flight','show the cork before anyone ducks')
    slide=when('moment.slide')
    for t in [slide-15,slide,when('line.years.start')]:
        a,g=business.places(play,t,['his','hers']).values()
        require(abs(a[1]-b.DECK)<.001 and abs(g[1]-b.DECK)<.001 and a[0]-g[0]>.108,
                'glass','keep both feet on the cloth and separated')
    end,again=when('moment.release'),when('moment.reply')
    require(play.events[-1]['id']=='worse' and play.events[-1]['speaker']=='G'
            and end+14<=again and b.tx(end+6)==0 and b.tx(again)==1
            and all(s['id']=='message' for s in play.cut[end:]),
            'transmission','leave a silent reply and put the button down before the last subtitle')
