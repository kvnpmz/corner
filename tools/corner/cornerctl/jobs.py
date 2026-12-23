"""Semantic job identity and shell-safe rejoin commands."""
import shlex
from pathlib import Path
from .contracts import CURRENT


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
