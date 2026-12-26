"""Semantic job identity, shell-safe rejoin commands, and what the film's last job came to."""
import shlex
import time
from pathlib import Path
from .contracts import CURRENT, slot


def build(mode,argv):
    if argv:
        return argv[3:] if len(argv)>2 and argv[2]=='engine/render_cut.py' else argv[2:]
    return shlex.split(mode)


def verify(mode,argv):
    if mode == 'full':
        return ['--full']
    changed=mode.startswith('changed:')
    groups=mode.removeprefix('changed:').split('+')
    return (['--changed'] if changed else [])+(['--only',','.join(groups)] if groups!=['standard','episode','release'] else [])


def check(mode,argv):
    return ['--'+mode] if mode in ('deep','replay') else []


def direct(mode,argv):
    return mode.split()


KINDS=dict(build=build,check=check,verify=verify,direct=direct,prepare=direct)


def resume(kind,n,mode,argv=None):
    return shlex.join(['corner',kind,str(n),*KINDS[kind](mode,argv)])


def identity(kind,n,mode,argv,project):
    return dict(kind=kind,episode=n,contract=CURRENT,cwd=str(Path(project).resolve()),
                args=KINDS[kind](mode,argv),command=argv)


def matches(job,kind,n,mode,argv,project):
    wanted=identity(kind,n,mode,argv,project)
    return job.get('identity')==wanted and job.get('command')==argv and job.get('mode')==mode


def overtaken(root,n,job):
    """The film's own sources that changed after this job began, so its result is about older ones."""
    folder=slot(Path(root).resolve(),n)
    own=(p for p in folder.glob('*') if p.suffix in ('.py','.glsl') or p.name in ('SCRIPT.md','cues.json','voices.json'))
    began = float(job.get('work_started') or job.get('started') or 0)
    return sorted(p.name for p in own if p.stat().st_mtime > began)


def last(cfg,root,n):
    """The newest job of one film, and the public command that joins or repeats it.

    state is running, finished, failed, stopped or cut off. A job is cut off when it began and never ended, and nothing
    holds the film's lock: it was killed, or the computer restarted. The copy in the film's own folder survives
    that. A release holds the same lock without a job record. None means no job is on record.
    """
    from .runner import RECORD, _holder_pid, _lock_held, _read_json
    folder=Path(cfg['limits']['lock_dir'])
    lock=folder/f'part{n}.lock'
    job=_read_json(folder/f'part{n}.job.json') or _read_json(slot(Path(root).resolve(),n)/'checks/cli'/RECORD)
    if not (isinstance(job,dict) and job.get('episode')==n and job.get('kind') in KINDS
            and job.get('cwd') in (None,str(Path(root).resolve()))):
        job=None
    held=lock.is_file() and _lock_held(lock)
    pid=_holder_pid(lock) if held else None
    if held and not (job and (job.get('status')=='running' or job.get('pid')==pid)):
        return dict(state='running',kind='release',mode='',pid=pid,secs=None,log=None,command=f'corner release {n} --status')
    if not job:
        return None
    done=job.get('status')=='done'
    state=('running' if held and not done else 'cut off' if not done else 'finished' if job.get('exit_code')==0
           else 'stopped' if job.get('stopped') else 'failed')
    began=float(job.get('started') or 0)
    resources = job.get('resources') or {}
    nested = None
    if state == 'running' and resources.get('id'):
        from .telemetry import collect
        for row in collect(dict(CORNER_RUN_ID=resources['id'], CORNER_LOCK_DIR=str(folder))):
            if row['stage'] == 'recognition':
                nested = row.get('waiting')
    return dict(resources=resources, nested_wait=nested, state=state,kind=job['kind'],mode=job.get('mode') or '',pid=pid,exit=job.get('exit_code'),
                secs=int(time.time()-began) if state=='running' else job.get('secs'),
                at=float(job.get('ended') or began),log=job.get('log'),started=began,stages=job.get('stages') or {},
                waiting_for=job.get('waiting_for') if state=='running' else None,
                command=resume(job['kind'],n,job.get('mode') or '',job.get('command')))


def age(then):
    seconds=max(0,time.time()-float(then))
    if seconds<120:
        return f'{int(seconds)}s ago'
    return f'{int(seconds//60)}m ago' if seconds<7200 else f'{int(seconds//3600)}h ago'


def describe(job):
    """One job in a few words."""
    if job['kind']=='release':
        return f'a release is running (pid {job["pid"] or "?"})'
    name=job['command'].removeprefix('corner ')
    if job['state']=='running':
        if job.get('waiting_for'):
            return f'{name} is {job["waiting_for"]}'
        return f'{name} has been running for {job["secs"]}s'
    if job['state']=='cut off':
        return f'{name} was cut off, it began {age(job["at"])} and nothing is running now'
    return f'{name} {"was stopped" if job["state"]=="stopped" else job["state"]} {age(job["at"])}'
