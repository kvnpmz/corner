"""Commit the approved release, then retire the working directory."""

import os
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from cornerctl.errors import RefusedError
from cornerctl.repository import git_command
from cornerctl.ratchet import release_record, validate

from .errors import GuardError
from .paths import exclusive_link


def git(project, *args, env=None):
    result = subprocess.run(git_command(project.root,*args), cwd=project.root, env=env,
                            text=True, capture_output=True)
    if result.returncode:
        raise GuardError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def revision(project, approved=None):
    head = git(project, "rev-parse", "--verify", "HEAD")
    sources = ["engine", "kit", project.part_rel, "library", f":!{project.part_rel}/EPISODE.md"]
    if (git(project, "diff", "--name-only", approved or head, "--", *sources)
            or git(project, "ls-files", "--others", "--exclude-standard", "--", *sources)
            or git(project, "diff", "--cached", "--name-only", "--", project.part_rel)
            or not git(project, "ls-files", "--", project.part_rel)):
        raise GuardError("commit the episode sources before release")
    if approved:
        git(project,'merge-base','--is-ancestor',approved,head)
    for name in ('candidate.srt','contract.toml','direction.json','prepared.json','SCRIPT.md'):
        git(project,'ls-files','--error-unmatch','--',project.part_rel+'/'+name)
    from cornerctl.inputs import tooling
    from cornerctl.contracts import local, read, sha
    base=project.root.parent
    if git(project,'rev-parse','--show-toplevel')!=str(base):
        raise GuardError('source checkout must include shared tooling')
    receipt=json.loads(read(project.layout.next/'direction.json'))
    if receipt['tooling']!=tooling():
        raise GuardError('changed tools since prep')
    files={'tools/'+name:value for name,value in receipt['tooling'].items()}
    files.update({project.root.name+'/'+name:entry['sha256'] for name,entry in receipt['recovery'].items()
                  if entry['storage']=='git'})
    source=approved or head
    for name,wanted in files.items():
        path=local(base,name)
        if (sha(read(path))!=wanted or git(project,'rev-parse',source+':'+name)!=
                git(project,'hash-object','--',str(path))):
            raise GuardError('uncommitted production input '+name)
    return approved or head


def ship(project, verified):
    layout, n = project.layout, project.n
    try:
        record = release_record(layout, n, verified)
    except RefusedError as exc:
        raise GuardError(str(exc)) from exc
    revision(project, record["approval"]["commit"])
    targets = layout.film(n), layout.released_card(n), layout.record(n)
    names = [project.rel(path) for path in targets]
    if any(project.local(name).exists() for name in names) or git(project, "ls-files", "--", *names):
        raise GuardError("refusing to overwrite a released file")
    destination = layout.archived(n)
    if destination.resolve() != destination or destination.exists() or destination.is_symlink():
        raise GuardError(f"refusing an existing or linked archive at {destination}")
    for path in (layout.work, layout.versions, layout.checks):
        project.local(project.rel(path))
    layout.archive.mkdir(parents=True, exist_ok=True)
    layout.films.mkdir(exist_ok=True)
    if layout.archive.stat().st_dev != layout.next.stat().st_dev:
        raise GuardError("episode and archive must be on the same filesystem")
    from cornerctl import durable
    durable.prepare(layout,n,record)
    boundary(project,'prepared',record)
    created = []
    try:
        for src, target in zip((layout.candidate, layout.card), targets):
            exclusive_link(src, target)
            created.append(target)
        created.append(project.write_json_new(names[2], record, mode=0o644))
        with tempfile.TemporaryDirectory() as temp:
            env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp) / "index"))
            git(project, "read-tree", "HEAD", env=env)
            git(project, "rm", "-qr", "--cached", "--", project.part_rel, env=env)
            git(project, "add", "-f", "--", *names, env=env)
            try:
                validate(record, n, targets[0], names[0])
            except RefusedError as exc:
                raise GuardError(str(exc)) from exc
            git(project, "commit", "-qm", f"Release The Corner Part {n}", env=env)
    except Exception:
        for target in created:
            target.unlink()
        raise
    boundary(project,'commit',record)
    git(project,'restore','--staged','--source=HEAD','--',project.part_rel,*names)
    layout.candidate.unlink()
    layout.card.unlink()
    return destination


