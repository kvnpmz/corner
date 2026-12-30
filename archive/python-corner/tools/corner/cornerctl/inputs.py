"""Describe and verify the recovery source of each consumed input."""
from pathlib import Path
import json
import os
import subprocess
from .contracts import workspace, TOOL, TEMPLATES, DEFINITION, read, sha, local, insist
from .repository import git_command


TELLING = {*(f'commands/{name}.py' for name in ('metrics', 'inspect', 'status', 'stop', 'doctor', 'help', 'look')),
           'catalog.py', 'progress.py', 'looks.py', 'measure.py', 'audit.py', 'auditreport.py', 'viewing.py'}


def tooling():
    """The tools a film was prepared with. Modules that only tell somebody something never decide what it becomes."""
    files=[DEFINITION, TOOL.parents[1]/'video_check.py',TOOL.parents[1]/'video_check.requirements.txt']
    files.extend(p for p in TEMPLATES.rglob('*') if p.is_file())
    files.extend(p for p in TOOL.rglob("*.py") if p.parent != TOOL/"sources" and str(p.relative_to(TOOL)) not in TELLING)
    files.extend((TOOL.parent/'release/cornerrelease').rglob('*.py'))
    return {str(p.relative_to(TOOL.parents[1])):sha(read(p)) for p in sorted(files)}


def recovery(root, inputs):
    tracked=subprocess.check_output(git_command(root,'ls-tree','-r','--name-only','-z','HEAD'),cwd=root)
    tracked=set(os.fsdecode(tracked).split('\0'))
    copies=[]
    manifest={}
    for name,value in sorted(inputs.items()):
        p=local(root,name)
        data=read(p)
        insist(sha(data)==value,f'changed input {name}')
        stored=name not in tracked
        if stored:
            copies.append(name)
        manifest[name]=dict(size=len(data),sha256=value,storage='input-store' if stored else 'git')
    return copies,manifest


def verify(root,base,receipt):
    insist(receipt['version']==2 and receipt['tooling']==tooling(),'stale tool or receipt')
    inputs=receipt['inputs']
    manifest=receipt['recovery']
    insist(manifest.keys()==inputs.keys(),'incomplete recovery manifest')
    copies=set()
    for name,item in manifest.items():
        path=local(root,name)
        insist(any(path.is_relative_to(d) for d in (base,root/'engine',root/'kit',root/'library',root/'audio/music')),
               f'input outside episode or shared roots {name}')
        insist(item['sha256']==inputs[name] and item['size']==path.stat().st_size,'stale '+name)
        if item['storage']=='input-store':
            copies.add(name)
            insist(sha(read(base/'checks/direction-inputs'/inputs[name]))==inputs[name], 'lost '+name)
        else:
            insist(item['storage']=='git','unknown recovery class')
    insist(copies==set(receipt['saved']),'missing recovery entries')
    for name in ('contract.toml','run','build.sh','release.toml','verify-inputs.toml'):
        insist(str((base/name).relative_to(root)) in inputs,'unbound '+name)

def check_imports(root,base,modules):
    for key,module in modules.items():
        file=getattr(module,'__file__',None)
        if not file:
            continue
        path=Path(file).resolve()
        if path.is_relative_to(root/'episodes'):
            insist(path.is_relative_to(base) and not path.is_relative_to(base/'media'),
                   f'{key} imported outside slot {path}')
        insist(not any(path.is_relative_to(d) for d in (root.parent/'archive',workspace(root)/'archive/corner',workspace(root)/'discard',root/'next')),
               f'archived module {key} {path}')
