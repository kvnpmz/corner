from sound import *
def effects(samples,a):
    fx=np.zeros((samples,2))
    rng=np.random.default_rng(108)
    def strike(at, hz, level, pan, duration):
        # Preserve both door bodies and latches, heel impacts and glass tones.
        t = np.arange(round(duration * rate)) / rate
        hit = sum(
            np.sin(np.pi * 2 * hz * scale * t) * np.exp(-t / duration * damping)
            for scale, damping in [(1, 5), (1.64, 8), (2.8, 12)]
        )
        add(fx, hit, at, level, pan, .0015)

    def contact(at, level, pan, band, decay, attack):
        # A small local impulse excites the material. Decay and attack are in ms.
        length = round((attack + 6 * decay) * rate / 1000)
        t = np.arange(length) * 1000 / rate
        surface = filt(rng.standard_normal(length), band)
        tap = surface * (-np.expm1(-t / attack)) * np.exp(-t / decay)
        add(fx, tap, at, level, pan, .00045)

    cues=[]
    def shoe(t,pan,db):
        cues.append((t,'shoe'))
        strike(t,rng.uniform(114,187),db,pan,.094)
        contact(t+.003,db-4,pan,[780,4210],3.7,.45)
        contact(t+.087,db-7,pan,[340,1650],5.4,.74)
    def chair(t,pan):
        cues.append((t,'cane'))
        for offset in [0,.083]:
            strike(t+offset,rng.uniform(222,304),-37,pan,.11)
            contact(t+offset,-39,pan,[428,2963],9,.32)
        contact(t+.053,-44,pan,[1150,1770],19,3)
    for i in range(10):
        shoe(2.59+i*.77,-.32,-34-i%3)
        shoe(2.74+i*.736,.34,-36-i%2)
    for i in range(5):shoe(a['school']-1.42+.37*i,.23,-39)
    shoe(a['heel']+.42,.23,-34)
    for k in ['row','stand','return']:
        for j in range(6):
            chair(a[k]+.09+j*.117+rng.uniform(0,.1),-.48+j*.18)
    for j in range(9):shoe(a['stand']+.26+.47*j,-.33+j*.067,-38)
    for j in range(6):shoe(a['save']+.59+.37*j,-.26,-41)
    for k in ['answer','notes','advice','school','saturday','rules','row','rise','stand','sit','chair','sister','return','question']:
        at=a[k]+.14
        cues.append((at,'cloth'))
        contact(at,-45,.27,[610,3500],11,3.8)
        contact(at+.093,-47,.21,[920,4100],4.7,1.17)
    for k,label in [('stride','bag'),('and','programme'),('ache','wrapper'),('almost','wrapper'),('stand','programme'),('return','bag')]:
        at=a[k]+.48
        cues.append((at,label))
        for j in (0,.021,.068,.084,.144):
            contact(at+j,-43-rng.uniform(1,6),-.21,[1220,6760],rng.uniform(1.7,4.4),.23)
    dump('audio/part10/contacts.json',sorted(cues))
    return fx.astype('f')
