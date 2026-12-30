"""Read-only run verification and plain language reports."""
import json
from pathlib import Path
from .inventory import fingerprint
from .transaction import Log, image, safe, check, publish, Transaction
from .migration import audit_rows, refs, active, verify_backup, TESTS


def check_evidence(home,tests):
    check(tests['digest']==home.name and set(tests['results'])==set(TESTS),'missing tests')
    for case,entry in tests['results'].items():
        check(entry['passed'] is True and image(safe(home,entry['evidence']))['sha256']==entry['sha256'],
              'missing or changed test evidence '+case)
    def result(name):
        return json.loads(safe(home,tests['results'][name]['evidence']).read_bytes())
    phases=result('released evidence')['phases']
    check(set(phases)==set('012345678') and phases['2']['catalog']==18,'missing phase reports')
    for n in '0345678':
        for case,key in [('CLI','tools/corner'),('release','tools/corner/release'),('video and voices','.')]:
            suite=result(case)[n]
            check(suite==phases[n]['tests'][key] and suite['code']==suite['skipped']==0 and suite['count']>0,
                  f'incomplete {case} phase {n}')
        if n!='0':
            check(phases[n]['fork']=='passed','missing scratch fork evidence')
    check(result('rollback')['digest']==home.name and result('parallel claims')==[20,21]
          and len(result('reference repeatability')['shots'])==3 and result('archive recovery')['restore']['restored']
          and len(result('production and refusal cases')['cases'])>=16,'incomplete rehearsal')


def verify(root,home,plan,rows,git,env,through=9):
    start=plan['start']
    parent=start['head']
    expected=plan['previous'].copy()
    tags={'lockin-start':parent} if through>1 else {}
    tags.update(start['tags'])
    changed=set(plan['paths'])|set(plan['directories'])
    original={}
    final={}
    history=[]
    for phase in plan['changes']:
        n=phase['phase']
        prefix='phase-'+str(n)
        record=json.loads(safe(home,prefix+'.json').read_bytes())
        commit=record['commit']
        check(record['parent']==parent==git('rev-parse',commit+'^',root=root),prefix+' parent')
        check(record['files']==phase['files'],prefix+' manifest')
        names=git('diff-tree','-z','--name-only','--no-renames','--no-commit-id','-r',commit,root=root)
        check(set(names.strip('\0').split('\0'))==set(record['files']),prefix+' diff')
        for name,pair in record['files'].items():
            original.setdefault(name,pair['before'])
            blob=safe(home,'objects/'+pair['after']['sha256'])
            check(git('rev-parse',commit+':'+name,root=root)==git('hash-object',str(blob),root=root),
                  'commit blob '+name)
            if n<through:
                final[name]=pair['after']
        if n<through:
            tags[f'lockin-{n}']=commit
            if n==7:
                tags['style-1']=commit
        history.append(commit)
        parent=commit
    for name,meta in (original|final).items():
        check(image(safe(root,name))==meta,'work tree differs '+name)
    head=git('rev-parse','HEAD',root=root)
    tree=history[through-2] if through>1 else start['head']
    check(git('rev-parse',head+'^{tree}',root=root)==git('rev-parse',tree+'^{tree}',root=root),'final Git tree')
    if through==9:
        check(parent==head,'wrong HEAD')
    else:
        check(git('rev-parse',head+'~'+str(9-through),root=root)==parent,'rollback history')
    expected.update({'refs/tags/'+k:v for k,v in tags.items()})
    expected['refs/heads/main']=head
    check(refs(root,git)==expected,'Git refs changed')
    check(active(root)==plan['active'] and not git('diff','--name-only',root=root)
          and not git('diff','--cached','--name-only',root=root),'workspace or prompt changed')
    journal=Log(home)
    check(len(journal.records)>0 and len(journal.records)%2==0,'incomplete journal')
    for a,b in zip(journal.records[::2],journal.records[1::2]):
        check(a['event']=='intent' and b['event']=='done' and a['op']==b['op'],'incomplete operation')
    tests=json.loads(safe(home,'tests.json').read_bytes())
    check_evidence(home,tests)
    exercised=json.loads(safe(home,tests['results']['rollback']['evidence']).read_bytes())
    check(history==exercised['phase_commits'],'commits differ from rehearsal')
    if (home/'COMPLETE').exists():
        receipt=json.loads(safe(home,'COMPLETE').read_bytes())
        if (home/'REVERSED').exists():
            receipt=json.loads(safe(home,'REVERSED').read_bytes())
        if through==9 or (home/'REVERSED').exists():
            check(receipt['tail']==journal.tail() and receipt['evidence']==image(home/'tests.json'),
                  'journal or test receipts changed')
        final=safe(home,'final-tests.json')
        check(receipt['run']==home.name and receipt['tests']==image(final),'changed final results')
        data=json.loads(final.read_bytes())
        check(data['run']==home.name and data['head']==history[-1] and data['restore']['restored']
              and len(data['reference']['shots'])==3 and image(safe(home,'comparison.png'))['sha256']==data['sheet'],
              'missing final restore or reference evidence')
        check(len(data['tests'])==3 and all(r['count']>0 and not r['code'] and not r['skipped']
              for r in data['tests'].values()) and data['production']['cases'] and data['guides']
              and data['slots']==[20,21] and len(data['readers'])==18,'incomplete final verification')
    if plan['backup']:
        verify_backup(root,Path(plan['backup']['folder'])/home.name,plan,rows,git)
    audit_rows(root,rows,changed)
    return dict(head=head,commits=history,tags=tags,through=through,journal=journal.tail())


