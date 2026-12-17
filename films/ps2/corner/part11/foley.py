"""Soft cloth bursts and tiny folds in dry paper. Frame numbers are from the sound edit."""
from sound import *
def effects(samples,t,end):
    bus=np.zeros((samples,2))
    cues=[]
    rng=np.random.default_rng(411)
    def rustle(f,label,level,pan,ms,band):
        cues.append(dict(frame=f,startSample=f*spf,event=label))
        n=int(ms*48)
        x=filt(rng.standard_normal(n),band)
        u=np.linspace(0,1,n)
        creases=sum(rng.uniform(.25,1.3)*np.exp(-abs(u-rng.uniform(.04,.89))/rng.uniform(.004,.045)) for j in range(12))
        add(bus,x*(.074+creases)*np.sin(u*np.pi),f/30,level,pan,.0009)
    touch=end['his']+18
    release=touch+92
    for f,level in [(t['lunch']-35,-40),(end['pickles']+11,-39),(end['sharing']+20,-42),
                    (end['burger']+10,-36),(end['his']-13,-40),(touch,-42),(touch+11,-31),
                    (touch+43,-37),(release,-38),(release+42,-39)]:
        rustle(f,'wrapper',level,.12,192,[1270,7870])
    for f,desc,pan in [(113,'ivory',.16),(153,'check',-.18),(end['pickles']+29,'bend',.15),
         (t['sharing']-29,'lean',.2),(end['sharing']+48,'plum',-.13),
         (t['christmas']-27,'pinstripe',-.23),(end['sidepieces']+33,'turn',-.13),
         (release+9,'cuff',-.18),(release+82,'knee',-.12)]:
        rustle(f,desc,-43,pan,290,[428,3770])
    for f in [end['pickles']+26,end['weekends']+27,end['sidepieces']+43,release+51]:
        rustle(f,'cane',-44,.27,132,[230,1140])
    dump('audio/part11/contacts.json',sorted(cues,key=lambda x:x['frame']))
    return bus.astype('f')
