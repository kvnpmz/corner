"""A walk in one direction. Each row starts a camera setup."""
MARKS=[
 (0,'volunteer','MC','A01 Track the confident call, no cutaway'),
 (54,'secret','MC','A02 He turns to Gus. Reveal Claire in his arms'),
 (112,'think','MC','Just between the boys, with Claire a few inches away'),
 (167,'caught','MC','A03 A side-eye from Claire'),
 (194,'mile','G','Gus checks the evidence before delivering his verdict'),
 (306,'know','MC','A04 One nod. He is perfectly serious'),
 (343,'good','MC','Quiet admiration, then a turn toward Claire'),
 (392,'hear','MC','A05 She interrupts his confidential aside'),
 (467,'count','MC','Meet her look, let a smile through'),
 (531,'walk','MGCF','A06 Reveal the long quadrangle. All four keep pace'),
 (587,'tired','MC','She glances at his grip before challenging him'),
 (653,'concede','MC','A07 Marv pretends to surrender'),
 (726,'date','MC','Closer on the reversal'),
 (786,'laugh','F','Nell gets there first'),
 (846,'weight','MC','A08 Shift the weight of the carry'),
 (910,'hand','G','Offer a hand'),
 (967,'last','MC','A09 Claire gets the first word. Watch her look back at him'),
 (1058,'turn','MC','A10 He turns to meet her gaze. Lift one brow'),
 (1090,'campus','MC','Dead serious, Marv gives her his answer'),
 (1178,'arrival','MGCF','Reach the dorm as the doors open'),
 (1252,'fourth','MC','A11 Claire looks up. Her challenge stands'),
 (1341,'elevator','G','A12 Indicate the lobby'),
 (1414,'exchange','MC','Claire waits for him'),
 (1443,'nod','MC','A small, deliberate nod, her call'),
 (1480,'stairs','MC','A13 Claire delivers the last word with a smile')]
END=1548
def compose(events):
    shift=events[-1]["end"]-1529
    shots=[]
    for (a,key,visible,action),b in zip(MARKS,[r[0] for r in MARKS[1:]]+[END+shift]):
        lines=[e for e in events if a<e["end"] and b>e["start"]]
        speakers=sorted({e["speaker"] for e in lines})
        shots.append(dict(id=key,start=a,end=b,duration=b-a,visible=list(visible),set="quad",
                          action=action,lines=[e["id"] for e in lines],speakers=speakers,
                          offscreen=sorted(set(speakers)-set(visible))))
    return dict(title="Half a Mile",fps=30,rate=48000,frames=END+shift,shots=shots)
