"""Inspect the measured ABBA blocks and compute alternate projections with fixed startup."""
from pathlib import Path
import statistics as stat
import json,re,subprocess
log=Path('p12full.log').read_text()
old_tot=next(r['wall_s'] for r in (json.loads(x) for x in Path('timing.jsonl').read_text().splitlines()) if r['name']=='p12full' and not r['exit'])
start=float(re.search(r'^0 ([0-9.]+)$',log,re.M).group(1))
data=json.loads(Path('paired/result.json').read_text())
rows=data['blocks']
assert len(rows)==4 and [r['name'] for r in rows]==['old','new','new','old']
assert rows[0]['frames']==rows[1]['frames'] and rows[2]['frames']==rows[3]['frames']
sample=rows[0]['frames']+rows[2]['frames']
assert len(set(sample))==len(sample)
cam=json.loads(Path('old/part12/cameras.json').read_text())['frames']
geo={}
for f in Path('paired').glob('geo*.json'):
    geo.update(json.loads(f.read_text()))
print('matched frames',len(sample),'shots',len(set(cam[i][0] for i in sample)), 'actors per frame',round(stat.mean(geo[str(i)][0] for i in sample),3))
print('dynamic triangles min mean max',*[round(fn(geo[str(i)][1] for i in sample)) for fn in [min,stat.mean,max]])
for k in (2,3): print('mean worker seconds to generate or expand geometry', round(stat.mean(geo[str(i)][k] for i in sample),5))
for r in rows:
    f=Path('paired')/(str(r['index'])+'_'+r['name']+'.mp4')
    fields=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames','-of','csv=p=0',str(f)]).decode().strip()
    assert fields=='720,1280,'+str(r['n']),fields
    print(r['name'],r['index'],'sec/clip first, last write, exit',*[round(r[k],3) for k in ['first_s','feed_s','time_s']])
shared=start
old_60=(old_tot-shared)/1769*1800+shared
def fmt(t):return f'{int(round(t))//60}m {int(round(t))%60:02d}s'
for method in ('steady','total'):
    def rate(row):
        return (row['feed_s']-row['first_s'])/(row['n']-1) if method=='steady' else row['time_s']/row['n']
    rates=[rate(r) for r in rows]
    control=(rates[0]+rates[3])/2
    new=(rates[1]+rates[2])/2
    projected=(old_60-shared)*new/control+shared
    pair1=(old_60-shared)*rates[1]/rates[0]+shared
    pair2=(old_60-shared)*rates[2]/rates[3]+shared
    print(method,'ms/frame old and new',round(control*1000,2),round(new*1000,2),'ratio',round(new/control,4),'paired ratios',round(rates[1]/rates[0],3),round(rates[2]/rates[3],3))
    print('raw extrapolations with 77 s setup',fmt(control*1800+shared),fmt(new*1800+shared))
    print('scaled to full old render',fmt(old_60),fmt(projected),'block spread',fmt(pair1),fmt(pair2))
