from board import *
from readings import *
import sys
alts=dict(gus=['Gus!', 'Gus!!','Guss!', 'GUSS!!'],hair=['I can hear my hair growing...','I can hear, my hair growing.'],spin=['Is the room... spinning?'],no=['No...'],us=['WE are.','We... are.'],
night=['What the fuck did we do LAST night?!'],thing=["I don't remember a thing... you?"],empty=['Nothing...'],off=['Take it OFF!','Take it off!!'],correction=['The SHEET, sweetheart.','The sheet... sweetheart.'],morning=["Morning, ma'am!"],mom=["That's Destiny's MOM!"],four=['You two came in here shit-faced at four!'],encore=['We came BACK for the encore!'],fold=['Fold it!'],fitted=["It's FITTED."],know=['I know...'],cant=["Marv! I can't fold a fitted sheet.","Marv, I can't fold a FITTED sheet."],hands=['Then why are your hands in the CORNERS?'],inside=['Put yours... inside mine.'],look=['Look at ME when you do it.'],call=['Gus!','Guss.'],specs=['My glasses!'],twice=["I've come TWICE.","I've come... twice."],once=["I'd like to see it ONCE.","I'd like to see it... once."])
if 'voices' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    cases=[(row,i,d) for row in lines for i,d in enumerate([row[2]]+alts[row[0]])]
    with ThreadPoolExecutor(3) as pool:takes=[e for group in pool.map(lambda a:record(*a),cases) for e in group]
    trial=[e for e in takes if e['speaker'] in 'YQ']
    dump("out/part13/trials.json",trial)
    dump('out/part13/compare.json',trial)
    dump('out/part13/ensemble.json',[r for r in takes if r['delivery']==r['text']])
    takes=list({r['path']:r for r in takes}.values())
    dump("out/part13/audition.json",takes)
    wavfile.write(
        "out/part13/audition.wav",
        rate,
        np.concatenate([np.r_[norm(wav(t["path"]), -20), np.zeros(22000)] for t in takes]).astype("f"),
    )
else:
    from edit import choices,spaces
    events=[]
    takes=json.load(open('out/part13/audition.json'))
    for row,gap in zip(lines,spaces,strict=True):
        k,w,text,direction=row
        e=next(e.copy() for e in takes if e['id']==k and e['voice']==voices[w][1] and int(e['take'].split('-')[3])==choices[k])
        assert (e['text'],e['direction'])==(text,direction) and digest(e['path'])==e['sha256']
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
