from board import *
from sound import *
from readings import voices
import sys
alternates=dict(
 seduction=['Seduction!','Seduction!!','SEDUCTION!!','Seduction.','Seduction!'],
 lunch=['You got me lunch?!','You got ME lunch?','You got me... lunch?'],
 pickles=['A double, extra pickles.','A double... Extra pickles.','A double. EXTRA pickles.'],
 sharing=["Oh... I don't mind sharing.","Oh, I don't mind sharing!","Oh. I don't mind sharing."],
 weekends=['I want weekends!','I want WEEKENDS.','I want... weekends.'],
 christmas=['Ask for Christmas!','Ask for CHRISTMAS.','Ask for Christmas...'],
 why=['Why?!','Why...?', 'Why?'],
 sidepieces=['Side pieces get the twenty-sixth.','Side pieces get the twenty sixth.','Sidepieces get the twenty sixth.', 'Side pieces get the twenty-SIXTH.','Sidepieces get the twenty-sixth.'],
 burger=['I meant the BURGER.','I meant... the burger.','I meant the burger!'],
 his=["Oh no, that's his.","Oh, no... That's his.","Oh, no. That's HIS.", "Oh no. That's his."])
choices=dict(seduction=2,pickles=1,sidepieces=5,his=1)
def take(row,i,generate,voice=None):
    k,w,text,d=row
    read=alternates[k][i-1] if i else text
    who=voice or voices[w][1]
    alt=f'p11-{k}-{who}-{i}'
    if k=='sidepieces' and i==5:
        source=take(row,0,generate,who)
        assert source['sha256']=='4fae34c609ab5559e55647ac82383673dfe7701f20d6949e11ec72f38cde72f3'
        alt+='-'+source['sha256'][:16]+'-coda14'
        path=takepath(who,read,alt,'0.1.14')
        if generate and not path.exists():
            src=raw(source['path'])
            stop=82560
            assert np.array_equal(src[11040:stop],wav(source['path']))
            phase=np.clip((np.arange(len(src))-stop+480)/1440,0,1)
            curve=(1-np.cos(phase*np.pi))/2
            fade=np.clip((stop+6720-np.arange(len(src)))/720,0,1)
            cooked=(src*10**(14*curve/20)*fade).astype('f')
            tmp=path.with_suffix('.tmp.wav')
            wavfile.write(tmp,rate,cooked[:stop+6720])
            assert digest(tmp)=='0367b6760a0f5d184d8e6ec3e348f2c3d26cb77c39536afd82ad236322cdd06c'
            os.link(tmp,path)
            tmp.unlink()
    if who=='tanner':
        source=take(row,i,generate,'jean')
        alt+='-'+source['sha256'][:16]+'-27568-079'
        path=takepath(who,read,alt,'0.1.14')
        if generate and not path.exists():
            tmp=path.with_suffix('.tmp.wav')
            sp.run(['ffmpeg','-v','error','-y','-i',source['path'],'-af',
                'asetrate=27568,aresample=48000,atempo=0.79,equalizer=f=2700:t=q:w=1:g=1.6',
                '-c:a','pcm_s24le',tmp],check=True)
            os.link(tmp,path)
            tmp.unlink()
    e=schedule('part11',[row],{k:0},{k:alt},generate and who!="tanner" and not (k=="sidepieces" and i==5),voices={w:(w,who)},deliveries={k:read})[0]
    e['delivery']=read
    return e
if "voices" in sys.argv:
    trial=[take(r,i,True,v) for r in lines if r[1]=='S' for v in ('azelma','fantine','cosette','alba') for i in range(len(alternates[r[0]])+1)]
    dump("out/part11/trials.json",trial)
    takes=[take(r,i,True) for r in lines for i in range(len(alternates[r[0]])+1)]
    takes.extend(e for e in trial if e['path'] not in {a['path'] for a in takes})
    takes.extend(take(r,i,True,'jean') for r in lines if r[1]=='X' for i in range(len(alternates[r[0]])+1))
    dump('out/part11/compare.json',trial)
    dump('out/part11/ensemble.json',[r for r in takes if r['delivery']==r['text']])
    takes=list({r['path']:r for r in takes}.values())
    dump("out/part11/audition.json",takes)
    wavfile.write(
        "out/part11/audition.wav",
        rate,
        np.concatenate([np.r_[norm(wav(t["path"]), -20), np.zeros(22000)] for t in takes]).astype("f"),
    )
else:
    events = []
    clock = 0
    for row in lines:
        k = row[0]
        e = take(row, choices.get(k, 0), False)
        a = clock + gaps[k]
        clock = a + e["end"]
        e.update(start=a, end=clock, startSample=a * spf, endSample=a * spf + e["samples"])
        events.append(e)
        print(k, a, clock)
    board = compose(events)
    print(board["frames"], board["frames"] / 30)
    lock = root / "approved.json"
    manifest = {r["id"]: [r["take"], r["path"], r["sha256"]] for r in events}
    if "approve" in sys.argv:
        dump(lock, manifest)
    if manifest != json.loads(lock.read_text()):
        raise ValueError("Take mismatch. Audition before approving.")
    write(board, "STORYBOARD")
    dump(root / "shots.json", board)
    dump(root / "performance.json", events)
