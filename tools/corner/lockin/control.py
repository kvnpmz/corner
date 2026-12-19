"""Mode parsing and publication gates. Only witnessed rehearsal results can be used."""
import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import sys
import tempfile
from . import audit, migration
from .inventory import inventory, releases, fingerprint
from .transaction import check, safe, save, image, Log, publish


def args():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    for name in ('resume','undo','verify','rehearse'):
        group.add_argument('--'+name,metavar='DIGEST')
    parser.add_argument('--through',type=int,choices=range(1,9))
    parser.add_argument('--apply',metavar='DIGEST')
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--backup-dir')
    parser.add_argument('--json',action='store_true')
    options=parser.parse_args()
    check(bool(options.undo)==bool(options.through),'undo needs --through K')
    check(not (options.apply and (options.dry_run or options.verify or options.resume or options.rehearse)),
          'choose one operation')
    check(not (options.dry_run and (options.verify or options.resume or options.rehearse)),'invalid dry-run')
    return options


@contextlib.contextmanager
def locked(d):
    check(d.LOCKS.resolve()==d.LOCKS,'linked lock folder')
    # /dev/shm is empty after restart. Only a validated apply/resume may create locks.
    d.LOCKS.mkdir(mode=0o700,exist_ok=True)
    fd=os.open(d.LOCKS,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
    try:
        fcntl.flock(fd,fcntl.LOCK_NB|fcntl.LOCK_EX)
        with d.available(create=True):
            check(os.path.samestat(os.fstat(fd),d.LOCKS.lstat()),'lock folder changed')
            yield
    finally:
        os.close(fd)


def preview(d,backup,held=False):
    initial=d.start(held)
    rows,roots=inventory(d.ROOT,d.git,d.ENV,d.START)
    stage=Path(d.__file__).resolve().parents[2]/'changes'
    initial.update(tags=releases(d.ROOT,d.git,rows),roots=roots)
    phases=d.propose(rows,initial,stage)
    check(list(phases)==list(range(1,9)) and all(phases.values()),'incomplete phase package')
    plan,blobs=migration.describe(d.ROOT,initial,phases,rows,d.git,backup)
    with tempfile.TemporaryDirectory(prefix='lockin-preview-',dir='/tmp') as td:
        root,env=d.private(Path(td))
        probes=d.inspect(root,env)
        check('ratchet' in probes and 'release 18 --preflight' in probes,'missing evidence')
    check(d.start(held)=={k:v for k,v in initial.items() if k not in ('tags','roots')},'startup changed')
    return plan,rows,blobs


def evidence(d,plan):
    key=fingerprint(plan)
    if not (proof_dir(d)/key/'acceptance.json').exists():
        return None
    folder=safe(proof_dir(d),key)
    result=d.load(safe(folder,'acceptance.json'))
    check(result['digest']==key and set(result['results'])==set(migration.TESTS),'wrong test plan')
    for case,entry in result['results'].items():
        check(entry['passed'] is True and entry['evidence'] and
              d.digest(safe(folder,entry['evidence']))==entry['sha256'],f'missing evidence {case}')
    audit.check_evidence(folder,result)
    return result


def proof_dir(d):
    return Path(d.__file__).resolve().parents[2]/'rehearsal'


def describe(plan,tests):
    return dict(mode='preview',digest=fingerprint(plan),head=plan['start']['head'],tree=plan['start']['tree'],
        roots=plan['start']['roots'],backup=plan['backup'] or 'no independent backup',refs=plan['tags'],
        required_bytes=plan['required'],tests=plan['tests'],phases=plan['changes'],
        blockers=[] if tests else ['Full acceptance matrix has not passed for these exact bytes'])


def verify_driver(d,plan):
    root=Path(d.__file__).resolve().parents[2]
    for name,pair in plan['changes'][0]['files'].items():
        if name.startswith('tools/corner/lockin/') or name=='tools/corner/lock_in.py':
            check(image(safe(root,name))['sha256']==pair['after']['sha256'],'driver drift '+name)


def execute(d):
    options=args()
    root=d.ROOT
    check(Path.cwd()==root and Path(sys.executable).samefile(d.PY) and __debug__ and sys.dont_write_bytecode,
          'use workspace Python -B in /workspace')
    base=safe(root,migration.BASE)
    pending=safe(base,'INCOMPLETE') if base.is_dir() else None
    busy=pending and pending.exists()
    run=options.resume or options.verify or options.undo
    if not run and busy:
        raise ValueError('incomplete migration, use --resume '+d.load(pending)['run'])
    if not run and base.exists():
        homes=[p.name for p in base.iterdir() if p.is_dir() and (p/'COMPLETE').exists()]
        if homes:
            check(len(homes)==1,'ambiguous prior run')
            run=homes[0]
    if run:
        home,plan,rows=migration.retrieve(root,run)
        verify_driver(d,plan)
        reversed_to=d.load(home/'undo.json')['through'] if (home/'undo.json').exists() else None
        finished=(home/('REVERSED' if reversed_to else 'COMPLETE')).exists()
        if options.verify or (finished and not busy and (not options.undo or reversed_to)):
            checked=audit.verify(root,home,plan,rows,d.git,d.ENV,reversed_to or 9)
            check(finished and not busy and safe(home,'REPORT.md').is_file(),'incomplete run or missing report')
            return dict(mode='verified reversal' if reversed_to else 'verified completion',
                        digest=run,report=str(home/'REPORT.md'),changes=[],verified=checked,blockers=[])
        if options.undo:
            check(finished and not busy and not reversed_to,'use resume for an incomplete run')
            facts=audit.verify(root,home,plan,rows,d.git,d.ENV)
            undo=dict(run=run,through=options.through,checked=facts,
                      phases=list(range(8,options.through-1,-1)))
            if not options.apply:
                return dict(mode='reversal preview',digest=fingerprint(undo),blockers=[],**undo)
            check(options.apply==fingerprint(undo),'wrong reversal digest')
            reversed_to=options.through
        else:
            check(options.resume and busy and d.load(pending)==dict(run=run),'not the incomplete run')
        with locked(d):
            d.quiet()
            if options.undo:
                check(facts==audit.verify(root,home,plan,rows,d.git,d.ENV),'reversal drift')
                save(base,'INCOMPLETE',dict(run=run))
                save(home,'undo.json',undo)
            tests=d.load(safe(home,'tests.json'))
            migration.audit_rows(root,rows,set(plan['paths'])|set(plan['directories']))
            return finish(d,home,plan,rows,tests,reversed_to)
    plan,rows,blobs=preview(d,options.backup_dir)
    key=fingerprint(plan)
    if options.rehearse:
        check(key==options.rehearse,'rehearsal digest mismatch')
        if evidence(d,plan):
            return describe(plan,evidence(d,plan))
        from .acceptance import run_all
        return run_all(d,plan,rows,blobs,proof_dir(d))
    if options.apply:
        check(key==options.apply,'preview digest mismatch')
    results=evidence(d,plan)
    if not options.apply or not results:
        return describe(plan,results)
    with locked(d):
        plan,rows,blobs=preview(d,options.backup_dir,True)
        verify_driver(d,plan)
        check(fingerprint(plan)==key and evidence(d,plan)==results,'changed since rehearsal')
        migration.archive_backup(root,plan,rows,d.git,d.ENV,key)
        home=migration.store_run(root,plan,rows,blobs,results,proof_dir(d)/key)
        return finish(d,home,plan,rows,results,None)


def finish(d,home,plan,rows,tests,reverse):
    try:
        audit.check_evidence(home,tests)
        migration.play(d.ROOT,home,plan,d.git,d.ENV,d.quiet,d.LOCKS,reverse)
        verified=audit.verify(d.ROOT,home,plan,rows,d.git,d.ENV,reverse or 9)
        if not reverse:
            from .acceptance import final
            if not (home/'COMPLETE').exists():
                final(d,home,plan)
            d.quiet()
            verified=audit.verify(d.ROOT,home,plan,rows,d.git,d.ENV)
            verified['final_tests']=d.load(home/'final-tests.json')['tests']
        verdict='REVERSED' if reverse else 'COMPLETE'
        audit.report(home,plan,verdict,tests,verified)
        migration.close(home,verdict)
        return dict(mode=verdict,run=home.name,verified=verified,report=str(home/'REPORT.md'),blockers=[])
    except Exception as exc:
        audit.report(home,plan,'INCOMPLETE',tests,dict(error=str(exc)))
        raise


def main(d):
    try:
        result=execute(d)
    except Exception as exc:
        result={'blockers':[type(exc).__name__+': '+str(exc)]}
    print(json.dumps(result,sort_keys=True,indent=None if '--json' in sys.argv else 2))
    return int(bool(result['blockers']))