def archive(project, destination):
    layout = project.layout
    from cornerctl import durable
    record=json.loads(layout.record(project.n).read_bytes())
    manifest=durable.verify(layout,project.n,record,layout.next)
    boundary(project,'cleanup',record)
    for f in manifest['discarded']:
        path=project.output(project.part_rel+'/'+f['path'])
        if path.exists():
            if durable.entry(path,'discarded',f['path'])!=f:
                raise GuardError('changed work file '+f['path'])
            path.unlink()
    for d in sorted(layout.work.rglob('*'),reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    if layout.work.is_dir() and not any(layout.work.iterdir()):
        layout.work.rmdir()
    boundary(project,'rename',record)
    if destination.exists() or destination.is_symlink():
        raise GuardError('refusing existing archive')
    layout.next.rename(destination)
    finish(project,record)


def boundary(project,step,record):
    base=project.root.parent/'archive/corner-releases'
    if base.resolve()!=base:
        raise GuardError('linked journal')
    base.mkdir(exist_ok=True,parents=True)
    path=base/f'part{project.n}.jsonl'
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_APPEND|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'a') as f:
        f.write(json.dumps(dict(step=step,sha=record['verified']['master_sha256'],
                               manifest=record['manifest_sha256'],head=git(project,'rev-parse','HEAD')))+'\n')
        f.flush()
        os.fsync(f.fileno())


def finish(project,record):
    from cornerctl import durable
    layout=project.layout
    n=project.n
    durable.verify(layout,n,record)
    commit=git(project,'log','-1','--format=%H','--diff-filter=A','--',project.rel(layout.film(n)))
    ref=f'refs/tags/part{n}'
    prior=git(project,'for-each-ref','--format=%(objectname)',ref)
    if not commit or prior and prior!=commit:
        raise GuardError('conflicting release tag or missing release commit')
    if not prior:
        boundary(project,'tag',record)
        git(project,'update-ref',ref,commit,'0'*40)
    boundary(project,'verified',record)


def resume(project,sha):
    from cornerctl import durable
    layout=project.layout
    n=project.n
    record=json.loads(layout.record(n).read_bytes())
    journal=project.root.parent/f'archive/corner-releases/part{n}.jsonl'
    entry=json.loads(journal.read_text().splitlines()[-1])
    if (entry['sha']!=sha or entry['manifest']!=record['manifest_sha256']
            or entry['step']=='verified' or record['approval']['approved_sha256']!=sha):
        raise GuardError('not a matching interrupted release')
    validate(record,n,layout.film(n),project.rel(layout.film(n)))
    destination=layout.archived(n)
    if destination.exists():
        if layout.next.exists():
            raise GuardError('ambiguous release')
        finish(project,record)
        return
    durable.verify(layout,n,record,layout.next)
    names=[project.rel(p) for p in (layout.film(n),layout.record(n),layout.released_card(n))]
    commit=git(project,'log','-1','--format=%H','--diff-filter=A','--',names[0])
    if not commit or commit!=git(project,'rev-parse','HEAD') or git(project,'ls-tree','HEAD','--',project.part_rel):
        raise GuardError('incomplete or changed release commit')
    for name in names:
        if git(project,'rev-parse','HEAD:./'+name)!=git(project,'hash-object','--',name):
            raise GuardError('changed release file '+name)
    scope=[project.part_rel,*names]
    if git(project,'diff','--cached','--name-only','HEAD','--',*scope):
        if git(project,'diff','--cached','--name-only','HEAD^','--',*scope):
            raise GuardError('conflicting release index')
        git(project,'restore','--staged','--source=HEAD','--',*scope)
    for old,new in ((layout.candidate,layout.film(n)),(layout.card,layout.released_card(n))):
        if old.exists():
            if not old.samefile(new):
                raise GuardError('delivery alias changed')
            old.unlink()
    archive(project,destination)
