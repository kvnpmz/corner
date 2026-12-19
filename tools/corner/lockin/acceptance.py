"""A rehearsal is successful only if every required case has positive evidence."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from .exercise import exercise
from .inventory import fingerprint
from .lab import cli, smoke, adapt, screening
from .restore import cold
from .transaction import check, image, save, safe, publish
from .migration import TESTS, audit_rows


def payload(plan,blobs,number):
    return {name:(blobs[meta['after']['sha256']],meta['after']['mode'])
            for phase in plan['changes'] if phase['phase']<=number for name,meta in phase['files'].items()}


def private_case(d,folder,plan,blobs,number):
    folder.mkdir(mode=0o700)
    root,env=d.private(folder,True,payload(plan,blobs,number) if number else None)
    (folder/'env.json').write_text(json.dumps(env))
    return root,env


def invoke(root,env,cwd,argv):
    check(root.resolve()==root and root.is_relative_to('/tmp'),'only in an isolated checkout')
    p=subprocess.run([sys.executable,'-B',*argv],cwd=root/cwd,env=env,capture_output=True,text=True,timeout=1500)
    check(p.returncode==0,f'{argv} {p.stdout[-500:]} {p.stderr[-500:]}')
    return (p.stdout if p.stdout else p.stderr)[-500:]


def alltests(d,root,env):
    reports=d.suites(root,env)
    check(len(reports)==3 and all(x['count']>0 and x['code']==x['skipped']==0
                                  for x in reports.values()),f'required suite failed {reports}')
    return reports


def compatible(before,after):
    check(before.keys()==after.keys(),'changed inspection coverage')
    for name,(code,old) in before.items():
        actual,new=after[name]
        check(code==actual and old['ok']==new['ok'] and old['result']==new['result'],name+' exit')
        check(old.keys()<=new.keys(),name+' missing JSON fields '+str(old.keys()-new.keys()))
        for field in ('episode','measurements','master','stage','sha256','frames','flags','seconds',
                      'video','audio','msaa','preset','max_lag_samples','LUFS','dBTP'):
            if field in old:
                check(new.get(field)==old[field],name+' '+field)
        if name=='help':
            check({r['name'] for r in old['commands']}<={r['name'] for r in new['commands']},'missing command')
        if name.startswith('release'):
            check(old['preflight']['stage']==new['preflight']['stage']=='released','preflight')
    return sorted(before)


def docs(root,env):
    checks={}
    import importlib.util
    for name in ['doctor','lint','help','prompt keep 18']:
        checks[name]=cli(root,env,name)['summary']
    check(all('failed:' not in line and 'not found' not in line and 'missing' not in line
              for line in checks['doctor']),'doctor failed '+str(checks['doctor']))
    cli(root,env,'reference accept --style 2',False)
    checks['map']=invoke(root,env,'corner',['repo_map.py','--check'])
    paths=['README.md','tools/corner/README.md',*['corner/'+doc+'.md' for doc in
           ('README','CONTRACT','DIRECTING','FILMMAKING','PLAN_NEXT','PROMPT_TEMPLATE',
            'PRODUCTION','PRODUCTION_RULES','STYLE','history/README')]]
    spec=importlib.util.spec_from_file_location('check_links',root/'tools/check_links.py')
    lib=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    # The disposable checkout omits most ignored resources. Verify every additional link
    # against its source before copying a file or representing an existing directory.
    for doc in paths:
        for _,raw in lib.links((root/doc).read_text()):
            target=lib.target_of(raw)
            if not target:
                continue
            p=((root/doc).parent/target).resolve()
            check(p.is_relative_to(root),f'absolute or escaping guide link {doc} {target}')
            if p.exists():
                continue
            src=Path('/workspace')/p.relative_to(root)
            check(src.resolve()==src and src.exists(),f'missing or linked guide target {doc} {target}')
            if src.is_dir():
                p.mkdir(parents=True,exist_ok=True)
            else:
                check(src.stat().st_size<10485760,'large guide target '+target)
                p.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(src,p)
    checks['links']=invoke(root,env,'.',['tools/check_links.py',*paths])
    # The metrics command consumes private session data. Use its real CLI fixture
    # with a synthetic rollout and SQLite database for the budget and result line.
    checks['metrics']=invoke(root,env,'tools/corner/tests',[
        '-m','unittest','-v','test_metrics.MetricsTests.test_metrics_default_output_and_write'])
    for name in ('help','status 18 --brief','ratchet','ratchet 18','doctor','lint'):
        result=invoke(root,env,'corner',[str(root/'tools/corner/corner'),*name.split()])
        check(result.rstrip().splitlines()[-1].startswith('RESULT '),name+' footer')
    return checks


def parallel(root,env,prep=False):
    project=root/'corner'
    claims=['new --from 18','new --from 18']
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda command:cli(root,env,command),claims))
    numbers=sorted(x['episode'] for x in results)
    check(numbers==[20,21],'parallel slot collision')
    cli(root,env,'fork 20 --from 18',False)
    check(not (project/'episodes/part22').exists(),'advanced after conflict')
    for n in numbers:
        base=project/f'episodes/part{n}'
        check((base/'contract.toml').is_file() and not (base/'SCRIPT.md').exists(),'unexpected inheritance')
    prompt=cli(root,env,'prompt produce 19')
    check('episodes/part19/PROMPT.md' in prompt['prompt'],'wrong prompt')
    invoke(root,env,'corner',['repo_map.py'])
    invoke(root,env,'corner',['repo_map.py','--check'])
    if prep:
        from .restore import digest
        def snapshot(folder):
            return {str(p.relative_to(folder)):digest(p) for p in folder.rglob('*') if p.is_file()}
        guarded=[project/'episodes/part19',project/'episodes/part21',project/'next']
        before=[snapshot(path) for path in guarded]
        adapt(root,env,project/'episodes/part20')
        check([snapshot(path) for path in guarded]==before,'another slot changed during parallel prep')
        check((project/'episodes/part20/prepared.json').is_file(),'second slot prep')
    return numbers


def refusals(root,env):
    project=root/'corner'
    slot=project/'episodes/part19'
    sha=hashlib.sha256((slot/'candidate.mp4').read_bytes()).hexdigest()
    gate='gate 19 --sha '+sha
    cli(root,env,gate)
    cli(root,env,'gate 19 --sha '+'0'*64,False)
    direction=json.loads((slot/'direction.json').read_bytes())
    index=json.loads((slot/'checks/evidence-index.json').read_bytes())
    take=next(k for k in direction['inputs'] if k.startswith('library/vo/'))
    saved=slot/'checks/direction-inputs'/direction['inputs'][take]
    still=next(k for k in index['evidence'] if '/full_' in k)
    names=[slot/'contract.toml',root/'tools/corner/templates/directed-v1/play.py',slot/'release.toml',
           slot/'cues.json',saved,project/take,slot/'candidate.srt',slot/'afternoon.glsl',slot/'audio/foley.wav',
           project/still,slot/'checks/evidence-index.json',slot/'candidate.sha256',project/'engine/directed.py',
           slot/'checks/review-notes.txt',slot/'checks/guide-draft.md',slot/'work/early/night/workprint.mp4']
    tests=[]
    for path in names:
        check(path.resolve()==path and path.is_relative_to(root) and root.is_relative_to('/tmp'),'unsafe fixture mutation')
        original=path.read_bytes()
        before=image(path)
        try:
            path.write_bytes(b'' if path.name in ('review-notes.txt','guide-draft.md') else b'invalid\n')
            result=cli(root,env,gate,False)
            check(result['result'] in ('refused','fail'),'unexpected failure '+str(path))
            tests.append(str(path.relative_to(root)))
        finally:
            path.write_bytes(original)
            check(image(path)==before,'fixture restoration '+str(path))
    cli(root,env,gate)
    return dict(sha=sha,cases=tests,passed=index['passed'])


def history(root,env):
    results={}
    for n in range(1,19):
        row=cli(root,env,f'status {n} --brief')
        check(row['stage']=='released' and row['master']['verified'],f'Part {n} status')
        results[n]=row['contract']
        if n<15:
            msg=cli(root,env,f'ratchet {n}',False)
            check('unavailable' in str(msg['summary']),'missing historical benchmark diagnostic')
    return results


def comparison(root,env,first,second,folder):
    runner='from cornerctl.reference import compare; from pathlib import Path; import sys; compare(*map(Path,sys.argv[1:]))'
    folder.mkdir(mode=0o700)
    invoke(root,dict(env,PYTHONPATH=str(root/'tools/corner')),'corner',
           ['-P','-c',runner,str(root/'corner'),str(first),str(second),str(folder)])
    return json.loads((folder/'metrics.json').read_bytes())


def run_all(d,plan,rows,blobs,parent):
    run=fingerprint(plan)
    folder=parent/run
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    check(folder.resolve()==folder and folder.stat().st_uid==os.geteuid() and
          not folder.stat().st_mode&0o077,'unsafe rehearsal directory')
    attempt=Path(tempfile.mkdtemp(dir=folder,prefix='attempt-'))
    result=dict(digest=run,results={})
    def passed(case,value):
        check(case in TESTS and value,case)
        path=attempt.name+'/evidence/'+str(TESTS.index(case))+'.json'
        save(folder,path,value)
        result['results'][case]=dict(passed=True,evidence=path,sha256=d.digest(folder/path))
    stage=0
    try:
        with tempfile.TemporaryDirectory(prefix='lockin-matrix-',dir='/tmp') as tmp:
            tmp=Path(tmp)
            transcripts={}
            for stage in range(9):
                print('Rehearsing stage',stage,file=sys.stderr,flush=True)
                receipt=f'phase-{stage}.json'
                signed=f'phase-{stage}.complete'
                # Bind each checkpoint to the entire driver, inputs and cumulative
                # postimages. Never import a receipt based only on a phase number.
                key=fingerprint({**plan,'changes':plan['changes'][:max(1,stage)],
                                 'paths':None,'directories':None,'required':None,'phase':stage})
                cache=safe(parent,'validated-'+key)
                if stage<8 and (cache/signed).exists():
                    fact=d.load(safe(cache,signed))
                    check(fact==dict(key=key,stage=stage,sha256=d.digest(safe(cache,receipt))),
                          'changed rehearsal evidence '+str(stage))
                    record=d.load(safe(cache,receipt))
                    if stage==0:
                        baseline=record['checks']
                    compatible(baseline,record['checks'])
                    if stage==1:
                        passed('migration recovery',record['selftest'])
                    if stage==2:
                        check(record['catalog']==18,'missing catalog evidence')
                    if stage>=3:
                        check(record['fork']=='passed','missing fork tests')
                    if stage in (0,3,4,5,6,7):
                        check(len(record['tests'])==3 and all(r['count'] and r['code']==r['skipped']==0
                              for r in record['tests'].values()),'missing required suite results')
                    transcripts[stage]=record
                    print('Verified previous rehearsal phase',stage,file=sys.stderr,flush=True)
                    continue
                root,env=private_case(d,tmp/str(stage),plan,blobs,stage)
                observations=d.inspect(root,env)
                if stage==0:
                    baseline=observations
                compatible(baseline,observations)
                record=dict(checks=observations)
                if stage==1:
                    selftest=invoke(root,env,'.',['tools/corner/lock_in.py','--self-test'])
                    record['selftest']=dict(selftest='passed',detail=selftest)
                    passed('migration recovery',record['selftest'])
                if stage==2:
                    record['catalog']=len(d.load(root/'corner/history/index.json')['parts'])
                    check(record['catalog']==18,'catalog')
                if stage in (0,3,4,5,6,7,8):
                    try:
                        record['tests']=alltests(d,root,env)
                    finally:
                        for log in root.parent.glob('suite-*.log'):
                            publish(attempt/f'{stage}-{log.name}',log.read_bytes())
                if stage==8:
                    d.discard_cache(root)
                    passed('guides',docs(root,env))
                    record['history']=history(root,env)
                if stage>=3:
                    smoke(root,env,d.inspect,['--prep','--movie'] if stage==8 else [])
                    record['fork']='passed'
                if stage<8:
                    cache.mkdir(mode=0o700,exist_ok=True)
                    save(cache,receipt,record)
                    save(cache,signed,dict(key=key,stage=stage,sha256=d.digest(cache/receipt)))
                else:
                    save(attempt,receipt,record)
                transcripts[stage]=record
                if stage<8:
                    shutil.rmtree(root.parent)
            for key,case in (('tools/corner','CLI'),('tools/corner/release','release'),('.','video and voices')):
                passed(case,{str(i):t['tests'][key] for i,t in transcripts.items() if 'tests' in t})
            passed('released evidence',dict(phases=transcripts,compatibility=compatible(baseline,observations)))
            passed('production and refusal cases',refusals(root,env))
            passed('parallel claims',parallel(root,env,True))
            # The dedicated synthetic delivery suite must prove all recovery boundaries.
            cases=invoke(root,env,'tools/corner/release',
                         ['-m','unittest','discover','-s','tests','-p','test_recovery.py','-v'])
            check((root/'tools/corner/release/tests/test_recovery.py').is_file()
                  and 'Ran 6 tests' in cases,'missing delivery-recovery suite')
            copy,env2=private_case(d,tmp/'repeat',plan,blobs,8)
            smoke(copy,env2,d.inspect,['--prep'])
            restored=cold(copy,env2)
            d.discard_cache(tmp/'repeat')
            screening(copy,env2)
            passed('archive recovery',dict(suite='test_recovery',detail=cases,restore=restored))
            tail='corner/episodes/part19/candidate.mp4'
            metrics=comparison(root,env,root/tail,copy/tail,attempt/'comparison')
            passed('reference repeatability',metrics)
            passed('rollback',exercise(d.ROOT,d.ENV,d.git,d.quiet,plan,rows,blobs))
        check(set(result['results'])==set(TESTS),'incomplete rehearsal')
        audit_rows(d.ROOT,rows,set())
        save(folder,'acceptance.json',result)
        return dict(mode='rehearsed',digest=run,results=result['results'],blockers=[])
    except Exception as exc:
        save(attempt,'failure.json',dict(stage=stage,reason=str(exc),results=result['results']))
        raise


def final(d,home,plan):
    receipt=home/'final-tests.json'
    if receipt.exists():
        value=d.load(safe(home,receipt.name))
        check(value.get('run')==home.name and value['head']==d.git('rev-parse','HEAD')
              and value['reference']['shots'] and value['restore']['restored'],'unbound final results')
        return
    with tempfile.TemporaryDirectory(prefix='lockin-final-',dir='/tmp') as td:
        head=d.git('rev-parse','HEAD')
        root,env=d.private(Path(td),True,{},head)
        for name in plan['paths']:
            check((root/name).exists(),'missing final path '+name)
        final_tests=alltests(d,root,env)
        d.discard_cache(root)
        guides=docs(root,env)
        readers=history(root,env)
        evidence=d.load(home/'tests.json')['results']['released evidence']
        baseline=d.load(safe(home,evidence['evidence']))['phases']['0']['checks']
        comparison_checks=compatible(baseline,d.inspect(root,env))
        smoke(root,env,d.inspect,['--prep','--movie'])
        production=refusals(root,env)
        slots=parallel(root,env,True)
        repeat=Path(td)/'repeat'
        repeat.mkdir(mode=0o700)
        copy,env2=d.private(repeat,True,{},head)
        smoke(copy,env2,d.inspect,['--prep'])
        restored=cold(copy,env2)
        screening(copy,env2)
        tail='corner/episodes/part19/candidate.mp4'
        metrics=comparison(root,env,root/tail,copy/tail,Path(td)/'comparison')
        sheet=(Path(td)/'comparison/comparison.png').read_bytes()
        if not (home/'comparison.png').exists():
            publish(home/'comparison.png',sheet)
        check(safe(home,'comparison.png').read_bytes()==sheet,'comparison changed')
        save(home,receipt.name,dict(run=home.name,head=head,tests=final_tests,production=production,
             slots=slots,guides=guides,readers=readers,reference=metrics,restore=restored,
             compatibility=comparison_checks,sheet=d.digest(home/'comparison.png')))
