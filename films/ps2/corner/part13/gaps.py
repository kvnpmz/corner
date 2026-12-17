from sound import *
rows=json.load(open('part13/performance.json'))
reasons=dict(hair='regret and eyelid',no='track pole',night='mimosa reveal',off='hear the room',correction='read fifty then loosen tie',morning='straighten tie',fitted='dismount',cant='elastic clears mattress',inside='discover grips',call='nest and fold',twice='hand back glasses',once='let twice hang')
log=[];last=0
for r in rows:
    a,b=r['startSample'],r['endSample']
    x=wavfile.read('audio/part13/'+r['speaker']+'.wav')[1][a:b].mean(1)
    levels=np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(1))
    i,j=np.where(levels>.03981*levels.max())[0][[0,-1]]
    on,off=int(a+i*240),int(a+(j+1)*240)
    gap=(on-last)/rate
    why=reasons.get(r['id'],'')
    print(r['id'],round(gap,3),why)
    assert gap<=.5 or why
    assert gap<=dict(call=8,twice=5,fitted=3,night=3,correction=3).get(r['id'],2)
    log.append(dict(id=r['id'],on=on,off=off,gap=gap,payoff=why))
    last=off
median=float(np.median([e['gap'] for e in log[2:]]))
print('median',median)
assert median<=.5 and 0<(json.load(open('part13/shots.json'))['frames']*1600-off)/48000<=1.1
dump('out/part13/verification/gaps.json',dict(median=median,events=log))
