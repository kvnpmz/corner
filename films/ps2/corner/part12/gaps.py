from sound import *
rows=json.load(open('part12/performance.json'))
reasons=dict(patience='Kiss holds across the opening sound boundary',stop='Ribbon match and chair plant',dance='Bride removes the glass',mentioned='Mom turns him under her arm',grinding='Hip roll and duck',father='Open palm enters',wish='Bridal scoop',weigh='Gus slides on the glasses',knees='Reveal of the lane and cake',got='Run',son='Catch',quote='Cake cascade',smiling='Eyebrow wipe, glasses lower')
log=[];last=0
for r in rows:
    a,b=r['startSample'],r['endSample']
    x=wavfile.read('audio/part12/'+r['speaker']+'.wav')[1][a:b].mean(1)
    levels=np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(1))
    i,j=np.where(levels>.03981*levels.max())[0][[0,-1]]
    on,off=int(a+i*240),int(a+(j+1)*240)
    gap=(on-last)/rate
    why=reasons.get(r['id'],'')
    print(r['id'],round(gap,3),why)
    assert gap<=.5 or why
    assert gap<= (2 if why in ['Run','Catch','Cake cascade'] or r['id']=='patience' else 1)
    log.append(dict(id=r['id'],on=on,off=off,gap=gap,payoff=why))
    last=off
median=float(np.median([e['gap'] for e in log[2:]]))
print('median',median)
assert median<=.25 and 0<(json.load(open('part12/shots.json'))['frames']*1600-off)/48000<=.7
dump('out/part12/verification/gaps.json',dict(median=median,events=log))
