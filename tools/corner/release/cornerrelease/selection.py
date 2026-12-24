"""Publish the movie locally, commit its card and checks, then archive the episode."""

import itertools
import os
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from cornerctl.errors import RefusedError
from cornerctl.repository import git_command
from cornerctl.ratchet import release_record, validate
from cornerctl.util import human_bytes, owned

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


def listed(group):
    return ", ".join(group[:3]) + (f" and {len(group) - 3} more" if len(group) > 3 else "")


def settled(project, names, approved):
    """Refuse files that differ from the commit, and say which step settles each kind."""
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

    def short(names):
        return sorted({name.removeprefix(project.root.name+'/') for name in names})
    settled(project, short([*(name for name in files if name not in tracked),
                            *git(project, '-C', str(base), 'diff', '--name-only', source, '--', *files).splitlines()]), approved)
    newer = short(name for name,wanted in files.items() if sha(read(local(base,name))) != wanted)
    if newer and not approved:
        raise GuardError(f"{listed(newer)} changed since the last preparation, run corner prepare {project.n}")
    settled(project, newer, approved)
    return approved or head


def ship(project, verified):
    layout, n = project.layout, project.n
    try:
        record = release_record(layout, n, verified)
    except RefusedError as exc:
        raise GuardError(str(exc)) from exc
    revision(project, record["approval"]["commit"])
    metadata = layout.released_card(n), layout.record(n)
    targets = layout.film(n), *metadata
    names = [project.rel(path) for path in targets]
    tracked = [project.rel(path) for path in metadata]
    if any(project.local(name).exists() for name in names) or git(project, "ls-files", "--", *names):
        raise GuardError("refusing to overwrite a released file")
    destination = layout.archived(n)
    if destination.resolve() != destination or destination.exists() or destination.is_symlink():
        raise GuardError(f"refusing an existing or linked archive at {destination}")
    for path in (layout.work, layout.versions, layout.checks):
        project.local(project.rel(path))
    from cornerctl import durable
    trouble = durable.homes(layout)
    if trouble:
        raise GuardError(trouble)
    layout.archive.mkdir(parents=True, exist_ok=True)
    layout.films.mkdir(exist_ok=True)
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
            paths = [str(p.relative_to(base)) for p in metadata]
            for src, name in zip(metadata, paths):
                dst = Path(temp, name)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            gitdir = git(project, "rev-parse", "--absolute-git-dir")
            git(project, "add", "-N", "--", *tracked)
            git(project, "-C", temp, "--git-dir=" + gitdir, "--work-tree=" + temp,
                "commit", "--only", "-qm", f"Release The Corner Part {n}", "--",
                str(layout.next.relative_to(base)), *paths)
    except Exception:
        if not git(project, 'diff', '--cached', '--name-only', 'HEAD', '--', *tracked):
            git(project, 'reset', '-q', 'HEAD', '--', *tracked)
        for target in created:
            target.unlink()
        raise
    boundary(project,'commit',record)
    layout.candidate.unlink()
    layout.card.unlink()
    return destination


def set_aside(source, target):
    """Move one file without replacing anything that has its name. The move can stop anywhere and be repeated."""
    target.parent.mkdir(parents=True, exist_ok=True)
    place, spare = target, itertools.count(2)
    while True:
        try:
            os.link(source, place, follow_symlinks=False)
            break
        except FileExistsError:
            if os.path.samestat(os.lstat(source), os.lstat(place)):
                break
            place = target.with_name(f"{target.stem}-{next(spare)}{target.suffix}")
    source.unlink()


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
            set_aside(path,layout.discarded(project.n)/f['path'])
    for d in sorted(layout.next.rglob('*'),reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    boundary(project,'rename',record)
    if destination.exists() or destination.is_symlink():
        raise GuardError('refusing existing archive')
    layout.next.rename(destination)
    finish(project,record)


def whereabouts(project):
    """What the archive keeps of a released film and what waits to be deleted, in one line."""
    from cornerctl import durable
    layout=project.layout
    manifest=json.loads((layout.archived(project.n)/durable.MANIFEST).read_bytes())

    def size(rows):
        return human_bytes(sum(f['size'] for f in rows))
    kept=size(f for f in manifest['files'] if f['storage'] in ('archive','input-store'))
    text=f"ARCHIVED {kept} in archive/corner/part{project.n}"
    if manifest['discarded'] and manifest.get('discard'):
        text+=f", set aside {size(manifest['discarded'])} in {manifest['discard']}"
    return text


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


def release_commit(project):
    """The check record binds the release commit to the SHA-256 of the local movie."""
    return git(project, 'log', '-1', '--format=%H', '--diff-filter=A', '--',
               project.rel(project.layout.record(project.n)))


def finish(project,record):
    from cornerctl import durable
    layout=project.layout
    n=project.n
    durable.verify(layout,n,record)
    commit=release_commit(project)
    ref=f'refs/tags/part{n}'
    prior=git(project,'for-each-ref','--format=%(objectname)',ref)
    if not commit or prior and prior!=commit:
        raise GuardError('conflicting release tag or missing release commit')
    if not prior:
        boundary(project,'tag',record)
        git(project,'update-ref',ref,commit,'0'*40)
    boundary(project,'verified',record)


def withdraw(project, sha):
    """Reopen an approved film that nobody has started to deliver, at the owner's word. The record moves aside whole
    and nothing is deleted. Returns the folder that keeps it."""
    from .state import State, now
    layout, n = project.layout, project.n
    names = [project.rel(path) for path in (layout.film(n), layout.released_card(n), layout.record(n))]
    if layout.archived(n).exists() or any(project.exists(name) for name in names) or git(project, "ls-files", "--", *names):
        raise GuardError("the film is already published, so its approval stands", next=[f"corner release {n} --status"])
    approved = State(project, write=False).get("approve").get("approved_sha256")
    if not approved:
        raise GuardError("no movie of this part is approved", next=[f"corner status {n}"])
    if sha != approved:
        raise GuardError(f"the approved movie is {approved}, name exactly that one", next=[f"corner release {n} --status"])
    folder = layout.checks/"withdrawn"/f"{now().replace("-", "").replace(":", "")}-{sha[:12]}"
    folder.mkdir(parents=True)
    journal = project.root.parent/f"archive/corner-releases/part{n}.jsonl"
    last = json.loads(journal.read_text().splitlines()[-1]) if journal.exists() else None
    if last and last["step"] != "withdrawn":
        boundary(project, "withdrawn", dict(verified=dict(master_sha256=sha), manifest_sha256=last["manifest"]))
    manifest = layout.checks/"delivery.json"
    if manifest.exists():
        manifest.rename(folder/manifest.name)
    project.release.rename(folder/"release")
    return folder


def resume(project,sha):
    from cornerctl import durable
    layout=project.layout
    n=project.n
    journal=project.root.parent/f'archive/corner-releases/part{n}.jsonl'
    entry=json.loads(journal.read_text().splitlines()[-1])
    names=[project.rel(p) for p in (layout.record(n),layout.released_card(n))]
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
    commit=release_commit(project)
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
