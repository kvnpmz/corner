import json,os,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'tmp/t87')); sys.path.insert(0,str(ROOT/'shorts/scripts'))
PROJ=ROOT/'tmp/t82/proj'
import common, shot_samples, blender_render
os.environ.setdefault('TMPDIR',str(ROOT/'tmp/t87/bpy'))
orig=json.load(open(ROOT/'tmp/t87/orig_scene.json'))
params=json.load(open(ROOT/'tmp/t84/params_final.json'))
job=common.merge_base(orig, params['base'])
rows=shot_samples.gate_times(PROJ,job)
job=shot_samples.apply_params(job,params,rows)
rows=[r for r in shot_samples.gate_times(PROJ,job) if r['shot']!='c08']
out=ROOT/'tmp/t87/proof13_orig'; out.mkdir(parents=True,exist_ok=True)
rc=shot_samples.render(PROJ,job,rows,out,workers=6)
print("render rc",rc)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
same=diff=0
for r in rows:
    n="%s_%s.png"%(r['shot'],r['tag'])
    a=sha(out/n); b=sha(ROOT/'tmp/t87/final43'/n)
    if a==b: same+=1
    else:
        diff+=1; print("DIFF",n)
print("identical",same,"differ",diff,"of",len(rows))
