"""Contact and timing for Hazard Pay."""
import numpy as np
from model import Mesh

HIDDEN={'entry':'His handwritten entry fills the frame. Gus continues off camera.',
        'hours':'Over the shoulder at the finger approaching the eight.'}

def crossings(f,people):
    import mesh_checks
    import play
    if 'M' in people:
        p,m=people['M']
        left,right=mesh_checks.hands(m,play.cast['M'])
        desk=Mesh()
        desk.box([0,.745,.835],[1.46,.044,.70],'995939')
        yield 'Marv left',left,'Marv right',right
        yield 'Marv hands',[left,right],'desktop',desk
        yield 'Marv trousers',m.batches['Mweave'],'desktop',desk
        yield 'Marv shirt',m.batches['Mfront'],'desktop',desk
    if 'G' in people:
        p,m=people['G']
        left,right=mesh_checks.hands(m,play.cast['G'])
        board=Mesh()
        with board.at(*p['report']):
            board.box([0,0,-.0021],[.245,.332,.0126],'6e3523')
        yield 'Gus left',left,'clipboard grip',board,.003
        yield 'Gus right',right,'form',board
        yield 'Gus shirt',m.batches['Gfront'],'clipboard',board
        if play.cut[f]['id']=='notice':
            import office
            door=Mesh()
            office.door(door,f)
            yield 'clipboard',board,'door',door
            yield 'Gus shirt',m.batches['Gfront'],'door',door

def check(play):
    import subtitles
    from directions import when
    start=when('shot.standing.start')
    assert when('line.why.end')<start and when('line.oath.start')==start+90
    assert when('line.traffic.end')==play.N-60
    assert play.cut[-1]['id']=='impasse'
    caps=subtitles.read((play.HERE/'candidate.srt').read_text())
    second=next(c for c in caps if 'nine to four' in c['text'])
    assert when('line.oath.start')+81<second['start']<when('line.oath.end')
    for f in range(start,start+90):
        p=play.pose('M',f)
        for side,s in [('L',1),('R',-1)]:
            assert np.linalg.norm(p['P']['foot.'+side]-[s*.14,.092,.238-.024*s])<.001,f
