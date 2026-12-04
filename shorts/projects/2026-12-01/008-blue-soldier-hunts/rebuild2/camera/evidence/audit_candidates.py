import importlib.util, json
from pathlib import Path
P=Path('/root/.agentcraft/bunker-rebuild/worktrees/workspace/juniper-t11/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2')
spec=importlib.util.spec_from_file_location('b',P/'scene/build_real_set.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
bundle,layout=b.load_inputs();ev={'manifest_sha256':bundle['manifest_sha256'],'manifest_assets':bundle['manifest']['assets'],'layout_sha256':b.sha256(b.LAYOUT_PATH)}
b.build_world(bundle['by_id'],json.loads(b.LAYOUT_PATH.read_text()),ev)
out={}
for path in sorted((P/'camera/evidence/cand13').glob('*.json')):
 a=b.audit_frusta(None,path,{'cameras':{}})
 r=next(x for x in a['shots'] if x['shot']==13)
 out[path.stem]={'visible':r['set_vertices_in_frustum'],'groups':r['visible_by_group'],'pos':r['position_m'],'lens':r['lens_mm']}
print('CANDIDATE_AUDIT',json.dumps(out,sort_keys=True),flush=True)
