"""Check the line of sight, the legibility of the list and the deliberately untouched prop."""
from functools import lru_cache
from ensemble import tux

CAST = {'M': tux}
HIDDEN = {
    'hours': 'Looking straight down at the four entries between their hands.',
    'across': 'Both men at the desk. Frame their hands and the moving page.',
    'refuse': 'Marv pushes the page back with a finger. The cut stays below both faces.'
}
PRINCIPAL = {'desk': 'G'}
SIGHTS = [
    ('M', 'G', [122, 333, 434, 950, 1170, 1259, 1677, 1719], 6),
    ('M', 'viewer', list(range(1289, 1514, 4)), 3),
    ('G', 'M', [393, 930, 1231, 1530, 1558, 1582, 1605, 1649], 6),
    ('M', 'paper.people', [783, 816], 9),
]
MATCH = [28, 76, 478, 561, 593, 642, 1098, 1265, 1289, 1431, 1477, 1504, 1585, 1725]

@lru_cache(None)
def pistol():
    from model import Mesh
    import staging
    m = Mesh()
    staging.sidearm(m)
    return m

def crossings(f, people):
    import mesh_checks, play
    for key, (_, mesh) in people.items():
        for side, hand in zip('LR', mesh_checks.hands(mesh, play.cast[key])):
            yield key + '.' + side, hand, 'desk pistol', pistol()

def check(play):
    import business, look, numpy as np
    from directions import require
    rhyme, request, reply = play.events[-3:]
    require(rhyme['text'] == 'Some men need sunshine, some men need the moon. All I need is a quiet afternoon to goon.',
            'testimony', 'Keep the verse intact.')
    require(request['text'] == "I'm requesting a new partner." and
            reply['text'] == 'Good luck finding someone who works as hard as I do.',
            'ending', 'Keep the two lines in order.')
    require(request['start'] - rhyme['end'] == 120 and reply['end'] == play.N,
            'ending', 'Wait four seconds and cut on do.')
    require(all(np.allclose(play.lenses[f][0], play.B['stage']['marks']['viewer'])
                for f in range(rhyme['start'], rhyme['end'])), 'testimony', 'Keep his eyes on the lens.')
    marks = np.array([[x,.001,z] for x in [-.152,.152] for z in [-.110,.110]])
    for f, shot in enumerate(play.cut):
        if shot['id'] != 'hours':
            continue
        pos,rot = business.crew().prop('paper', f)
        sheet = np.c_[marks @ rot.T + pos,np.ones(4)]
        points = look.view(*play.lenses[f], 9/16)[0] @ sheet.T
        ndc = points[:2] / points[3]
        require(abs(ndc).max() < .91 and ndc[1].min() > -.50 and np.ptp(ndc[0]) > 1.35, f,
                'Keep all four entries large, above the caption.')
        require(play.lenses[f][0][0] > -.25, f, 'Stay clear of Marv as he bends over the page.')

def check_stems(events, stems):
    import numpy as np
    a, b = events[-3]['endSample'], events[-2]['startSample']
    assert not np.any(stems['dialogue'][a:b]) and not np.any(stems['music'][a:b])
    assert np.std(stems['atmosphere'][a:b]) > .0005
