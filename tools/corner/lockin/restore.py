"""Cold restore of a private source milestone with only declared recovery bytes."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from .transaction import safe, check
from .lab import cli


def git(root,env,*args):
    check(root.resolve()==root and root.is_relative_to('/tmp') and root.name=='repo','not a private checkout')
    return subprocess.check_output(['git','--no-optional-locks',*args],cwd=root,env=env,text=True).strip()


def source(root,env,base):
    """Pin proposed code and path relocations before computing the prep manifest."""
    check(base.parent==root/'corner/episodes' and base.resolve()==base,'invalid test source')
    names=['corner/engine','corner/library/vehicles/pink_coupe/v1','corner/history',
           'corner/reference','tools/corner','tools/video_check.py',str(base.relative_to(root))]
    git(root,env,'add','-u','--','corner','tools','README.md')
    git(root,env,'add','--',*[k for k in names if (root/k).exists()])
    changes=git(root,env,'diff','--cached','--name-only').splitlines()
    check(changes and not any(k.startswith(('corner/films/','archive/')) or
          any(part in Path(k).parts for part in ('__pycache__','audio','work','checks','versions'))
          for k in changes),'unexpected fixture source '+str([k for k in changes if '/checks/' in k]))
    parent=git(root,env,'rev-parse','HEAD')
    tree=git(root,env,'write-tree')
    commit=git(root,env,'commit-tree',tree,'-p',parent,'-m','Isolated production rehearsal')
    git(root,env,'update-ref','refs/heads/main',commit,parent)
    for key in ('engine/pink_coupe/__init__.py','library/vehicles/pink_coupe/v1/provenance.json'):
        git(root,env,'ls-files','--error-unmatch','--','corner/'+key)
    return commit


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def verify_inputs(base,source,root):
    receipt=json.loads((base/'direction.json').read_bytes())
    check(set(receipt['inputs'])==set(receipt['recovery']),'incomplete recovery metadata')
    count=0
    for name,entry in receipt['recovery'].items():
        dest=safe(root/'corner',name)
        sha=receipt['inputs'][name]
        check(entry['sha256']==sha and len(sha)==64,'unbound recovery input '+name)
        if entry['storage']=='input-store':
            blob=safe(source,'checks/direction-inputs/'+sha)
            check(blob.stat().st_size==entry['size'] and digest(blob)==sha,'missing or changed '+name)
            check(not dest.exists(),'unexpected cached input '+name)
            dest.parent.mkdir(parents=True,exist_ok=True)
            with blob.open('rb') as src,dest.open('xb') as out:
                shutil.copyfileobj(src,out)
            count+=1
        else:
            check(entry['storage']=='git','unrecognized storage')
        check(dest.stat().st_size==entry['size'] and digest(dest)==sha,'bad restored input '+name)
    return dict(files=len(receipt['inputs']),restored=count)


def cold(root,env):
    # Keep the same scratch location for config and relative paths. The fresh
    # checkout never shares working files, an index, a cache or a lock with it.
    slot='corner/episodes/part19'
    revision=git(root,env,'rev-parse','refs/corner/part19/prep')
    check(git(root,env,'rev-parse',revision+'^')==git(root,env,'rev-parse','HEAD'),'wrong source parent')
    old=root.parent/'retained'
    old.mkdir(mode=0o700)
    for name in ('repo','home','cache','locks','logs','tmp'):
        p=safe(root.parent,name)
        check(p.is_dir(),'invalid rehearsal input')
        p.rename(old/name)
        p.mkdir(mode=0o700)
    src=old/'repo'
    folder=src/slot
    git(root,env,'init','-q','-b','main')
    # Fetch from our private object database with no local transport or alternates.
    for key in ('objects','config'):
        obj=src/'.git'/key
        if obj.is_file():
            shutil.copy2(obj,root/'.git'/key)
        else:
            shutil.copytree(obj,root/'.git'/key,dirs_exist_ok=True)
    check(not git(root,env,'remote') and not (root/'.git/objects/info/alternates').exists(),'shared Git')
    git(root,env,'update-ref','refs/heads/main',revision,'0'*40)
    git(root,env,'read-tree',revision)
    git(root,env,'checkout-index','--all')
    base=root/slot
    check(not any(p.exists() for p in [root/'archive/corner',root/'corner/library/vo/cache',
          base/'checks',base/'work',base/'audio',base/'candidate.mp4']),'not a cold checkout')
    for dep in ('blender','phonon','parakeet','pocket-tts'):
        shutil.copytree(src/'tools'/dep,root/'tools'/dep,dirs_exist_ok=True)
    for p in (root/'tools').rglob('*'):
        check(not p.is_symlink(),'linked dependency')
    meta=json.loads((base/'.recovery.json').read_bytes())
    check(meta['stamp']['episode']==19 and meta['step']=='prep','milestone identity')
    for name,entry in meta['files'].items():
        check(entry['source']=='git' and digest(safe(base,name))==entry['sha256'],'milestone file '+name)
    result=verify_inputs(base,folder,root)
    result.update(source=revision, files_in_save=len(meta['files']))
    receipt=json.loads((base/'direction.json').read_bytes())
    generated=[*receipt['outputs'],'direction.json','prepared.json']
    for name in generated:
        safe(base,name).unlink()
    r=cli(root,env,'build 19 prep --wait 270')
    check(' running ' not in r['summary'][0],'unfinished restore prep')
    for name in generated+['audio/mix.wav','take-decisions.json','approved.json']:
        check(digest(base/name)==digest(folder/name),'restore mismatch '+name)
    result['compared']=generated+['audio/mix.wav','take-decisions.json','approved.json']
    check(not (root/'archive/corner').exists(),'archive dependency')
    return result
