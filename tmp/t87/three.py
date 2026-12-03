import json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'tmp/t87')); sys.path.insert(0,str(ROOT/'shorts/scripts'))
PROJ=ROOT/'tmp/t82/proj'
import common, shot_samples, blender_render, picture_gate as pg
shots=sys.argv[1].split(','); out=ROOT/'tmp/t87'/sys.argv[2]; out.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('TMPDIR',str(ROOT/'tmp/t87/bpy'))
job,_,rows=common.build(PROJ, ROOT/"tmp"/"t84"/"params_final.json", anchor_u=bool(os.environ.get("C08_U")))
rows=[r for r in rows if r['shot'] in shots]
rc=shot_samples.render(PROJ, job, rows, out, workers=6)
shot_samples.write_manifest(rows,out,out/'samples.json')
man=json.load(open(out/'samples.json'))['samples']
ref=pg.reference_video(PROJ); ov=pg.overlay_mask(PROJ,ref)
rep=pg.evaluate(man,ref,overlay=ov,acceptance='two_time')
for t in rep['two_time']:
    print(t['shot'],t['hits'],['%+.3f'%d['gen'] for d in t['detail']])
