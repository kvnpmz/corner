import json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'tmp/t87')); sys.path.insert(0,str(ROOT/'shorts/scripts'))
PROJ=ROOT/'tmp/t82/proj'
import common, shot_samples, picture_gate as pg
os.environ.setdefault('TMPDIR',str(ROOT/'tmp/t87/bpy'))
mode=sys.argv[1]; shots=sys.argv[2].split(',')
p=json.load(open(Path(os.environ.get('P','tmp/t84/params_final.json'))))
if mode=='nokeys': p['shots']={k:{} for k in p['shots']}
if mode=='nobase': p['base']={}
out=ROOT/('tmp/t87/two_%s'%mode); out.mkdir(parents=True,exist_ok=True)
job=common.merge_base(json.load(open(PROJ/'scene/blender.json')), p['base'])
rows=shot_samples.gate_times(PROJ,job)
job=shot_samples.apply_params(job,p,rows)
rows=[r for r in shot_samples.gate_times(PROJ,job) if r['shot'] in shots]
shot_samples.render(PROJ,job,rows,out,workers=6)
shot_samples.write_manifest(rows,out,out/'samples.json')
ref=pg.reference_video(PROJ); ov=pg.overlay_mask(PROJ,ref)
rep=pg.evaluate(json.load(open(out/'samples.json'))['samples'],ref,overlay=ov,acceptance='two_time')
for t in rep['two_time']:
    print(mode,t['shot'],t['hits'],[ '%+.3f'%d['gen'] for d in t['detail']])