def report(home,plan,verdict,tests,detail):
    lines=['# The Corner migration','',verdict,'',f'Run {home.name}',f"Starting HEAD {plan['start']['head']}",
           '',('Independent backup verified at '+plan['backup']['folder'] if plan['backup'] else
           '**No independent backup.** Local recovery files cannot recover a lost disk.'),'',
           'The released films and historical archive stay in place. No approval or new production was requested.',
           'Part 17 has three stale coupe validation entries. The ZIP references and Part 16 delivery index '
           'are unresolved. See the history catalog for per-film evidence.','',
           '## Phases','']
    for phase in plan['changes']:
        n=phase['phase']
        record=home/f'phase-{n}.json'
        commit=json.loads(record.read_bytes())['commit'] if record.is_file() else 'unverified'
        lines.append(f"{n}. {phase['title']} • {commit} • lockin-{n}")
    lines+=['','The original revision is lockin-start. Part 17 and Part 18 have release tags '
            'part17 and part18. The approved Part 18 look uses style-1. See the verified refs below '
            'for the tags present at this stopping point.']
    if (home/'final-tests.json').is_file():
        completed=json.loads((home/'final-tests.json').read_bytes())
        lines+=['','## Final checks','']
        for key,suite in completed['tests'].items():
            lines.append(f"* {key} ran {suite['count']} tests with {suite['skipped']} skipped.")
        lines+=['','The restore checked '+str(completed['restore']['files'])+' inputs. '
                'See [comparison](comparison.png) and [final measurements](final-tests.json).']
    lines+=['','## Verification','', '~~~json',json.dumps(detail,indent=2,sort_keys=True),'~~~',
            '','## Tests','', '~~~json',json.dumps(tests,sort_keys=True,indent=2),'~~~','',
            '## Recovery','',f'Run the saved driver from the workspace with Python -B and --verify {home.name}.',
            f'After interruption use --resume {home.name}. For a reversal preview use --undo {home.name} --through 1.',
            'Only the digest of that reversal authorizes the inverse commits.']
    p=home/'REPORT.md'
    publish(p,('\n'.join(lines)+'\n').encode(),image(p))
