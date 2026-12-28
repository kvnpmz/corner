"""The visiting team and the referee."""
from characters import ringside
CAST = dict.fromkeys("ARD",ringside)

SILENCE=[('dialogue','line.share.end',None)]
LANDS=[('foley','moment.bang'),('foley','moment.burst')]
HIDDEN={
 'return':'Insert of the pail landing on the hood, no face in shot.',
 'dip':'Follow the hand in the bucket.',
 'label':'A full-frame insert to read LOTION.',
 'leather':'The passenger headrest past the dashboard.',
 'eleven':'Exactly the same view of the empty seat.',
 'rule':'The door is the point of the rule.',
 'ready':'Past the shoulders of the men down the lane, away from camera.',
 'bell':'The moving hub of the bell.',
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
