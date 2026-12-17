from board import *
from readings import *
import sys
alts=dict(duck=['Duck!','DUCK!!','Duck!!','DUCK.'],christ=['Jesus Christ... Marv!', 'Jesus Christ, Marv!'],eat=['All you can EAT!'],brunch=['They got brunch in THERE.'],act=["I wanna eat somewhere I'm not the fucking entertainment!","I wanna EAT somewhere I'm not the fuckin' entertainment."],movie=['Last night was a MOVIE, man!'],hang=['Yeah... The Hangover.'],pics=['At least those motherfuckers got PICTURES at the end!'],remember=['You know what I DO remember from the wedding?'],son=["Destiny's dad called me SON.","Destiny's dad called me... son."],cake=['Then you dropped his ass through a CAKE.'],seconds=['Yeah... but for about two seconds there, I was in the family.','Yeah! But for about TWO seconds there... I was in the family.'],birthday=["You told them it's my goddamn birthday?!","You told 'em it's MY goddamn birthday?"],squeeze=['Family! Squeeze in!','FAMILY, squeeze IN!'],where=['Where the FUCK you going?!'],said=['She said FAMILY.','She said... family.'],heard=['I HEARD her.','I heard her...'],another=['Can I get another one... ?'],policy=['One. Per birthday.'],happy=['Happy birthday... asshole.','Happy birthday, asshole!'])
if 'voices' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    cases=[(row,i,d) for row in lines for i,d in enumerate([row[2]]+alts[row[0]])]
    with ThreadPoolExecutor(3) as pool:takes=[e for group in pool.map(lambda a:record(*a),cases) for e in group]
    trial=[e for e in takes if e['speaker'] in "H"]
    dump("out/part14/trials.json",trial)
    dump('out/part14/compare.json',trial)
    dump('out/part14/ensemble.json',[r for r in takes if r['delivery']==r['text']])
    takes=list({r['path']:r for r in takes}.values())
    dump("out/part14/audition.json",takes)
    wavfile.write(
        "out/part14/audition.wav",
        rate,
        np.concatenate([np.r_[norm(wav(t["path"]), -20), np.zeros(22000)] for t in takes]).astype("f"),
    )
else:
    from edit import choices,spaces
    events=[]
    takes=json.load(open('out/part14/audition.json'))
    for row,gap in zip(lines,spaces,strict=True):
        k,w,text,direction=row
        e=next(e.copy() for e in takes if e['id']==k and e['voice']==voices[w][1] and int(e['take'].split('-')[3])==choices[k])
        assert (e['text'],e['direction'])==(text,direction) and digest(e['path'])==e['sha256']
        n=len(wav(e["path"]))
        e.update(samples=n,end=(n+spf-1)//spf)
        a=gap if len(events)<2 else events[-1]['end']+gap
        e.update(start=a,end=a+e['end'],startSample=a*spf,endSample=a*spf+e['samples'])
        if gap<0:
            assert events[-1]['speaker']!=w
            e['overlap']=events[-1]['id']
        events.append(e)
    board=compose(events)
    assert 1500<=board['frames']<=1800
    lock=root/'approved.json'
    manifest={r['id']:[r['take'],r['path'],r['sha256']] for r in events}
    if 'approve' in sys.argv:dump(lock,manifest)
    assert manifest==json.loads(lock.read_text())
    write(board,'STORYBOARD')
    dump(root/'shots.json',board)
    dump(root/'performance.json',events)
    print('Take lock matches',len(events),'cues',board['frames'],'frames')
