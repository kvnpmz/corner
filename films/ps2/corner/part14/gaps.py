import readings
from sound import *
rows=json.load(open('part14/performance.json'))
reasons=dict(christ='peek under arm',movie='steam table clicks',hang='wince',pics='answer',remember='transfer and bite',son='the memory lands',seconds='laugh',birthday='tent, signal, clicks, aisle and crown',squeeze='reaction',where='exit and catch',said='question lands',heard='wait for crowd to die',another='pull, shutter, print and slide',policy='look up',happy='decision and second crown')
log=[];last=0
for r in rows:
    a,b=r['startSample'],r['endSample']
    x=wavfile.read('audio/part14/'+r['speaker']+'.wav')[1][a:b].mean(1)
    levels=np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(1))
    i,j=np.where(levels>.03981*levels.max())[0][[0,-1]]
    on,off=int(a+i*240),int(a+(j+1)*240)
    gap=(on-last)/rate
    why=reasons.get(r['id'],'')
    print(r['id'],round(gap,3),why)
    assert gap<=.5 or why
    assert gap<=dict(birthday=7,another=6,happy=4).get(r['id'],2)
    log.append(dict(id=r['id'],on=on,off=off,gap=gap,payoff=why))
    last=off
median=float(np.median([e['gap'] for e in log[2:]]))
print('median',median)
assert median<=.65 and 0<(json.load(open('part14/shots.json'))['frames']*1600-off)/48000<=3.5
dump('out/part14/verification/gaps.json',dict(median=median,events=log))
