from pathlib import Path
import json,os,subprocess,sys,time,datetime,resource
here=Path.cwd()
def measure(name,command,folder):
    log = here / (name+'.log')
    with log.open('w') as f:
        start = time.perf_counter()
        print('start',datetime.datetime.now().isoformat(), name, flush=True)
        r=subprocess.run(command,cwd=here/folder,stdout=f,stderr=subprocess.STDOUT, env={**os.environ,**({'MESA_SHADER_CACHE_DISABLE':'true'} if folder!='old' else {})})
        t = time.perf_counter() - start
        rec={'end':datetime.datetime.now().isoformat(),'name':name,'wall_s':round(t,3),'cmd':command,'exit':r.returncode}
        print(json.dumps(rec),flush=True)
        with open('timing.jsonl','a') as fp:print(json.dumps(rec),file=fp)
for task in sys.argv[1:]:
    if task in ('fast','base'): measure(task,['sh','run'],task)
    elif task=='p12':measure('p12full','sh part12/run part12/print.py out/part12/review.mp4 720 4'.split(),'old')
    else:
        if task=='12x1800' and not (here/'spot.log').exists():measure('spot',['sh','spot.sh'],'.')
        count, frames = map(int,task.split('x'))
        measure(task,[os.environ['PY'],os.environ['OPT']+'/experiments/bench60.py','--src',str(here/'fast/src'),'--frames',str(frames),'--crowd',str(count),'--out',str(here/(task+'.mp4'))],'.')
