"""Post-delivery evidence. A durable manifest never authorizes production."""
from collections import Counter
import json
import os
import platform
import subprocess
import sys
import tempfile
from .contracts import workspace, read, sha, local, insist, identity
from .util import sha256_file
from .repository import git_command, source as source_commit

MANIFEST='checks/delivery.json'
SEPARATE={MANIFEST,'candidate.mp4','EPISODE.md','checks/release/state.json'}
BULKY=50<<20


def complete(layout,n):
    from .contracts import released, CURRENT
    kind=released(layout.root,n)
    if kind!=CURRENT:
        return
    insist(not layout.next.exists(),'film committed but the episode slot still exists')
    journal=local(workspace(layout.root),f'archive/corner-releases/part{n}.jsonl')
    if journal.exists():
        entry=json.loads(read(journal).splitlines()[-1])
        record=json.loads(read(layout.record(n)))
        insist(entry['step']=='verified' and entry['sha']==record['verified']['master_sha256']
               and entry['manifest']==record['manifest_sha256'],'release archive is incomplete')
        insist(layout.archived(n).is_dir(),'missing release archive')
    from .ratchet import baseline
    baseline(layout.root,n)


def environment():
    import importlib.metadata
    return dict(python=sys.version,platform=platform.platform(),
                packages={p:importlib.metadata.version(p) for p in
                          ('numpy','scipy','Pillow','moderngl','hypothesis','trimesh')},
                ffmpeg=subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0])


def entry(path,storage,name):
    insist(path.is_file() and path.resolve()==path,'invalid durable file '+str(path))
    return dict(path=name,storage=storage,size=path.stat().st_size,sha256=sha256_file(path))


def disposable(path,name,master):
    """Scratch, meshes that a rebuild makes again, Python's caches and further copies of the film."""
    return (name.startswith('work/') or name.startswith('checks/poses/') and name.endswith('.glb')
            or '__pycache__' in name.split('/') or name.startswith('versions/') and sha256_file(path)==master)


def sort_out(layout,master):
    """Each file of a slot with its place after the release. An input of the film is archived wherever it lies."""
    base=layout.next
    inputs=json.loads(read(base/'direction.json'))['inputs']
    for p in sorted(base.rglob('*')):
        insist(not p.is_symlink(),f'linked input {p}')
        name=p.relative_to(base).as_posix()
        if not p.is_file() or name in SEPARATE or name.startswith(('checks/cli/','checks/release/logs/')):
            continue
        if p.relative_to(layout.root).as_posix() not in inputs and disposable(p,name,master):
            yield p,name,'discarded'
        else:
            yield p,name,'input-store' if name.startswith('checks/direction-inputs/') else 'archive'


def bulky(layout,master):
    """Folders in checks/ that would take up most of the archive, largest first. Corner's own never grow that big."""
    sizes=Counter()
    for p,name,storage in sort_out(layout,master):
        parts=name.split('/')
        if storage!='discarded' and parts[0]=='checks' and len(parts)>2:
            sizes['/'.join(parts[:2])]+=p.stat().st_size
    return [(name,size) for name,size in sizes.most_common() if size>BULKY]


def homes(layout):
    """Why the archive or the folder for discarded files cannot take what a release moves there, or None."""
    for place in (layout.archive,layout.discard):
        near=next(p for p in (place,*place.parents) if os.path.lexists(p))
        if place.resolve()!=place or not near.is_dir() or near.stat().st_dev!=layout.next.stat().st_dev:
            return f'{place} has to be a plain folder on the same disk as the film'


def prepare(layout,n,record):
    base=layout.next
    proof=json.loads(read(base/'checks/evidence-index.json'))
    source=json.loads(read(base/'direction.json'))
    files=[]
    discarded=[]
    for p,name,storage in sort_out(layout,record['verified']['master_sha256']):
        (discarded if storage=='discarded' else files).append(entry(p,storage,name))
    for name,meta in source['recovery'].items():
        if meta['storage']=='git':
            files.append(entry(local(layout.root,name),'git',name))
    files.append(entry(layout.candidate,'film',record['checks']['file']))
    data=dict(schema=2,episode=n,contract=identity(n),style=identity(n)['style'],
              source=record['approval']['commit'],master=record['verified']['master_sha256'],
              captions=sha(read(base/'candidate.srt')),approval=record['approval'],verified=record['verified'],
              checks={k:'pass' for k in proof['passed']},environment=environment(),
              gpu=json.loads(read(base/'checks/render.json'))['gpu'],files=files,
              discarded=discarded,discard=layout.discarded(n).relative_to(workspace(layout.root)).as_posix(),
              working_index='pre-cleanup only')
    content=(json.dumps(data,sort_keys=True,indent=2)+'\n').encode()
    path=base/MANIFEST
    if path.exists():
        insist(read(path)==content,'delivery manifest changed')
    else:
        with tempfile.NamedTemporaryFile(dir=path.parent) as out:
            out.write(content)
            out.flush()
            os.fsync(out.fileno())
            os.link(out.name,path)
    record.update(schema=2,contract=identity(n),manifest_sha256=sha(content))
    verify(layout,n,record,base,pre=True)
    return data


def verify(layout,n,record,base=None,pre=False):
    """Compare every kept file with the manifest and return it, with the source commit under the ID it has today."""
    base=layout.archived(n) if base is None else base
    insist(record.get('schema')==2,'historical delivery has no durable manifest, see history/README.md')
    content=read(local(base,MANIFEST))
    insist(sha(content)==record['manifest_sha256'],'delivery manifest mismatch')
    data=json.loads(content)
    insist(data['episode']==record['episode']==n and data['schema']==2
           and data['master']==record['verified']['master_sha256'] and data['approval']==record['approval']
           and data['verified']==record['verified'] and data['source']==record['approval']['commit']
           and data['contract']==record['contract'] and data['checks']
           and data['captions']==sha(read(base/'candidate.srt')), 'inconsistent archive')
    commit=source_commit(layout.root,data['source'])
    for f in data['files']:
        name,storage=f['path'],f['storage']
        if storage=='git':
            local(layout.root,name)
            result=subprocess.run(git_command(layout.root,'show',commit+':./'+name),
                                  cwd=layout.root,capture_output=True)
            insist(result.returncode==0,'missing source blob '+name)
            blob=result.stdout
            insist(len(blob)==f['size'] and sha(blob)==f['sha256'],'source mismatch '+name)
        else:
            insist(storage in ('archive','input-store','film'),'unknown storage class')
            p=local(base,name)
            if storage=='film':
                p=layout.candidate if pre else layout.film(n)
            insist(entry(p,storage,name)==f,'durable file mismatch '+name)
    return data|dict(source=commit)
