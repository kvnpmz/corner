"""Open Channel. Hard cuts on changes in intention or physical evidence."""
MARKS=[
 (0,'urgent','M','hall','Track back as he moves through the gala, a finger near his ear.'),
 (40,'deadline','G','desk','Eyes on the feed. Keep the rest of the desk out of shot.'),
 (97,'promise','M','hall','Ten seconds. A small lift of the chin.'),
 (146,'storm','','hall','Lightning through the chandelier. Lose the lights.'),
 (182,'dark','M','hall','He slows at the door, looks up and keeps going.'),
 (239,'latch','','bath','The brass latch slides home.'),
 (264,'confident','M','bath','A smile in the blue.'),
 (327,'whole','M','bath','Let him see the porcelain just long enough.'),
 (377,'zip','M','bath','Hands fall below the frame as the zipper goes.'),
 (422,'see','M','bath','Enjoy a second of relief.'),
 (467,'warm','M','bath','The smile dies, eyes drop first.'),
 (508,'rim','M','bath','Lightning catches the spreading dark stain on ivory.'),
 (541,'sake','M','bath','Chin goes down. Hands out to either side.'),
 (591,'oxford','M','bath','Tilt to flecks on the polished leather.'),
 (633,'shoes','M','bath','Arms out, appalled.'),
 (673,'approach','','bath','Two shadows break the light at the foot of the door.'),
 (718,'two','G','desk','Gus checks a second monitor.'),
 (784,'what','M','bath','Listen over the shoulder.'),
 (832,'report','G','desk','No change of tone.'),
 (866,'why','M','bath','His head snaps back to the earpiece.'),
 (941,'freeze','M','bath','A knock. Freeze. Glance across.'),
 (984,'alibi','M','bath','He starts rehearsing the excuse.'),
 (1043,'faucet','M','bath','An open hand sweeps under the spout. Nothing.'),
 (1107,'again','M','bath','A second, faster pass.'),
 (1140,'auto','M','bath','Looks from the sensor to the ceiling.'),
 (1203,'out','G','desk','Remind him.'),
 (1250,'time','M','bath','His hand falls away.'),
 (1310,'count','M','bath','Eyes back to the door. No movement outside.'),
 (1365,'first','M','bath','He makes one entirely unconvincing small click.'),
 (1417,'wait','','bath','The shadows stay.'),
 (1441,'second','M','bath','One more try. This one has bass.'),
 (1484,'gus','M','bath','Hesitate over the question, fingers to ear.'),
 (1526,'ask','M','bath','He leans in. Wait for Gus.'),
 (1620,'channel','GO','room','Pull back across the other listeners. Everyone is patched in.'),
 (1669,'answer','O','room','The duty officer inclines her head to the mic. Hard cut.'),
]
END=1740
CLICKS=(1395,1456)
def compose(events):
    shift=events[-1]["end"]-1707
    shots=[]
    for (a,key,visible,setid,action),b in zip(MARKS,[r[0] for r in MARKS[1:]]+[END+shift]):
        lines=[e for e in events if a<e["end"] and b>e["start"]]
        speakers=sorted({e["speaker"] for e in lines})
        shots.append(dict(id=key,start=a,end=b,duration=b-a,visible=list(visible),set=setid,
                          action=action,lines=[e["id"] for e in lines],speakers=speakers,
                          offscreen=sorted(set(speakers)-set(visible))))
    return dict(title="Open Channel",fps=30,rate=48000,frames=END+shift,shots=shots)
