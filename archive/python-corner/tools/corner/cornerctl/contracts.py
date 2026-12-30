"""Trusted production identities. Historical readers never grant a write capability."""
import contextlib
import contextvars
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tomllib
from .errors import RefusedError

TOOL = Path(__file__).resolve().parent
DEFINITION = TOOL/'directed-v1.json'
CURRENT = 'directed-v1'
TEMPLATES = TOOL.parent/'templates'/CURRENT
SELECTED = contextvars.ContextVar('episode', default=None)
BRIDGE = '40ccc192822edff24d5926ed3a064a5f2addb1c5882992f848ece7a514c9f40d'


def workspace(root):
    return root.parents[2] if root == Path('/workspace/archive/python-corner/corner') else root.parent


def insist(ok, reason):
    if not ok:
        raise RefusedError(reason)


def local(base, name):
    path = base/name
    insist(not Path(name).is_absolute() and '..' not in Path(name).parts
           and path.resolve()==path and path.is_relative_to(base),f'unsafe path {path}')
    return path


def shown(path):
    """A path as messages name it, from the project the command works in."""
    root=(SELECTED.get() or [None])[0]
    return path.relative_to(root) if root and path.is_relative_to(root) else path


def read(path):
    insist(path.resolve()==path and path.is_file() and path.stat().st_nlink==1,
           f'{shown(path)} is missing or is not a plain file')
    return path.read_bytes()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def template_rows():
    rows = []
    for p in sorted(TEMPLATES.rglob('*'),key=lambda p:p.as_posix()):
        insist(not p.is_symlink(),f'linked template {p}')
        if not p.is_dir():
            rows.append([p.relative_to(TEMPLATES).as_posix(),sha(read(p)),bool(p.stat().st_mode&0o111)])
    insist(rows,'restore directed-v1 templates')
    return rows


def identity(n):
    insist(type(n) is int and n>0,'choose a positive episode number')
    definition=read(DEFINITION)
    data=json.loads(definition)
    insist(data['contract']==CURRENT and data['master']==BRIDGE,'unknown definition')
    return dict(schema=1,episode=n,contract=CURRENT,style=data['style'],
                definition_sha256=sha(definition),
                templates_sha256=sha(json.dumps(template_rows(),separators=(',',':')).encode()))


def slot(root,n):
    insist(type(n) is int and n>0,'invalid episode number')
    return local(root,f'episodes/part{n}')


def select(root,n):
    root=Path(root).resolve()
    SELECTED.set((root,n) if n else None)
    return slot(root,n) if n else None


def selected(root):
    value=SELECTED.get()
    if value and value[0]==root:
        return slot(root,value[1])
    return local(root,'next')


def between(root):
    marker=workspace(root)/'archive/lock-in/INCOMPLETE'
    insist(not os.path.lexists(marker),'migration incomplete, use lock_in.py --resume or --undo')


def heading(path):
    m=re.match(rb'^# Part ([1-9]\d*)\b',read(path))
    insist(m, f'invalid episode heading {path}')
    return int(m[1])


def install(name,n):
    data=read(local(TEMPLATES,name))
    if name == 'release.toml' and TOOL == Path('/workspace/archive/python-corner/tools/corner/cornerctl'):
        data=data.replace(b'checker_shared = "/workspace/tools/video_check.py"',
                          b'checker_shared = "/workspace/archive/python-corner/tools/video_check.py"')
    return data.replace(b'@N@',str(n).encode())


