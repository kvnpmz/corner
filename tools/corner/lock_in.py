#!/workspace/venv/bin/python3 -B
"""Lock The Corner between releases. Invoke from the repository root."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib

PY = '/workspace/venv/bin/python3'
ROOT = Path('/workspace')
LOCKS = Path('/dev/shm/corner-locks')
START = 'b9bc8519f85d395e24d3eff39dee5ef0bdba1886'
PLAN = 'LOCK_IN_PLAN.md'
PLAN_SHA = '91da5ce5dadeecd0e7598047dcb32ffe7a84487c7e73b196867b6e6cda488631'
RELEASE = '4829c5150833d7fe971b250e53246188d52a78b5'
MASTER = '40ccc192822edff24d5926ed3a064a5f2addb1c5882992f848ece7a514c9f40d'
ENV = dict(PATH='/workspace/venv/bin:/usr/local/bin:/usr/bin:/bin', GIT_OPTIONAL_LOCKS='0',
           GIT_NO_LAZY_FETCH='1', PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1',
           MESA_SHADER_CACHE_DISABLE='true', LC_ALL='C.UTF-8', GIT_TERMINAL_PROMPT='0',
           GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null',
           GIT_NO_REPLACE_OBJECTS='1', HOME='/nonexistent')


class Stop(Exception):
    pass


def require(value, message):
    if not value:
        raise Stop(message)


def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git(*args, root=ROOT, env=ENV):
    return subprocess.check_output(['git', '-c', 'safe.directory='+str(root), *args],
                                   cwd=root, env=env, text=True).rstrip('\n')


def regular(root, rel, directory=False):
    p = root / rel
    require(not Path(rel).is_absolute() and '..' not in Path(rel).parts
            and p.resolve() == p and p.is_relative_to(root), f'unsafe path {p}')
    s = p.lstat()
    require(stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode) and s.st_nlink == 1,
            f'not a private regular path {p}')
    return p


def load(path):
    return json.loads(path.read_bytes())


@contextlib.contextmanager
def available(folder=LOCKS, create=False):
    require(folder.resolve()==folder, f'linked lock directory {folder}')
    with contextlib.ExitStack() as scope:
        for name in ('new', 'release', 'part18', 'part19'):
            p = folder / (name + '.lock')
            if p.is_symlink():
                raise Stop(f'linked lock {p}')
            if create or p.exists():
                fd = os.open(p, os.O_NOFOLLOW | (os.O_RDWR | os.O_CREAT if create else os.O_RDONLY), 0o600)
                scope.callback(os.close, fd)
                s = os.fstat(fd)
                require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, f'unsafe lock {p}')
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise Stop(f'busy {p}')
        yield


def quiet(root=ROOT, locks=LOCKS):
    for name in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'BISECT_LOG', 'rebase-apply',
                 'rebase-merge', 'sequencer', 'index.lock', 'HEAD.lock', 'refs/heads/main.lock'):
        require(not os.path.lexists(root/'.git'/name), f'pending Git operation {name}')
    require(git('symbolic-ref', 'HEAD', root=root) == 'refs/heads/main', 'branch changed')
    require(git('rev-parse', '--show-toplevel', root=root) == str(root), 'wrong repository')
    for p in (root/'corner/episodes', root/'corner/next'):
        require(not p.is_symlink(), f'linked {p}')
        if p.exists():
            for item in p.iterdir():
                require(p.name == 'next' and item.name == 'PROMPT.md', f'active work {item}')
                regular(root, item.relative_to(root))
    for p in locks.glob('part*.job.json'):
        info = load(regular(locks, p.name))
        require(info['status'] == 'done' and info.get('ended'), f'unfinished job {p}')
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            args = (proc/'cmdline').read_bytes().split(b'\0')
            cwd = (proc/'cwd').resolve(strict=True)
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
        if any(Path(os.fsdecode(arg)).name in ('corner', 'corner-release', 'render_cut.py',
                    'build.sh', 'cornerctl.job', 'cornerctl.verifyrun') for arg in args[:5]
               if len(arg) < 256 and not arg.startswith(b'-')):
            require(not (cwd.is_relative_to(root) or any(arg.startswith(os.fsencode(root)+b'/')
                        and not arg.startswith(b'/workspace/venv/bin/python') for arg in args)),
                    f'possible concurrent production PID {proc.name} cwd={cwd}')


def release(root):
    a = regular(root, 'archive/corner/part18', True)
    project = root/'corner'
    films = regular(root, 'corner/films', True)
    require(not any(int(m[1]) > 18 for p in [*films.iterdir(), *a.parent.iterdir()]
                    if (m := re.match(r'part(\d+)\b', p.name))), 'later production')
    for suffix in ['.mp4', '.md', '.checks.json']:
        f = regular(films, 'part18'+suffix)
        path = str(f.relative_to(root))
        require(git('log', '-1', '--format=%H', '--diff-filter=A', '--', path, root=root) == RELEASE
                and git('hash-object', path, root=root) == git('rev-parse', RELEASE+':'+path, root=root)
                == git('rev-parse', 'HEAD:'+path, root=root), f'delivery blob {path}')
    record = load(films/'part18.checks.json')
    approval = load(regular(a, 'checks/release/approval.json'))
    state = load(regular(a, 'checks/release/state.json'))
    certificate = load(regular(a, 'checks/master.json'))
    movie = digest(films/'part18.mp4')
    source = approval['commit']
    require(movie == MASTER == approval['approved_sha256'] == approval['candidate_sha256']
            == record['checks']['sha256'] == record['render']['movie']
            == record['verified']['master_sha256'] == certificate['sha256']
            and approval == record['approval'] and record['checks']['status'] == 'pass'
            and record['verified']['status'] == 'ok' and certificate['status'] == 'pass'
            and record['episode'] == approval['episode'] == state['episode'] == 18
            and len(certificate['checks']) == record['verified']['checks'] == 11
            and all(c['status']=='PASS' for c in certificate['checks']), 'Part 18 verification')
    steps = state['steps']
    require(all(steps[k]['status']=='ok' for k in ('approve','promote','verify','guides','deliver'))
            and all(steps[k]['master_sha256']==movie for k in ('promote','verify','deliver'))
            and steps['verify'] == record['verified'] and not (a/'candidate.mp4').exists()
            and not (a/'EPISODE.md').exists() and not (a/'work').exists(), 'incomplete archive')
    require(digest(regular(a, 'candidate.sha256')) == approval['candidate_sidecar_sha256']
            and (a/'candidate.sha256').read_text().split()[0] == movie, 'candidate sidecar')
    card = (films/'part18.md').read_text()
    require(re.fullmatch('[0-9a-f]{40}', source) and source in card and movie in card
            and card.startswith('# Part 18 ') and len(card.splitlines()) == 15, 'card')
    git('merge-base', '--is-ancestor', source, RELEASE, root=root)
    receipt = load(regular(a, 'direction.json'))
    require(git('rev-parse', source+':corner/next/direction.json',root=root)
            == git('hash-object', str(a/'direction.json'),root=root), 'source receipt')
    for k,v in receipt['inputs'].items():
        p = regular(a, k[5:]) if k.startswith('next/') else regular(project, k)
        require(digest(p) == v, f'input {k}')
    for k,v in receipt['outputs'].items():
        require(digest(regular(a,k)) == v, f'output {k}')
    for k in receipt['saved']:
        sha = receipt['inputs'][k]
        require(digest(regular(a,'checks/direction-inputs/'+sha)) == sha, f'saved {k}')
    return dict(movie=movie, source=source, delivery=RELEASE, inputs=len(receipt['inputs']))


def start(held=False):
    require(Path.cwd() == ROOT and Path(sys.executable).samefile(PY) and __debug__
            and sys.dont_write_bytecode, 'use workspace Python -B from /workspace')
    regular(ROOT, '.git', True)
    quiet()
    with (contextlib.nullcontext() if held else available()):
        require(git('rev-parse', 'HEAD') == START, 'starting HEAD changed')
        require(not git('diff', '--cached','--name-only'), 'dirty index')
        require(not git('diff', '--name-only'), 'dirty workspace')
        require(all(row.startswith('H ') for row in git('ls-files','-v').splitlines()), 'hidden index state')
        require(set(git('ls-files','--others','--exclude-standard').splitlines())
                <= {PLAN, 'corner/next/PROMPT.md'}, 'unrelated files')
        spec = regular(ROOT, PLAN)
        require(digest(spec) == PLAN_SHA, 'spec changed')
        s = spec.stat()
        return dict(head=START, tree=git('rev-parse','HEAD^{tree}'), plan=PLAN_SHA,
                    tracked=bool(git('ls-files','--',PLAN)), owner=[s.st_uid,s.st_gid],
                    mode=stat.S_IMODE(s.st_mode), **release(ROOT))


def release_pages(folder):
    require(folder.resolve()==folder and folder.parent==Path('/tmp') and
            folder.name.startswith(('lockin-lab-','lockin-baseline-','lockin-seed-')) and
            folder.stat().st_uid==os.geteuid() and not folder.stat().st_mode&0o077,'not a private copy')
    discard_cache(folder)


def discard_cache(folder):
    require(folder.resolve()==folder and folder.is_relative_to('/tmp') and folder!=Path('/tmp')
            and folder.stat().st_uid==os.geteuid(),'not a scratch directory')
    for p in folder.rglob('*'):
        if not p.is_symlink() and p.is_file() and p.stat().st_size>=64*1024 and p.stat().st_nlink==1:
            with regular(folder,p.relative_to(folder)).open('rb') as f:
                os.posix_fadvise(f.fileno(),0,0,os.POSIX_FADV_DONTNEED)


def private(folder, full=False, changes=None, revision=START):
    root = folder/'repo'
    root.mkdir()
    for d in ('home','tmp','locks','logs','cache'):
        (folder/d).mkdir()
    env = dict(ENV, HOME=str(folder/'home'), TMPDIR=str(folder/'tmp'),
               XDG_CACHE_HOME=str(folder/'cache'), HYPOTHESIS_STORAGE_DIRECTORY=str(folder/'cache/hypothesis'))
    for d in ['tools/corner','corner','archive/corner/part18','archive/corner/part17']:
        src = regular(ROOT,d,True)
        require(not any(p.is_symlink() for p in src.rglob('*')), f'linked fixture source {d}')
        shutil.copytree(src, root/d)
    for p in (ROOT/'tools').glob('*.py'):
        shutil.copy2(regular(ROOT,p.relative_to(ROOT)), root/'tools')
    shutil.copy2(regular(ROOT,'tools/video_check.requirements.txt'),root/'tools')
    if full:
        for k in git('ls-files','-z').strip('\0').split('\0'):
            dest = root/k
            if not dest.exists():
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(regular(ROOT,k),dest)
        for k in ('objects','refs'):
            src = regular(ROOT, '.git/'+k, True)
            require(not any(p.is_symlink() for p in src.rglob('*')), 'linked Git source')
            shutil.copytree(src,root/'.git'/k)
        for k in ('HEAD','index','config','packed-refs'):
            shutil.copy2(regular(ROOT,'.git/'+k),root/'.git')
        require(not (root/'.git/objects/info/alternates').exists()
                and git('rev-parse','HEAD',root=root)==revision and not git('remote',root=root),
                'unsafe Git copy')
        require(not git('status','--porcelain','--untracked-files=no',root=root),'private copy differs')
        for name in ('storage.py','release.toml'):
            src = regular(ROOT,'archive/corner/part16/part16/'+name)
            dest = root/src.relative_to(ROOT)
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dest)
        for d in ('tools/pocket-tts', 'tools/parakeet', 'tools/phonon'):
            source = regular(ROOT,d,True)
            for p in source.rglob('*'):
                require(p.resolve(strict=True).is_relative_to(source), f'outside dependency {p}')
            shutil.copytree(source,root/d,dirs_exist_ok=True)
        yaml = root/'tools/pocket-tts/english_2026-04.yaml'
        yaml.write_text(yaml.read_text().replace('/workspace/tools/pocket-tts/',str(yaml.parent)+'/'))
        s = root/'corner/engine/sound.py'
        s.write_text(s.read_text().replace('/workspace/tools/',str(root/'tools')+'/'))
        shutil.copy2(ROOT/'.gitignore',root)
        shutil.copy2(ROOT/'README.md',root)
        shutil.copy2(ROOT/PLAN,root)
    if full and changes is None:
        cut=root/'corner/engine/render_cut.py'
        cut.write_text(cut.read_text().replace('PYTHONPATH="/workspace/tools/corner"',
                                               'PYTHONPATH="'+str(root/'tools/corner')+'"'))
        changes={}
    if changes is not None:
        for name,(data,mode) in changes.items():
            target = root/name
            require(target.resolve()==target and target.is_relative_to(root),'unsafe scratch path')
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
            target.chmod(mode)
            require(target.read_bytes()==data and stat.S_IMODE(target.stat().st_mode)==mode,
                    'payload mismatch before private path relocation '+name)
        if full:
            discard_cache(root)
            s=root/'corner/engine/sound.py'
            s.write_text(s.read_text().replace('/workspace/tools/',str(root/'tools')+'/'))
            src=(ROOT/'tools/blender/current').resolve(strict=True)
            require(src.is_relative_to(ROOT/'tools/blender'),'unsafe Blender dependency')
            blender=root/'tools/blender/current'
            blender.mkdir(parents=True,exist_ok=True)
            wrapper=blender/'blender'
            shutil.copy2(src/'blender',wrapper)
            lines=wrapper.read_text().splitlines()
            require(sum(line.startswith('REAL=') for line in lines)==1,'unknown Blender launcher')
            wrapper.write_text('\n'.join('REAL="'+str(src/'blender.real')+'"' if line.startswith('REAL=')
                                          else line.replace('/tmp/.blender-guard',str(folder/'blender-locks'))
                                          for line in lines)+'\n')
            pose=root/'corner/engine/pose_checks.py'
            pose.write_text(pose.read_text().replace('/workspace/tools/blender/current/',str(blender)+'/'))
    # Only relocate known fixture path literals in disposable copies.
    overrides = {'/workspace/tools/corner/':str(root/'tools/corner')+'/',
                 '/workspace/tools/video_check.py':str(root/'tools/video_check.py'),
                 '/workspace/corner':str(root/'corner'), '/dev/shm/corner-locks':str(folder/'locks'),
                 '/dev/shm/corner-logs':str(folder/'logs'), '/dev/shm/corner-cache':str(folder/'cache'),
                 '/dev/shm/corner-release-work':str(folder/'tmp/release'),
                 '/var/tmp':str(folder/'tmp'), '/root/':str(folder/'home')+'/'}
    tool = root/'tools/corner'
    config_path=tool/'corner.toml'
    doctor=config_path.read_text()
    for package in ('blender','phonon','pocket-tts','parakeet'):
        doctor=doctor.replace('/workspace/tools/'+package+'/',str(root/'tools'/package)+'/')
    config_path.write_text(doctor)
    for p in (tool/'corner.toml', *tool.rglob('*.py'), *tool.glob('templates/*/release.toml')):
        if p.name == 'lock_in.py' or p.name == 'test_metrics.py' or p.is_relative_to(tool/'lockin'):
            continue
        src = data = p.read_text()
        for old,new in overrides.items():
            data = data.replace(old,new)
        if data != src:
            p.write_text(data)
    config = tomllib.loads((tool/'corner.toml').read_text())
    for k in ('root','release_tool','checker'):
        require(Path(config['project'][k]).resolve().is_relative_to(root), 'unsafe '+k)
    require(config['project']['venv_python']==PY and config['limits']['lock_dir']==str(folder/'locks'),
            'unexpected interpreter or locks')
    return root, env


def inspect(root, env):
    tool = root/'tools/corner/corner'
    results = {}
    for args in ['status 18 --brief','release 18 --preflight','evidence 18 --check-delivery',
                 'ratchet 18','ratchet','status 17 --brief','fork 19 --from 18 --dry-run','help',
                 *(cmd for n in (15,16,17) for cmd in (f'evidence {n} --check-delivery',f'ratchet {n}'))]:
        p = subprocess.run([PY,'-B',str(tool),'--json',*args.split()], cwd=root/'corner',
                           env=env, text=True, capture_output=True, timeout=60)
        require(p.returncode==0, f'{args} {p.stdout[:500]} {p.stderr[-500:]}')
        out = json.loads(p.stdout)
        require(out['ok'],args)
        if args.startswith('status'):
            require(out['stage']=='released' and out['master']['verified'],args)
        if args.startswith('release'):
            require(out['preflight']['stage']=='released',args)
        if args in ('ratchet','ratchet 18'):
            require(out['measurements']['sha256']==MASTER,args)
        results[args] = [p.returncode,{k:v for k,v in out.items() if k not in ('secs','log','agent','job')}]
    return results


def suites(root,env):
    from concurrent.futures import ThreadPoolExecutor
    require(root.resolve()==root and root.is_relative_to('/tmp'),'test in scratch only')
    reports = {}
    def suite(case):
        cwd,args=case
        tmp=Path(tempfile.mkdtemp(dir=env['TMPDIR'],prefix='suite-'))
        private_env=dict(env,TMPDIR=str(tmp),XDG_CACHE_HOME=str(tmp/'cache'),
                         HYPOTHESIS_STORAGE_DIRECTORY=str(tmp/'hypothesis'))
        proc = subprocess.run([PY,'-B','-m','unittest',*args],cwd=root/cwd,env=private_env,
                              capture_output=True,text=True,timeout=1500)
        log = proc.stdout + proc.stderr
        (root.parent/('suite-'+Path(cwd).name+'.log')).write_text(log)
        match = re.search(r'Ran (\d+) tests?', log)
        skips = re.search(r'skipped=(\d+)', log)
        reports[cwd] = dict(code=proc.returncode, count=int(match[1]) if match else 0,
                           skipped=int(skips[1]) if skips else 0)
        print(cwd, reports[cwd], log[-3500:] if proc.returncode else '',flush=True,file=sys.stderr)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(suite,[('tools/corner',['discover','-s','tests']),
                             ('tools/corner/release',['discover','-s','tests']),
                             ('.',['tools.test_video_check','tools.test_video_constraints','tools.test_voices'])]))
    return reports


def propose(rows,summary,stage):
    from lockin.history import catalog,guide
    data=catalog(ROOT,rows,summary['tags'],git)
    intro=(ROOT/'corner/README.md').read_text()
    a,b=intro.split('\n',1)
    phases={1:{'corner/history/protected.json':((json.dumps(summary,indent=2,sort_keys=True)+'\n').encode(),0o444),
               PLAN:((ROOT/PLAN).read_bytes(),0o644)},
            2:{'corner/history/index.json':((json.dumps(data,indent=2,sort_keys=True)+'\n').encode(),0o444),
               'corner/history/README.md':(guide(data).encode(),0o444),
               'corner/README.md':((a+'\n\nSee [release history](history/README.md) for archived paths and gaps.\n'+b).encode(),0o644)}}
    tool=Path(__file__).resolve().parent
    for p in [Path(__file__).resolve(),*sorted((tool/'lockin').glob('*.py'))]:
        name=str(p.relative_to(tool.parents[1]))
        phases[1][name]=(p.read_bytes(),0o644)
    for n in range(1,9):
        base=stage/str(n)
        changes=phases.setdefault(n,{})
        for p in sorted(base.rglob('*')):
            require(not p.is_symlink(),f'linked payload {p}')
            if not p.is_file():
                continue
            name=p.relative_to(base).as_posix()
            mode=0o755 if p.name in ('run','build.sh') else 0o644
            if name in rows:
                mode=rows[name]['mode']
            if p.suffix=='.py':
                compile(p.read_bytes(),name,'exec')
            changes[name]=(p.read_bytes(),mode)
    # The first stamped fork must be usable from every existing CLI entry
    # point, including the standalone shipper, before later enforcement lands.
    # Land their readers, schema helpers and matching fixtures with the resolver.
    prerequisites={
        4:['cornerctl/inputs.py'],
        5:['cornerctl/fitness.py','cornerctl/commands/lint.py','cornerctl/commands/ratchet.py',
           'tests/test_cli.py','tests/test_ratchet.py'],
        6:['cornerctl/commands/gate.py']+['release/cornerrelease/'+p+'.py' for p in ('cli','selection','steps')] +
          ['release/tests/test_release.py','cornerctl/durable.py','cornerctl/preflight.py',
           'cornerctl/ratchet.py']}
    for n,files in prerequisites.items():
        for rel in files:
            path='tools/corner/'+rel
            phases[3][path]=phases[n].pop(path)
    phases[3]['corner/engine/directed.py']=phases[4].pop('corner/engine/directed.py')
    from lockin.history import coupe
    assets='corner/library/vehicles/pink_coupe/v1/'
    provenance={}
    for name,sha in coupe(ROOT,rows).items():
        if '/' in name or Path(name).suffix not in ('.glb','.glsl','.npz','.json'):
            continue
        src=regular(ROOT,'archive/corner/part18/media/'+name)
        require(digest(src)==sha,'coupe source '+name)
        phases[4][assets+name]=(src.read_bytes(),0o644)
        provenance[name]=dict(source=str(src.relative_to(ROOT)),sha256=sha)
    phases[4][assets+'provenance.json']=((json.dumps(provenance,indent=2,sort_keys=True)+'\n').encode(),0o644)
    return phases


def main():
    try:
        if sys.argv[1:] == ['--self-test']:
            import unittest
            suite = unittest.defaultTestLoader.loadTestsFromName('lockin.test_transaction')
            return int(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
        if sys.argv[1:2]==['--cool']:
            for arg in sys.argv[2:]:
                release_pages(Path(arg))
            return 0
        if len(sys.argv)==1 or sys.argv[1] not in ('--screen','--lab','--exercise','--inventory','--baseline','--seed','--compare'):
            from lockin.control import main as control
            return control(sys.modules[__name__])
        result = start()
        if sys.argv[1:2]==['--compare']:
            from lockin.acceptance import comparison
            folder=Path(tempfile.mkdtemp(dir='/tmp',prefix='lockin-comparison-'))
            print(folder,flush=True)
            dirs=[Path(s) for s in sys.argv[2:]]
            require(len(dirs)==2 and len(set(dirs))==2,'need two independent rehearsals')
            movies=[]
            for d in dirs:
                require(d.parent==Path('/tmp') and d.resolve()==d and d.name.startswith('lockin-lab-')
                        and d.stat().st_uid==os.geteuid() and not d.stat().st_mode&0o077,'private lab only')
                root=regular(d,'repo',True)
                movie=regular(root,'corner/episodes/part19/candidate.mp4')
                require(digest(movie)==load(regular(movie.parent,'checks/render.json'))['movie'],
                        'unbound movie')
                movies.append(movie)
            metrics=comparison(root,load(regular(dirs[-1],'env.json')),movies[0],movies[1],folder/'review')
            print(json.dumps(metrics,indent=2))
            return 0
        if sys.argv[1:2]==['--seed']:
            d=Path(tempfile.mkdtemp(dir='/tmp',prefix='lockin-seed-'))
            print(d,flush=True)
            inventory_dir=Path(sys.argv[2]).resolve()
            rows=load(inventory_dir/'entries.json')
            summary=load(inventory_dir/'summary.json')
            require(all(summary[k]==v for k,v in result.items()),'starting conditions changed')
            phases=propose(rows,summary,Path(__file__).resolve().parents[2]/'changes')
            changes={k:v for n in range(1,9) for k,v in phases[n].items()}
            project,env=private(d,False,changes)
            tool=project/'tools/corner'
            code='from cornerctl.reference import seed; import json,pathlib; print(json.dumps(seed(pathlib.Path.cwd()),sort_keys=True,indent=2))'
            record=subprocess.check_output([PY,'-B','-P','-c',code],cwd=project/'corner',
                                           env=dict(env,PYTHONPATH=str(tool)))
            require(json.loads(record)['master']==MASTER,'wrong style source')
            (d/'manifest.json').write_bytes(record)
            for opt in ([],['--check']):
                subprocess.run([PY,'-B','repo_map.py',*opt],cwd=project/'corner',env=env,check=True)
            shutil.copy2(project/'corner/REPO_MAP.txt',d/'REPO_MAP.txt')
            return 0
        if sys.argv[1:2]==['--screen']:
            d=Path(sys.argv[2])
            require(d.parent==Path('/tmp') and d.name.startswith('lockin-lab-') and
                    d.resolve()==d and d.stat().st_uid==os.geteuid() and d.stat().st_mode&0o077==0,
                    'expected private lab')
            root=regular(d,'repo',True)
            cfg=tomllib.loads(regular(root,'tools/corner/corner.toml').read_text())
            require(cfg['project']['root']==str(root/'corner') and cfg['limits']['lock_dir']==str(d/'locks'),
                    'wrong lab')
            env=load(regular(d,'env.json'))
            from lockin.lab import cli
            for op in sys.argv[3:]:
                require(op in ['build 19 workprint','build 19 candidate','verify 19 --only standard,episode',
                               'ratchet 19','evidence 19 --check-audio','gate'],'unexpected screening request')
                if op=='gate':
                    op='gate 19 --sha '+digest(regular(root,'corner/episodes/part19/candidate.mp4'))
                if op.startswith(('build','verify')):
                    op+=' --wait 270'
                while True:
                    r=cli(root,env,op)
                    print(r['summary'][:3],flush=True)
                    if ' running ' not in r['summary'][0]:
                        break
            return 0
        if sys.argv[1:2]==['--exercise']:
            from lockin.exercise import exercise
            from lockin.migration import describe
            directory=Path(sys.argv[2]).resolve()
            summary=load(directory/'summary.json')
            rows=load(directory/'entries.json')
            require(all(summary[k]==v for k,v in result.items()),'starting conditions changed')
            phases=propose(rows,summary,Path(__file__).resolve().parents[2]/'changes')
            plan,blobs=describe(ROOT,summary,phases,rows,git)
            print(json.dumps(exercise(ROOT,ENV,git,quiet,plan,rows,blobs)))
            return 0
        if sys.argv[1:2]==['--lab']:
            folder = Path(tempfile.mkdtemp(prefix='lockin-lab-',dir='/tmp'))
            print(folder,flush=True,file=sys.stderr)
            inventory_dir = Path(sys.argv[2]).resolve()
            summary = load(inventory_dir/'summary.json')
            require(all(summary[k]==v for k,v in result.items()),'inventory changed')
            phases=propose(load(inventory_dir/'entries.json'),summary,Path(__file__).resolve().parents[2]/'changes')
            changes={k:v for n in range(1,int(sys.argv[3])+1) for k,v in phases[n].items()}
            root,env=private(folder,'--full' in sys.argv,changes)
            (folder/'env.json').write_text(json.dumps(env))
            from lockin.lab import smoke
            if '--guides' in sys.argv:
                from lockin.acceptance import docs
                print(docs(root,env),flush=True)
            if '--history' in sys.argv:
                from lockin.acceptance import history
                print('Released adapters',history(root,env),flush=True)
            smoke(root,env,inspect,sys.argv[4:])
            if '--negative' in sys.argv:
                from lockin.acceptance import refusals
                print('Refused mutations',refusals(root,env),flush=True)
            if '--restore' in sys.argv:
                from lockin.restore import cold
                print('Cold recovery',cold(root,env),flush=True)
            if '--parallel' in sys.argv:
                from lockin.acceptance import parallel
                print('Parallel claims',parallel(root,env,'--prep' in sys.argv))
            if '--only' in sys.argv:
                cases=sys.argv[sys.argv.index('--only')+1:]
                require(all(re.fullmatch('test_[a-z_]+',case) for case in cases),'invalid test module')
                dest='tools/corner/release/tests' if set(cases)<={'test_release','test_recovery'} else 'tools/corner/tests'
                p=subprocess.run([PY,'-B','-m','unittest',*cases],cwd=root/dest,
                                 env=dict(env,PYTHONPATH=str(root/'tools/corner')),
                                 capture_output=True,text=True,timeout=900)
                log=p.stdout+p.stderr
                (folder/'targeted.log').write_text(log)
                print(log[-350:])
                return p.returncode
            if '--suites' in sys.argv:
                reports=suites(root,env)
                return int(any(t['code'] or not t['count'] or t['skipped'] for t in reports.values()))
            return 0
        if sys.argv[1:] == ['--inventory']:
            from lockin.inventory import inventory, releases
            folder = Path(tempfile.mkdtemp(prefix='lockin-inventory-',dir='/tmp'))
            print(folder,flush=True,file=sys.stderr)
            rows,summary = inventory(ROOT,git,ENV,START)
            result['tags'] = releases(ROOT,git,rows)
            result['roots'] = summary
            start()
            (folder/'entries.json').write_text(json.dumps(rows,sort_keys=True))
            (folder/'summary.json').write_text(json.dumps(result,sort_keys=True,indent=2))
            print(json.dumps({k:v for k,v in summary.items() if '/part' not in k}))
            return 0
        if sys.argv[1:] == ['--baseline']:
            folder = Path(tempfile.mkdtemp(prefix='lockin-baseline-',dir='/tmp'))
            print(folder,flush=True,file=sys.stderr)
            root,env = private(folder,True)
            result['checks'] = inspect(root,env)
            (folder/'checks.json').write_text(json.dumps(result,indent=2))
            result['tests'] = suites(root,env)
            (folder/'baseline.json').write_text(json.dumps(result,indent=2))
            return int(any(t['code'] or not t['count'] or t['skipped'] for t in result['tests'].values()))
        with tempfile.TemporaryDirectory(prefix='lockin-probe-',dir='/tmp') as d:
            root, env = private(Path(d))
            result['checks'] = list(inspect(root,env))
        result['blockers'] = ['unrehearsed phases']
    except Exception as exc:
        result = {'blockers':[f'{type(exc).__name__}: {exc}']}
    print(json.dumps(result,sort_keys=True))
    return int(bool(result['blockers']))


if __name__=='__main__':
    sys.exit(main())
