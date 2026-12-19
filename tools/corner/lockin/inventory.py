"""Read-only starting tree, archived inputs and release provenance."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess

ROOTS = ('corner/films','corner/library','corner/benchmarks','corner/kit','corner/car',
         'corner/evidence','archive/moves','archive/corner')


def canonical(obj):
    return json.dumps(obj, separators=(',', ':'), sort_keys=True).encode()


def fingerprint(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def contents(root, name):
    path = root/name
    s = path.lstat()
    row = dict(mode=stat.S_IMODE(s.st_mode), size=s.st_size)
    if stat.S_ISLNK(s.st_mode):
        row.update(type='link', target=os.readlink(path))
    elif stat.S_ISDIR(s.st_mode):
        row.update(type='directory')
    elif stat.S_ISREG(s.st_mode):
        with path.open('rb') as src:
            row.update(type='file',sha256=hashlib.file_digest(src,'sha256').hexdigest())
    else:
        raise ValueError(f'special file {name}')
    # Reading may update atime on relatime filesystems.
    t = path.lstat()
    if t[:7] != s[:7] or t.st_mtime_ns != s.st_mtime_ns or t.st_ctime_ns != s.st_ctime_ns:
        raise ValueError(f'changed during inventory {name}')
    return row


def inventory(root, git, env, base):
    entries = {}
    for item in git('ls-tree','-rz',base,root=root).split('\0'):
        if not item:
            continue
        head, name = item.split('\t',1)
        mode,kind,blob = head.split()
        entries[name] = dict(mode=mode,kind=kind,blob=blob)
    rows = {}
    groups = {'git':sorted(entries)}
    for folder in ROOTS:
        d = root / folder
        if not d.is_dir() or d.resolve()!=d:
            raise ValueError(f'missing or linked inventory {folder}')
        names = sorted(str(p.relative_to(root)) for p in d.rglob('*'))
        groups[folder] = [folder,*names]
        if folder=='archive/corner':
            for n in range(1,19):
                key = f'{folder}/part{n}'
                groups[key] = [k for k in names if k==key or k.startswith(key+'/')]
                if not groups[key]:
                    raise ValueError(f'missing historical root {key}')
    names = sorted(set().union(*groups.values()))
    check = subprocess.run(['git','-c','safe.directory='+str(root),'check-ignore','-z','--stdin'],
                           cwd=root,env=env,input=b''.join(os.fsencode(k)+b'\0' for k in names
                           if k not in entries),capture_output=True)
    if check.returncode not in (0,1):
        raise ValueError(check.stderr.decode()[:500])
    ignored = set(os.fsdecode(check.stdout).split('\0'))
    for name in names:
        row = contents(root,name)
        if name in entries:
            row.update(storage='tracked',git=entries[name])
        else:
            row.update(storage='ignored' if name in ignored else 'untracked')
        rows[name] = row
    summary = {}
    for group,names in groups.items():
        summary[group] = dict(count=len(names),bytes=sum(rows[p]['size'] for p in names if rows[p]['type']=='file'),
                              sha256=fingerprint([[p,rows[p]] for p in names]))
    return rows, summary


def releases(root,git,rows):
    tags = {}
    for n in (17,18):
        prefix = f'corner/films/part{n}'
        files = [prefix+x for x in ('.mp4','.md','.checks.json')]
        commit = git('log','-1','--diff-filter=A','--format=%H','--',files[0], root=root)
        if not commit.startswith('1005eef' if n==17 else '4829c51'):
            raise ValueError(f'unexpected release commit Part {n}')
        for path in files:
            if (git('rev-parse',commit+':'+path,root=root) != rows[path]['git']['blob']
                or git('ls-tree',commit+'^','--',path,root=root)
                or git('hash-object',path,root=root)!=rows[path]['git']['blob']):
                raise ValueError(f'cannot establish release of {path}')
        record = json.loads((root/files[2]).read_bytes())
        movie = rows[files[0]]['sha256']
        card = (root/files[1]).read_text()
        source = record['approval']['commit']
        if not (movie == record['approval']['approved_sha256'] == record['verified']['master_sha256']
                and source in card and movie in card):
            raise ValueError(f'inconsistent release {prefix}')
        git('merge-base','--is-ancestor',source,commit,root=root)
        tags[f'part{n}'] = commit
    return tags
