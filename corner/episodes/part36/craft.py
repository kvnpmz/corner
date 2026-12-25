"""The moving crew and the staircase they use."""
import numpy as np
from characters import detail
CAST = {k: detail for k in detail.CREW}
PRINCIPAL = {"landing":"G","hands":"M"}
HIDDEN = {"seized":"Close insert of the numbered tag on the couch arm.",
          "receipt":"Gus tips the box up to read the label on the lid."}

def floor(k, f, xyz):
    if k in CAST and f <= 120:
        from blocking import TREAD, RISE
        return np.ceil(-xyz[:,2]/TREAD)*RISE
    return 0.

def check(play):
    """Test the actual skinned fingers against both loads, including the transfer."""
    import blocking as b
    from directions import when
    from ensemble import hands
    rig = hands.rig
    def contact(k, f, transform, dimensions, *, required=True):
        o,R = transform
        half = np.array(dimensions)*.5
        p = play.pose(k,f)
        for side in 'LR':
            xyz,_ = rig.skin(p['R'],p['P'],rig.hands[side+'xyz'],rig.hands[side+'weight'],
                             matrices=rig.matrices(p['R'],p['P']))
            local = (hands.drawn(p,side,xyz)-o) @ R
            distance = np.max(abs(local-[0,half[1],0])-half,axis=1).min()
            if distance < -.006 or (required and distance > .002):
                raise ValueError(f'{k} {side} at frame {f} misses the load or sinks too far ({distance*1000:.1f} mm)')
    for name in ('twelveboots','pivot','seized'):
        span = next(row for row in play.shots if row['id']==name)
        for f in sorted(set(range(span['start'],span['end'],7)) | {span['end']-1}):
            if set(play.cut[f]['visible']) != set(detail.CREW):
                raise ValueError(f'Missing carrier at {f}')
            for k in detail.CREW:
                contact(k,f,b.load(f),(.84,.184,2.46))
    take = when('moment.take')
    for f in [when('word.eight.eight'),when('line.everything.end')+17,when('line.marv.start'),
              *range(take-29,play.N)]:
        contact('G',f,b.carton(f),(.30,.248,.384),required=f<=take)
        if f >= take-29:
            contact('M',f,b.carton(f),(.30,.248,.384),required=f>=take)
