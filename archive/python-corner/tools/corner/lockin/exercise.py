"""Execute the complete publication journal twice in a clean private repository."""
import json
import os
from pathlib import Path
import shutil
import tempfile
from .migration import describe, store_run, play, refs, retrieve
from .transaction import image, safe, check
from .inventory import fingerprint


def exercise(root,env,git,quiet,plan,rows,blobs):
    with tempfile.TemporaryDirectory(dir='/tmp',prefix='lockin-recovery-') as tmp:
        folder=Path(tmp)
        copy=folder/'repo'
        locks=folder/'locks'
        locks.mkdir()
        copy.mkdir()
        for k in ('objects','refs'):
            src=root/'.git'/k
            check(not any(p.is_symlink() for p in src.rglob('*')),'linked git source')
            shutil.copytree(src,copy/'.git'/k)
        for k in ('index','HEAD','config','packed-refs'):
            src=root/'.git'/k
            s=src.stat()
            shutil.copy2(src,copy/'.git')
            os.chown(copy/'.git'/k,s.st_uid,s.st_gid)
        check(not (copy/'.git/objects/info/alternates').exists(),'shared repository')
        for name in set(git('ls-files','-z',root=root).strip('\0').split('\0'))|{'LOCK_IN_PLAN.md'}:
            p=safe(copy,name)
            src=safe(root,name)
            p.parent.mkdir(exist_ok=True,parents=True)
            shutil.copy2(src,p)
            s=src.stat()
            os.chown(p,s.st_uid,s.st_gid)
        for name in ('corner/next','corner/episodes'):
            if plan['active'][name]:
                (copy/name).mkdir(exist_ok=True,parents=True)
        if plan['active']['prompt']:
            name='corner/next/PROMPT.md'
            shutil.copy2(root/name,copy/name)
            s=(root/name).stat()
            os.chown(copy/name,s.st_uid,s.st_gid)
        check(not git('diff','--name-only',root=copy),'dirty disposable repository')
        home=store_run(copy,plan,rows,blobs,dict(purpose='recovery rehearsal'))
        print('Testing publication and reversal in',tmp,flush=True)
        class Interrupt(Exception):
            pass
        def run(at=None,reverse=None):
            def interrupt(op):
                if op==at:
                    raise Interrupt
            try:
                result=play(copy,home,plan,git,env,quiet,locks,reverse,interrupt)
            except Interrupt:
                print('Recovered boundary',at,flush=True)
                return
            check(at is None,'interruption was not exercised '+str(at))
            return result
        for op in ('phase-1/tools/corner/lock_in.py','phase-2/refs/heads/main',
                   'phase-3/index','phase-6/refs/tags/lockin-6'):
            run(op)
        history=run()
        check(history==run(),'repeated publication')
        for phase,commit in zip(plan['changes'],history):
            for name,pair in phase['files'].items():
                sha=pair['after']['sha256']
                check(git('rev-parse',commit+':'+name,root=copy)==
                      git('hash-object',str(home/'objects'/sha),root=copy),'wrong staged bytes '+name)
        check(retrieve(copy,home.name)[2]==rows,'recovery data')
        run('undo-8/refs/heads/main',1)
        run('undo-7/index',1)
        run(reverse=1)
        end=git('rev-parse','HEAD',root=copy)
        run(reverse=1)
        check(end==git('rev-parse','HEAD',root=copy) and
              git('rev-parse','HEAD^{tree}',root=copy)==plan['start']['tree'],'reversal tree')
        seen=set()
        for phase in plan['changes']:
            for name,pair in phase['files'].items():
                if name not in seen:
                    check(image(copy/name)==pair['before'],'failed inverse '+name)
                    seen.add(name)
        return dict(digest=fingerprint(plan),phase_commits=history,undo=end,paths=len(seen))
