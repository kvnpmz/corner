"""Immutable, local source milestones. Never modify the user's index or HEAD."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from .contracts import slot, validate, insist, read
from .repository import git_command

LIMIT=25*1024**2
STEPS=('approve','prep','workprint','candidate')


def save(project,n,step):
    insist(step in STEPS,'unknown milestone')
    root=project.parent
    base=slot(project,n)
    stamp=validate(project,n)
    with tempfile.TemporaryDirectory() as d:
        env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_INDEX_FILE=str(Path(d)/'index'))
        def git(*args,data=None):
            return subprocess.check_output(git_command(project,*args),input=data,cwd=root,env=env).decode().strip()
        git('read-tree','HEAD')
        ref=f'refs/corner/part{n}/{step}'
        prior=git('for-each-ref','--format=%(objectname)',ref)
        parent=prior or git('rev-parse','HEAD')
        rel=base.relative_to(root)
        git('rm','-qr','--cached','--ignore-unmatch','--',str(rel))
        saved={}
        for p in sorted(base.rglob('*')):
            sub=p.relative_to(base)
            if not p.is_file() or sub.parts[0] in ('checks','work','versions','audio','__pycache__') or (
                    p.name in ('candidate.mp4','candidate.sha256') or p.suffix in ('.mp4','.pyc')):
                continue
            data=read(p)
            sha=hashlib.sha256(data).hexdigest()
            if len(data)>LIMIT or (sub.parts[0]=='media' and sub.name!='manifest.json'):
                blob=base/'checks/direction-inputs'/sha
                insist(blob.is_file() and hashlib.sha256(read(blob)).hexdigest()==sha,
                       f'no recovery blob for omitted {sub}')
                saved[str(sub)]=dict(sha256=sha,source=str(blob.relative_to(base)))
                continue
            oid=git('hash-object','-w','--stdin',data=data)
            git('update-index','--add','--cacheinfo','100755' if p.stat().st_mode&0o111 else '100644',
                oid,str(p.relative_to(root)))
            saved[str(sub)]=dict(sha256=sha,source='git')
        meta=json.dumps(dict(stamp=stamp,step=step,files=saved),sort_keys=True).encode()
        oid=git('hash-object','-w','--stdin',data=meta)
        git('update-index','--add','--cacheinfo','100644',oid,str(rel/'.recovery.json'))
        tree=git('write-tree')
        if prior and git('rev-parse',prior+'^{tree}')==tree:
            return prior
        commit=git('commit-tree',tree,'-p',parent,'-m',f'Local Part {n} {step} milestone')
        git('update-ref',ref,commit,prior or '0'*40)
        return commit
