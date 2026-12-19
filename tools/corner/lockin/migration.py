"""One immutable changeset per phase. Recovery never infers progress from a filename."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from .inventory import canonical, fingerprint, contents, inventory, releases
from .transaction import Transaction, image, publish, safe, save, check, fsync

TITLES=('Establish the recovery point','Map historical releases','Select the named production contract',
        'Share verified coupe and capture inputs','Enforce production checks and ratchet',
        'Preserve proof and recoverable deliveries','Unify jobs and reference comparisons',
        'Consolidate guides and verify workflow')
TESTS=('migration recovery','CLI','release','video and voices','released evidence','parallel claims',
       'production and refusal cases','archive recovery','reference repeatability','guides','rollback')
BASE='archive/lock-in'


def active(root):
    result={}
    for name in ('corner/next','corner/episodes'):
        p=safe(root,name)
        result[name]=p.exists()
    p=safe(root,'corner/next/PROMPT.md')
    result['prompt']=image(p)
    return result


def refs(root,git):
    return dict(x.split() for x in git('for-each-ref','--format=%(refname) %(objectname)',root=root).splitlines())


def allowed(name):
    if name.startswith(('corner/films/','corner/benchmarks/','corner/episodes/','corner/next/',
                        'corner/car/','corner/kit/','corner/evidence/','tools/corner/metrics/')):
        return False
    if name.startswith('corner/library/') and not name.startswith('corner/library/vehicles/pink_coupe/v1/'):
        return False
    return (name.startswith(('tools/corner/','corner/','.agents/skills/')) or
            name in ('LOCK_IN_PLAN.md','tools/video_check.py','README.md','.gitignore'))


def describe(root,start,phases,rows,git,backup=None):
    trees={}
    images={}
    changes=[]
    blobs={}
    newdirs=set()
    seen=set()
    def remember(data):
        sha=hashlib.sha256(data).hexdigest()
        blobs[sha]=data
        return sha
    for n,files in sorted(phases.items()):
        paths={}
        for name,(data,mode) in sorted(files.items()):
            check(allowed(name),f'out of scope {name}')
            p=safe(root,name)
            if name not in images:
                old=image(p)
                if old:
                    check(name in rows or name=='LOCK_IN_PLAN.md',f'untracked collision {name}')
                    check(remember(p.read_bytes())==old['sha256'],f'changed {name}')
                parent=p.parent
                while not parent.exists():
                    newdirs.add(str(parent.relative_to(root)))
                    parent=parent.parent
                check(parent.is_dir(),f'blocked parent {parent}')
                images[name]=old
            old=images[name]
            uid,gid=(old['uid'],old['gid']) if old else start['owner']
            new=dict(sha256=remember(data),mode=mode,uid=uid,gid=gid)
            if name=='LOCK_IN_PLAN.md':
                check(old==new,'spec ownership, content or mode mismatch')
            if old==new and (name!='LOCK_IN_PLAN.md' or start['tracked']):
                continue
            check(not any(x.casefold()==name.casefold() and x!=name for x in seen),'path alias '+name)
            seen.add(name)
            paths[name]=dict(before=old,after=new)
            images[name]=new
        changes.append(dict(phase=n,title=TITLES[n-1],files=paths))
    previous=refs(root,git)
    fixed={'lockin-start':start['head'],**start['tags']}
    tags={**fixed,**{f'lockin-{n}':f'phase {n}' for n in phases},'style-1':'phase 7'}
    for name,expected in tags.items():
        value=previous.get('refs/tags/'+name)
        check(not value or value==expected,f'conflicting tag {name}')
    size=sum(len(b) for b in blobs.values())
    needed=size*5+256*1024**2
    check(shutil.disk_usage(root).free>needed,'insufficient migration space')
    check(shutil.disk_usage('/tmp').free>15*1024**3+needed,'insufficient rehearsal space')
    backup_info=None
    if backup:
        dest=Path(backup)
        check(dest.is_absolute() and dest.resolve()==dest and dest.is_dir()
              and dest.stat().st_dev!=root.stat().st_dev,'backup must be a separate local volume')
        required=sum(v['size'] for v in rows.values() if v['type']=='file')+4*1024**3
        check(shutil.disk_usage(dest).free>required,'insufficient backup space')
        backup_info=dict(folder=str(dest),required=required,device=dest.stat().st_dev,inode=dest.stat().st_ino)
    plan=dict(schema=1,start=start,changes=changes,previous=previous,tags=tags,backup=backup_info,
              paths=sorted(seen),directories=sorted(newdirs),required=needed,tests=TESTS,
              config=image(root/'.git/config'),active=active(root),inventory=fingerprint(rows))
    return plan,blobs


def audit_rows(root,rows,changed):
    for name,row in rows.items():
        if name in changed:
            continue
        actual=contents(root,name)
        # Directories grow when adding a versioned sibling and need not shrink
        # after rollback. Descendants and modes are inventoried independently.
        if any(row[k]!=v for k,v in actual.items()
               if not (k=='size' and row['type']=='directory' and name=='corner/library')):
            raise ValueError(f'protected drift {name}')
    for prefix in ('corner/films','corner/library','corner/benchmarks','archive/corner','archive/moves'):
        for path in (root/prefix).rglob('*'):
            name=path.relative_to(root).as_posix()
            check(name in rows or name in changed,f'unexpected {name}')


def archive_backup(root,plan,rows,git,env,run):
    import subprocess
    from .inventory import contents
    spec=plan['backup']
    if not spec:
        return
    parent=Path(spec['folder'])
    check(parent.resolve()==parent and parent.stat().st_dev==spec['device']
          and parent.stat().st_ino==spec['inode'],'backup destination changed')
    folder=safe(parent,run)
    folder.mkdir(mode=0o700)
    bundle=folder/'repository.bundle'
    git('bundle','create',str(bundle),'--all',root=root)
    git('bundle','verify',str(bundle),root=root)
    files=folder/'files'
    files.mkdir()
    for name,meta in sorted(rows.items()):
        path=safe(files,name)
        path.parent.mkdir(parents=True,exist_ok=True)
        if meta['type']=='directory':
            path.mkdir(exist_ok=True)
        elif meta['type']=='link':
            os.symlink(meta['target'],path)
        else:
            with (root/name).open('rb') as src,path.open('xb') as dst:
                shutil.copyfileobj(src,dst)
                dst.flush()
                os.fsync(dst.fileno())
            path.chmod(meta['mode'])
    sample='archive/corner/part18/candidate.srt'
    with tempfile.TemporaryDirectory(dir='/tmp') as d:
        p=Path(d)/'sample'
        shutil.copyfile(files/sample,p)
        check(image(p)['sha256']==rows[sample]['sha256'],'restore sample')
    save(folder,'inventory.json',rows)
    save(folder,'environment.json',dict(python=os.sys.version,install=['workspace venv','FFmpeg','Blender',
                         'GPU driver','voice models and engines']))
    save(folder,'preview.json',plan)
    save(folder,'bundle.json',image(bundle))
    verify_backup(root,folder,plan,rows,git)


def verify_backup(root,folder,plan,rows,git):
    check(json.loads(safe(folder,'preview.json').read_bytes())==json.loads(canonical(plan)),'backup preview')
    check(image(folder/'repository.bundle')==json.loads((folder/'bundle.json').read_bytes()),'changed bundle')
    git('bundle','verify',str(folder/'repository.bundle'),root=root)
    check(fingerprint(json.loads((folder/'inventory.json').read_bytes()))==plan['inventory'],'backup inventory')
    for name,meta in rows.items():
        copy=contents(folder/'files',name)
        for key in ('type','sha256','target'):
            check(copy.get(key)==meta.get(key),f'backup {name}')


def store_run(root,plan,rows,blobs,tests,proof=None):
    run=fingerprint(plan)
    parent=safe(root,BASE)
    parent.mkdir(parents=True,exist_ok=True)
    home=safe(parent,run)
    home.mkdir(mode=0o700)
    save(home,'preview.json',plan)
    save(home,'entries.json',rows)
    save(home,'tests.json',tests)
    for sha,data in blobs.items():
        check(hashlib.sha256(data).hexdigest()==sha,'object changed')
        publish(safe(home,'objects/'+sha),data,mode=0o400)
    if proof:
        for item in tests['results'].values():
            data=safe(proof,item['evidence']).read_bytes()
            check(hashlib.sha256(data).hexdigest()==item['sha256'],'rehearsal drift')
            publish(safe(home,item['evidence']),data,mode=0o400)
        for name,pair in plan['changes'][0]['files'].items():
            if name.startswith('tools/corner/'):
                publish(safe(home,'recovery/'+name),blobs[pair['after']['sha256']],mode=0o400)
    save(parent,'INCOMPLETE',dict(run=run))
    return home


def retrieve(root,run):
    check(re.fullmatch('[0-9a-f]{64}',run or ''),'use the full run digest')
    home=safe(root,BASE+'/'+run)
    plan=json.loads(safe(home,'preview.json').read_bytes())
    check(run==fingerprint(plan),'preview digest mismatch')
    rows=json.loads(safe(home,'entries.json').read_bytes())
    check(plan['inventory']==fingerprint(rows),'inventory changed')
    for phase in plan['changes']:
        for name,pair in phase['files'].items():
            check(allowed(name),'invalid path '+name)
            for meta in pair.values():
                if meta:
                    check(image(safe(home,'objects/'+meta['sha256']))['sha256']==meta['sha256'],
                          'changed recovery image '+name)
    return home,plan,rows


def close(home,verdict):
    marker=home.parent/'INCOMPLETE'
    check(json.loads(marker.read_bytes())==dict(run=home.name),'foreign migration')
    from .transaction import Log
    save(home,verdict,dict(run=home.name,tests=image(home/'final-tests.json'),
                            evidence=image(home/'tests.json'),tail=Log(home).tail()))
    marker.unlink()
    fsync(home.parent)


def play(root,home,plan,git,env,quiet,locks,reverse=None,crash=lambda op:None):
    start=plan['start']
    parent=start['head']
    phases=plan['changes']
    history=[]
    expected=plan['previous'].copy()
    expected_files={}
    initial=set()
    for phase in phases:
        for name,row in phase['files'].items():
            expected_files.setdefault(name,row['before'])
            if row['before'] and (name!='LOCK_IN_PLAN.md' or start['tracked']):
                initial.add(name)
    observed={}
    def guard():
        quiet(root,locks)
        check(json.loads(safe(home.parent,'INCOMPLETE').read_bytes())==dict(run=home.name),
              'incomplete marker changed')
        current_refs=refs(root,git)
        allowed_refs={k:{v} for k,v in plan['previous'].items()}
        allowed_images={name:[old] for name,old in expected_files.items()}
        for entry in journal:
            if entry['event']!='intent':
                continue
            key=entry['op'].split('/',1)[1]
            permitted=[entry['after']]
            if entry is journal[-1]:
                permitted.append(entry['before'])
            if key.startswith('refs/'):
                allowed_refs[key]=set(permitted)
            elif key in allowed_images:
                allowed_images[key]=permitted
        check(current_refs.keys()<=allowed_refs.keys(),'unrelated Git ref')
        for ref,values in allowed_refs.items():
            check(current_refs.get(ref) in values,'unexpected ref '+ref)
        for name,values in allowed_images.items():
            path=safe(root,name)
            if os.path.lexists(path):
                st=path.lstat()
                key=(st.st_ino,st.st_size,st.st_ctime_ns,st.st_mtime_ns,st.st_mode)
                if name not in observed or observed[name][0]!=key:
                    observed[name]=(key,image(path))
                actual=observed[name][1]
            else:
                actual=None
            check(actual in values,'affected file drift '+name)
        check(image(root/'.git/config')==plan['config'] and active(root)==plan['active'],'configuration or prompt changed')
        check(git('rev-parse','HEAD',root=root) in heads,'HEAD drift')
        check(t.index() in indexes,'index changed')
        for name in git('ls-files','--others','--exclude-standard',root=root).splitlines():
            check(name in expected_files or name=='corner/next/PROMPT.md','untracked '+name)
        dirty=git('diff','--name-only','--no-renames',root=root).splitlines()
        check(set(dirty)<=set(expected_files),'unrelated edit '+str(dirty[:4]))
    t=Transaction(root,home,env,guard,crash)
    journal=t.log.records
    # Reconstruct precisely the journal prefix, allowing a pending operation only its two images.
    heads={parent}
    indexes={t.tree_index(parent)}
    by_file={}
    for row in journal:
        if row['event']!='intent':
            continue
        _,key=row['op'].split('/',1)
        pending=row is journal[-1]
        values=[row['before'],row['after']] if pending else [row['after']]
        if key=='refs/heads/main':
            heads=set(values)
            indexes.add(t.tree_index(row['after']))
        elif key=='index' and not pending:
            indexes={t.tree_index(next(iter(heads)))}
        elif key in expected_files:
            by_file[key]=values
    guard()
    for name,old in expected_files.items():
        check(image(safe(root,name)) in by_file.get(name,[old]),f'unexpected work tree {name}')
    def tag(prefix,name,target,remove=False):
        ref='refs/tags/'+name
        if ref in plan['previous']:
            check(plan['previous'][ref]==target,'existing tag differs')
            return
        t.ref(prefix,ref,target if remove else None,None if remove else target)
        if remove:
            expected.pop(ref,None)
        else:
            expected[ref]=target
    tag('start','lockin-start',parent)
    for name,target in start['tags'].items():
        tag('start',name,target)
    for phase in phases:
        n=phase['phase']
        prefix='phase-'+str(n)
        new={k:v['after'] for k,v in phase['files'].items()}
        commit=t.prepare(prefix,parent,f"Lock in {n}: "+phase['title'],new,new)
        for name,meta in new.items():
            t.file(prefix,name,phase['files'][name]['before'],meta)
        if t.log.pos>=len(journal) or (t.log.pos<len(journal) and journal[t.log.pos]['op']==prefix+'/refs/heads/main'
                                      and t.log.pos==len(journal)-1):
            heads={parent,commit}
            indexes={t.tree_index(parent),t.tree_index(commit)}
        t.advance(prefix,parent,commit,new)
        if t.log.pos>=len(journal):
            heads={commit}
            indexes={t.tree_index(commit)}
        tag(prefix,f'lockin-{n}',commit)
        if n==7:
            tag(prefix,'style-1',commit)
        save(home,prefix+'.json',dict(parent=parent,commit=commit,files=phase['files']))
        history.append(commit)
        parent=commit
    if reverse:
        for phase,forward in zip(reversed(phases),reversed(history)):
            n=phase['phase']
            if n<reverse:
                break
            prefix='undo-'+str(n)
            old={k:v['before'] for k,v in phase['files'].items()}
            tracked={k for k,v in old.items() if v and (k!='LOCK_IN_PLAN.md' or start['tracked'])}
            commit=t.prepare(prefix,parent,f"Reverse lock-in phase {n}",old,tracked)
            for name,meta in old.items():
                t.file(prefix,name,phase['files'][name]['after'],meta)
            heads={parent,commit}
            indexes={t.tree_index(parent),t.tree_index(commit)}
            t.advance(prefix,parent,commit,old)
            heads={commit}
            indexes={t.tree_index(commit)}
            tag(prefix,f'lockin-{n}',forward,True)
            if n==7:
                tag(prefix,'style-1',forward,True)
            parent=commit
        if reverse==1:
            tag('undo','lockin-start',start['head'],True)
            for name in sorted(plan['directories'],reverse=True):
                p=safe(root,name)
                if p.exists():
                    p.rmdir()
    expected['refs/heads/main']=parent
    guard()
    check(t.log.pos==len(journal) and refs(root,git)==expected,'journal or ref mismatch')
    check(t.index()==t.tree_index(parent) and not t.git('diff','--name-only'),'inconsistent final tree')
    return history
