"""Each setup follows an action or a recording landmark. Times are offsets from the named take."""
MARKS=[
('hook','four',0,'MG','A01 Close on Marv. Pull back to reveal the passenger.'),
('alarm','what',-6,'G','A02 Gus looks down the road and back'),
('claim','stars',-2,'M','Counting the minutes'),
('rush','stars',32,'','The coupe on the elevated airport road'),
('injury','rating',-6,'M','He cannot believe that number'),
('private','anonymous',-6,'G','A03 Sideways look. Surely this is private'),
('brag','print',-8,'M','A04 Marv enjoys his credentials'),
('count','rides',-8,'G','A05 Tip the chin and ask'),
('beat','one',-22,'M','A06 Hold through the collapse'),
('sidejob','spy',-5,'G','A07 From the receiver down to the upholstery'),
('rim','spy',66,'M','A glance down to a perfect two-handed grip'),
('follow','spy',103,'G','Gus completes the question'),
('offer','car',-6,'MG','A08 See them together over the hood'),
('apex','car',22,'','Follow the front wheel through the curve'),
('fly','gas',-37,'','The coupe escapes into the light'),
('petrol','gas',-3,'M','He pays at the pump'),
('mercy','why',-6,'G','A09 Pity'),
('signal','control',-25,'M','A10 Double chirp. The professional takes over'),
('decoy','control',32,'MG','The passenger watches in disbelief'),
('candy','mints',-11,'M','A11 Marv pleads'),
('truth','quiet',-14,'G','A12 Gus makes a choice'),
('theory','trunk',-9,'M','A13 A dark suspicion'),
('phone','text',-6,'G','A14 Look through the windshield'),
('ask','say',-3,'M','He has to know'),
('quote','stop',-9,'G','A15 Eyes move first. Repeat the text'),
('peace','end',-3,'MG','A16 He very nearly speaks. Gus settles.')]

def compose(events):
    times={e['id']:e['start'] for e in events}
    times['end']=events[-1]['end']
    n=times['end']+44
    starts=[times[k]+d for _,k,d,_,_ in MARKS]+[n]
    shots=[]
    for i,(name,_,_,visible,action) in enumerate(MARKS):
        a,b=starts[i:i+2]
        assert a<b,(name,a,b)
        lines=[e for e in events if a<e['end'] and e['start']<b]
        speakers=sorted({e['speaker'] for e in lines})
        shots.append(dict(id=name,start=a,end=b,duration=b-a,visible=list(visible),set='expressway',
            action=action,lines=[e['id'] for e in lines],speakers=speakers,offscreen=sorted(set(speakers)-set(visible))))
    return dict(title='Four Stars',fps=30,rate=48000,frames=n,shots=shots)
