import json,os,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'tmp/t87')); sys.path.insert(0,str(ROOT/'shorts/scripts'))
PROJ=ROOT/'tmp/t82/proj'
import common, shot_samples
os.environ.setdefault('TMPDIR',str(ROOT/'tmp/t87/bpy'))
job,_,rows=common.build(PROJ, ROOT/'tmp/t84/params_final.json', anchor_u=True)
rows=[r for r in rows if r['shot']=='c07']
for i in (1,2):
    out=ROOT/('tmp/t87/det%d'%i); out.mkdir(parents=True,exist_ok=True)
    shot_samples.render(PROJ,job,rows,out,workers=3)
    print(i,[hashlib.sha256((out/('%s_%s.png'%(r['shot'],r['tag']))).read_bytes()).hexdigest()[:12] for r in rows])
