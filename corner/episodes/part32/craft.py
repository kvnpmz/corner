"""We hear Marv only on the receiver. The congregation hears the whole of Gus."""
from characters import chapel
CAST={k:chapel for k in 'ABPW'}
HIDDEN={'click': 'Insert of the switch, lamp and microphone.'}

def check(play):
    """The church hears one side. The parking warning breaks the stillness."""
    import numpy as np
    from directions import require, when
    events={e['id']:e for e in play.events}
    require(events['tow']['text']=="They're towing people.",'tow','keep the parking warning')
    require(events['prayer']['text'].endswith('The lid goes down. The gooning begins.'),'rhyme','restore the couplet')
    require(when('line.prayer.end')+35 < when('line.mother.start'),'mother','leave room after the rhyme')
    a,b=when('shot.parking.start'),when('moment.pop')
    require(when('word.tow.towing')<b<when('word.tow.people'),'pew','move only on towing')
    for k in 'AB':
        rows=play.curves[k]
        require(np.ptp(rows[a:b+1],axis=0).max()<1.e-7,k,'the two men must not give anything away')
        require(rows[b+49,0]>1.2,k,'clear the aisle before the cut')
    require(all(('P' in s['visible'])==(s['id']=='poet') for s in play.shots),'poet','save her for last')
    require(when('shot.poet.start')>when('line.author.end'),'poet','wait until we know who wrote it')
    require(play.cut[when('line.author.start')]['visible']==['G'],'author','stay on Gus as he learns whose poem it is')