def validate(root,n):
    between(root)
    base=slot(root,n)
    stamp=local(base,'contract.toml')
    if not stamp.exists():
        raise RefusedError(f'{stamp.relative_to(root)} is missing, put back its last version from Git')
    try:
        value=tomllib.loads(read(stamp).decode())
        expected=identity(n)
        insist(value.keys()==expected.keys() and all(type(value[k]) is type(v) and value[k]==v
               for k,v in expected.items()),'unsupported, stale or downgraded production contract')
        insist(heading(base/'EPISODE.md')==n,'contract and card disagree')
        for p in base.rglob('*'):
            insist(not p.is_symlink(),f'{p.relative_to(root)} is a link, put the real file there')
        for name in (*json.loads(read(DEFINITION))['entries'],'storage.py'):
            p=local(base,name)
            insist(read(p)==install(name,n) and bool(p.stat().st_mode&0o111)==bool(
                   (TEMPLATES/name).stat().st_mode&0o111),f'restore managed {p.relative_to(root)}')
        settings=tomllib.loads(read(base/'verify-inputs.toml').decode())
        insist(set(settings)=={'checks'} and type(settings['checks']) is dict,'invalid verification defaults')
        verify=tomllib.loads(read(base/'release.toml').decode())['verify']
        core=tomllib.loads(install('release.toml',n).decode())['verify']
        reviews=verify.pop('reviews')
        required=core.pop('reviews')
        insist(verify==core and len({r['name'] for r in reviews})==len(reviews)
               and all(r in reviews for r in required)
               and all(type(r.get('required')) is bool and type(r['command']) is list
                       and all(isinstance(t,str) and '\n' not in t for t in r['command'])
                       for r in reviews),'restore release.toml forced checks and six required reviews')
        for r in reviews:
            if r in required:
                continue
            script=local(root,r['script'])
            insist(script.is_relative_to(base),'review script outside this episode')
            insist(r['required'] and re.fullmatch(r'[\w-]+',r['name']) and script.suffix=='.py'
                   and r['command'][:3]==['sh',f'episodes/part{n}/run',str(script.relative_to(root))],
                   'extra reviews must use an explicit local script')
        return value
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
        raise RefusedError(f'repair Part {n} wiring: {exc}') from exc


def released(root,n):
    film=local(root,f'films/part{n}.mp4')
    checks=film.with_suffix('.checks.json')
    if checks.exists():
        record=json.loads(read(checks))
        if 'contract' in record or 'schema' in record:
            insist(record.get('schema')==2 and record.get('contract')==identity(n),
                   'unsupported release, use its source checkout')
            return CURRENT
    data=json.loads(read(local(root,'history/index.json')))
    hits=[r for r in data['parts'] if r['part']==n]
    insist(len(hits)==1,'unknown release, inspect its source checkout')
    row=hits[0]
    for key,path in (('master',film),('card',film.with_suffix('.md')),('checks',checks)):
        if row[key]:
            insist(sha(read(path))==row[key]['sha256'],f'historical {key} changed for Part {n}')
    if row['layout']=='directed-unstamped':
        insist(row['master']['sha256']==BRIDGE and row['source']==record['approval']['commit']
               and record['verified']['master_sha256']==record['approval']['approved_sha256']==BRIDGE,
               'unverified historical bridge')
    return row['layout']


def source_reviews(root,n):
    from .ratchet import baseline
    kind=released(root,n)
    insist(kind in ('directed-unstamped',CURRENT),'read-only layout, see history/README.md')
    baseline(root,n)
    archive=local(workspace(root),f'archive/corner/part{n}')
    raw=read(archive/'release.toml')
    if kind=='directed-unstamped':
        receipt=json.loads(read(archive/'direction.json'))
        insist(sha(raw)==receipt['inputs']['next/release.toml'],'archived wiring changed')
        for name in ('run','build.sh','storage.py','verify-inputs.toml'):
            insist(sha(read(archive/name))==receipt['inputs']['next/'+name],f'changed bridge {name}')
    else:
        insist(tomllib.loads(read(archive/'contract.toml').decode())==identity(n),'archived stamp mismatch')
    names=json.loads(read(DEFINITION))['reviews']
    return [r['name'] for r in tomllib.loads(raw.decode())['verify']['reviews'] if r['name'] not in names]


@contextlib.contextmanager
def lock(folder,name):
    folder=Path(folder)
    insist(folder.resolve()==folder,'linked lock folder')
    folder.mkdir(parents=True,exist_ok=True)
    fd=os.open(local(folder,name+'.lock'),os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        insist(os.fstat(fd).st_nlink==1,'aliased lock')
        fcntl.flock(fd,fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def paths(n,argv):
    rel=f'episodes/part{n}'
    return [rel+arg[4:] if arg=='next' or arg.startswith('next/') else arg for arg in argv]
