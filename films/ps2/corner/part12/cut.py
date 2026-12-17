from board import *
from sound import *
from readings import voices,pickups
import sys
alternates=dict(
 kiss=['Kiss!','Kiss!!','KISS!!'],patience=['He was getting to it!'],stop=['Marv! Stop my mother.','Marv... stop my mother!'],
 toast=["To the MAN who took my daughter's virginity!","To the man, who took my daughter's virginity."],
 sit=['Sit down, sweetheart!'],dance=['Dance?!','Dance... ?'],
 mentioned=['Destiny mentioned YOU in the car.'],what=["What'd she say?!"],marry=['Last two words? Marry Marv.','Last two words... Marry, Marv!'],
 first=['What came FIRST?'],grinding=["You're grinding on her MOTHER!"],info=["I'm getting information!!"],father=['Here comes her father!'],know=['Does he know?!'],
 driving=['I was driving.'],wish=["I've always wanted to do that!"],trade=["Tell me the rest, I'll do it!"],
 weigh=['How much do you WEIGH?'],knees=['Bend your knees!'],toes=['Daddy! Point your toes!'],got=['I GOT you!'],
 son=['I know... son.','I know, son!'],called=['You called me... son.'],cake=['Marv! The fucking cake!'],
 quote=["She said, Mom, why don't YOU marry Marv?","She said... Mom, why don't you marry Marv?"],
 short=["That's the SHORT version."],smiling=["Why're you smiling?"],car=['Gus... I come up in the car.','Gus, I come UP in the car!'])
alternates['trade']+=["Tell me the rest! I'll do it.","Tell me the rest... I'LL do it!"]
alternates['driving']+=['I... was driving.','I was driving!']
alternates['quote']+=["She said. Mom, why don't YOU marry Marv?"]
alternates['car']+=["Gus, I come up in the car!","Gus. I come up in the car.","Gus! I come up in the car!","Gus, I come up in the car?"]
def take(row,i,generate,voice=None):
    k,w,text,d=row
    read=alternates[k][i-1] if i else text
    who=voice or voices[w][1]
    alt=f'p12-{k}-{who}-{i}'
    if who in ('orfeo','bass'):
        src=take(row,i,generate,'marius')
        alt+='-'+src['sha256'][:16]+('-078-091' if who=='bass' else '-088-098')
        path=takepath(who,read,alt,'0.1.14')
        if generate and not path.exists():
            tmp=path.with_suffix('.tmp.wav')
            sp.run(['ffmpeg','-v','error','-y','-i',src['path'],'-af',f"aresample=48000,asetrate={37440 if who=='bass' else 42240},aresample=48000,atempo={.91 if who=='bass' else .98},equalizer=f=174:t=q:w=1:g=2",'-c:a','pcm_s24le',tmp],check=True)
            os.link(tmp,path);tmp.unlink()
    e=schedule('part12',[row],{k:0},{k:alt},generate and who not in ('orfeo','bass'),voices={w:(w,who)},deliveries={k:read})[0]
    e['delivery']=read
    return e
if "voices" in sys.argv:
    cases=[(r,i,v) for r in lines for v in (['azelma','cosette'] if r[1]=='Y' else ['orfeo'] if r[1]=='Q' else [None]) for i in range(len(alternates[r[0]])+1)]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as pool:takes=list(pool.map(lambda x:take(x[0],x[1],True,x[2]),cases))
    takes.extend(take(r,i,False,'marius') for r,i,v in cases if r[1]=='Q')
    takes.extend(take(r,i,True,'bass') for r,i,v in cases if r[1]=='Q')
    takes.extend(pickups(lines))
    trial=[e for e in takes if e['speaker'] in 'YQ']
    dump("out/part12/trials.json",trial)
    dump('out/part12/compare.json',trial)
    dump('out/part12/ensemble.json',[r for r in takes if r['delivery']==r['text']])
    takes=list({r['path']:r for r in takes}.values())
    dump("out/part12/audition.json",takes)
    wavfile.write(
        "out/part12/audition.wav",
        rate,
        np.concatenate([np.r_[norm(wav(t["path"]), -20), np.zeros(22000)] for t in takes]).astype("f"),
    )
else:
    from edit import choices,spaces
    events=[]
    takes=json.load(open('out/part12/audition.json'))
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
