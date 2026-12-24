"""Commit the approved release, then retire the working directory."""

import os
import json
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

from cornerctl.errors import RefusedError
from cornerctl.repository import git_command
from cornerctl.ratchet import release_record, validate
from cornerctl.util import owned

from .errors import GuardError
from .paths import exclusive_link


def git(project, *args, env=None):
    if any(k in os.environ for k in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")):
        raise GuardError("use the normal workspace checkout")
    result = subprocess.run(git_command(project.root,*args), cwd=project.root, env=env,
                            text=True, capture_output=True)
    if result.returncode:
        raise GuardError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def settled(project, names, approved):
    """Refuse files that differ from the commit, and say which step settles each kind."""
    def listed(group):
        return ", ".join(group[:3]) + (f" and {len(group) - 3} more" if len(group) > 3 else "")

    names = sorted(set(names))
    if not names:
        return
    if approved:
        raise GuardError(f"changed since the approval: {listed(names)}. Stop and report it, "
                         "the approval covers only the sources of the approved movie")
    own = [name for name in names if name.startswith(project.part_rel + "/")]
    shared = [name for name in names if name not in own]
    steps = [f"shared files have uncommitted changes: {listed(shared)}. Somebody may still be working on them. "
             "Do not commit or revert them unless they are yours, wait or tell the owner"] if shared else []
    if own:
        steps.append(f"run corner prepare {project.n}, which commits {listed(own)}")
    raise GuardError(". ".join(steps))


def revision(project, approved=None):
    head = git(project, "rev-parse", "--verify", "HEAD")
    sources = ["engine", "kit", project.part_rel, "library", f":!{project.part_rel}/EPISODE.md"]
    required = [f"{project.part_rel}/{name}" for name in
                ("candidate.srt", "contract.toml", "direction.json", "prepared.json", "SCRIPT.md")]
    known = git(project, "ls-files", "--", *required).splitlines()
    settled(project, [
        *git(project, "diff", "--relative", "--name-only", approved or head, "--", *sources).splitlines(),
        *git(project, "ls-files", "--others", "--exclude-standard", "--", *sources).splitlines(),
        *git(project, "diff", "--relative", "--cached", "--name-only", "--", project.part_rel).splitlines(),
        *(name for name in required if name not in known)], approved)
    if approved:
        git(project,'merge-base','--is-ancestor',approved,head)
    from cornerctl.inputs import tooling
    from cornerctl.contracts import local, read, sha
    base=project.root.parent
    if git(project,'rev-parse','--show-toplevel')!=str(base):
        raise GuardError('source checkout must include shared tooling')
    receipt=json.loads(read(project.layout.next/'direction.json'))
    if receipt['tooling']!=tooling():
        raise GuardError("Corner's own tools changed since the approval, stop and report it" if approved else
                         f"Corner's own tools changed since the last preparation, run corner prepare {project.n}")
    files={'tools/'+name:value for name,value in receipt['tooling'].items()}
    files.update({project.root.name+'/'+name:entry['sha256'] for name,entry in receipt['recovery'].items()
                  if entry['storage']=='git'})
    source=approved or head
    tracked = set(git(project, '-C', str(base), 'ls-tree', '-rz', '--name-only', source, '--', *files).split('\0'))
    settled(project, [name.removeprefix(project.root.name+'/') for name in (
        *(name for name in files if name not in tracked),
        *git(project, '-C', str(base), 'diff', '--name-only', source, '--', *files).splitlines(),
        *(name for name,wanted in files.items() if sha(read(local(base,name))) != wanted))], approved)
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
        for target in created:
            owned(target, layout.films)
        boundary(project, 'published', record)
        try:
            validate(record, n, targets[0], names[0])
        except RefusedError as exc:
            raise GuardError(str(exc)) from exc
        base = project.root.parent
        with tempfile.TemporaryDirectory(dir=layout.archive) as temp:
            paths = [str(p.relative_to(base)) for p in targets]
            for src, name in zip(targets, paths):
                dst = Path(temp, name)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            gitdir = git(project, "rev-parse", "--absolute-git-dir")
            git(project, "add", "-fN", "--", *names)
            git(project, "-C", temp, "--git-dir=" + gitdir, "--work-tree=" + temp,
                "commit", "--only", "-qm", f"Release The Corner Part {n}", "--",
                str(layout.next.relative_to(base)), *paths)
    except Exception:
        if not git(project, 'diff', '--cached', '--name-only', 'HEAD', '--', *names):
            git(project, 'reset', '-q', 'HEAD', '--', *names)
        for target in created:
            target.unlink()
        raise
    boundary(project,'commit',record)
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
    from cornerctl.config import load_config
    from cornerctl.contracts import lock, local
    cfg = load_config(project.root)
    script = local(project.root, cfg['project']['repo_map'])
    if script.is_file():
        with lock(cfg['limits']['lock_dir'], 'new'):
            try:
                subprocess.run([sys.executable, "-B", script.name], cwd=script.parent, check=True,
                               timeout=120, capture_output=True, text=True)
            except (subprocess.SubprocessError, OSError) as exc:
                message = getattr(exc, 'stderr', '') or str(exc)
                raise GuardError(f"map refresh failed, resume with the same SHA: {message}") from exc
    boundary(project,'verified',record)


def resume(project,sha):
    from cornerctl import durable
    layout=project.layout
    n=project.n
    journal=project.root.parent/f'archive/corner-releases/part{n}.jsonl'
    entry=json.loads(journal.read_text().splitlines()[-1])
    names=[project.rel(p) for p in (layout.film(n),layout.record(n),layout.released_card(n))]
    if entry['sha'] != sha:
        raise GuardError('release SHA mismatch')
    if entry['step'] in ('prepared', 'published') and not git(project, 'ls-tree', 'HEAD', '--', *names):
        from .state import State
        record = release_record(layout, n, State(project, write=False).get('verify'))
        from cornerctl.contracts import identity
        record.update(schema=2, contract=identity(n), manifest_sha256=entry['manifest'])
        durable.verify(layout, n, record, layout.next, pre=True)
        if record['approval']['approved_sha256'] != sha:
            raise GuardError('wrong approval for interrupted release')
        for src, dst in ((layout.candidate, layout.film(n)), (layout.card, layout.released_card(n))):
            if dst.exists() and (dst.is_symlink() or not src.samefile(dst)):
                raise GuardError('conflicting delivery file')
        if git(project, 'diff', '--cached', '--name-only', 'HEAD', '--', *names):
            raise GuardError('conflicting delivery index')
        git(project, 'reset', '-q', 'HEAD', '--', *names)
        if layout.record(n).exists():
            if layout.record(n).is_symlink() or json.loads(layout.record(n).read_bytes()) != record:
                raise GuardError('conflicting delivery record')
            layout.record(n).unlink()
        layout.released_card(n).unlink(missing_ok=True)
        layout.film(n).unlink()
        return False
    record=json.loads(layout.record(n).read_bytes())
    if (entry['sha']!=sha or entry['manifest']!=record['manifest_sha256']
            or record['approval']['approved_sha256']!=sha):
        raise GuardError('not a matching interrupted release')
    validate(record,n,layout.film(n),project.rel(layout.film(n)))
    commit=git(project,'log','-1','--format=%H','--diff-filter=A','--',names[0])
    if not commit or git(project,'ls-tree','HEAD','--',project.part_rel):
        raise GuardError('incomplete or changed release commit')
    for name in names:
        if (git(project,'rev-parse',commit+':./'+name)!=git(project,'hash-object','--',name)
                or git(project,'diff','--name-only',commit,'HEAD','--',name)):
            raise GuardError('changed release file '+name)
    destination=layout.archived(n)
    if destination.exists():
        if layout.next.exists():
            raise GuardError('ambiguous release')
        if entry['step']=='verified':
            durable.verify(layout,n,record)
            if git(project,'rev-parse',f'refs/tags/part{n}') != commit:
                raise GuardError('changed release tag')
        else:
            finish(project,record)
        return True
    if entry['step']=='verified':
        raise GuardError('missing archive')
    durable.verify(layout,n,record,layout.next)
    scope=[project.part_rel,*names]
    if git(project,'diff','--cached','--name-only','HEAD','--',*scope):
        if git(project,'diff','--cached','--name-only',commit+'^','--',*scope):
            raise GuardError('conflicting release index')
        git(project,'restore','--staged','--source=HEAD','--',*scope)
    for old,new in ((layout.candidate,layout.film(n)),(layout.card,layout.released_card(n))):
        if old.exists():
            if not old.samefile(new):
                raise GuardError('delivery alias changed')
            old.unlink()
    archive(project,destination)
    return True
