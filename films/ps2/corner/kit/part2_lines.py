import json,os,sys
B=json.load(open(os.path.join(os.path.dirname(__file__),'..','storyboard','storyboard.json')))
out=[]
for s in B['shots']:
    for i,d in enumerate(s['audio']['dialogue']):
        out.append(dict(shot=s['id'],idx=i,speaker=d['speaker'],text=d['text'],start_s=s['start_s'],dur_s=s['duration_s'],file=f"audio/vo/part2/s{s['id']}_{i}_{d['speaker'].lower()}.wav"))
json.dump(out,open(sys.argv[1],'w'),indent=1)
for o in out: print(o['file'],o['text'])
